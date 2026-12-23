"""Solids for machines: meshes made of a few numbers, moved, joined and seen by a camera. Needs numpy.

Units are free (centimetres work well). x right, y up, z towards the viewer. Every builder returns a `Mesh` centred on the origin with its
axis along z, painted with a `Paint`. `mesh.turn("z", angle).move(x, y, z)` places it; `a + b` joins two; `part("name")` gives it its own outline.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, replace

import numpy as np


@dataclass(frozen=True)
class Paint:
    """A surface: its ramp from shadow to light, and how it answers to light.

    ramp: 3 to 6 colours. shine: 0 matt .. 1 polished metal. ghost: 0 solid .. 1 clear shell (its inside is seen). glow: 0..1, lit from within.
    flat: how much of the shading is ignored (1 = a single colour, for signs).
    """

    ramp: tuple[str, ...]
    shine: float = 0.0
    ghost: float = 0.0
    glow: float = 0.0
    flat: float = 0.0
    line: str = ""                       # colour of the outline ("" = the one of the canvas)
    dense: float = 1.0                   # how much it stops X-rays (`Canvas.radiograph`): 0.1 flesh or plastic, 1 metal, 3 lead
    veil: float = 0.0                    # 0 solid .. 1 the shell of an X-ray (`xray.see`): almost invisible, with a bright edge; what is inside keeps its colours. In between it dissolves


@dataclass(frozen=True)
class Cut:
    """What `Mesh.cut` takes away: the points p with n.p > d for every plane (n, d)."""

    planes: tuple[tuple[tuple[float, float, float], float], ...]
    paint: Paint | None = None           # of the cut face (None = the material that is cut)
    hatch: bool = True


@dataclass(frozen=True)
class Mesh:
    v: np.ndarray                        # (n, 3)
    f: np.ndarray                        # (m, 3) indices
    n: np.ndarray                        # (m, 3, 3) normal of each corner
    paint: tuple[Paint, ...]
    m: np.ndarray                        # (m,) index in paint
    g: np.ndarray                        # (m,) part: a dark line separates parts
    cuts: tuple[Cut, ...] = ()
    c: np.ndarray | None = None          # (m,) 0 = whole, k = opened by cuts[k - 1]

    def __add__(self, o: Mesh) -> Mesh:
        return join([self, o])

    def _with(self, r: np.ndarray) -> Mesh:
        return replace(self, v=self.v @ r.T, n=self.n @ r.T, cuts=self._planes(lambda n, d: (r @ n, d)))

    def _planes(self, f) -> tuple[Cut, ...]:
        """The cuts travel with the piece."""
        def one(n, d):
            n, d = f(np.array(n, float), d)
            return tuple(float(x) for x in n), float(d)
        return tuple(replace(k, planes=tuple(one(*p) for p in k.planes)) for k in self.cuts)

    def cut(self, *where: str | tuple, paint: Paint | None = None, hatch: bool = True) -> Mesh:
        """Open it: `case.cut("z>0")` takes away the front half, `case.cut("x>0", "z>0")` only the corner where both are true. The cut shows solid material.

        A number may move: `case.cut(f"z>{track(b, keys)}")`. For a slanted plane give ((nx, ny, nz), d), which takes away n.p > d.
        paint: colour of the cut face, when all of them must be the same (the red of the diagrams of engineers). Turn and move it afterwards: the cut goes with it.
        """
        if self.c is not None and self.c.any():
            raise ValueError("this mesh is already cut: give all the conditions in one .cut(...), or cut the pieces before joining them")
        planes = tuple(_plane(w) for w in where)
        if not planes:
            raise ValueError('say what to take away, as in .cut("z>0")')
        return replace(self, cuts=(Cut(planes, paint, hatch),), c=np.ones(len(self.f), int))

    def turn(self, axis: str, angle: float, about: tuple[float, float, float] = (0, 0, 0)) -> Mesh:
        """Rotate around x, y or z (radians, counterclockwise seen from the tip of the axis)."""
        c, s = math.cos(angle), math.sin(angle)
        r = {"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis]
        p = np.array(about, float)
        return self._with(np.array(r)) if not p.any() else self.move(*-p)._with(np.array(r)).move(*p)

    def move(self, x: float = 0, y: float = 0, z: float = 0) -> Mesh:
        by = np.array([x, y, z], float)
        return replace(self, v=self.v + by, cuts=self._planes(lambda n, d: (n, d + n @ by)))

    def scale(self, x: float, y: float | None = None, z: float | None = None) -> Mesh:
        s = np.array([x, x if y is None else y, x if z is None else z], float)
        n = self.n / s
        return replace(self, v=self.v * s, n=n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9), f=self.f if np.prod(s) > 0 else self.f[:, ::-1],
                       cuts=self._planes(lambda n, d: (n / s, d)))

    def part(self, name: str) -> Mesh:
        """Give all of it one outline of its own."""
        return replace(self, g=np.full(len(self.f), _part_id(name)))

    def painted(self, paint: Paint) -> Mesh:
        return replace(self, paint=(paint,), m=np.zeros(len(self.f), int))


def _plane(where) -> tuple[tuple[float, float, float], float]:
    if not isinstance(where, str):
        n, d = where
        return tuple(float(x) for x in n), float(d)
    m = re.fullmatch(r"\s*([xyz])\s*([<>])\s*([-+]?[\d.]+(?:e[-+]?\d+)?)\s*", where)
    if not m:
        raise ValueError(f'{where!r} is not a cut: write what is taken away, as in "z>0" or "x<-1.5"')
    s = 1.0 if m[2] == ">" else -1.0
    return tuple(s * (a == m[1]) for a in "xyz"), s * float(m[3])


def brushed(mesh: Mesh, amount: float = 0.8, towards: float = 2.1) -> Mesh:
    """The reflection of metal polished in circles around z (a disc, a lid, a pan): two bright fans that stay still while it turns.

    So do not turn this piece: turn what is on it. towards: angle of the light on its face."""
    p = mesh.v[mesh.f]
    a = np.arctan2(p[..., 1], p[..., 0])
    w = np.where(np.abs(mesh.n[..., 2]) > 0.9, amount * (np.cos(2 * (a - towards)) - 0.35), 0)[..., None]
    n = mesh.n + w * np.array([math.cos(towards), math.sin(towards), 0.0])
    return replace(mesh, n=n / np.linalg.norm(n, axis=2, keepdims=True))


def _part_id(name: str) -> int:
    h = 7
    for ch in name:
        h = (h * 131 + ord(ch)) % 1000003
    return h + 1


def join(meshes: list[Mesh]) -> Mesh:
    meshes = [m for m in meshes if len(m.f)]
    if not meshes:
        return Mesh(np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros((0, 3, 3)), (Paint(("#000000", "#ffffff")),), np.zeros(0, int), np.zeros(0, int))
    paints: list[Paint] = []
    fs, ms, base = [], [], 0
    cuts: list[Cut] = []
    cs = []
    for a in meshes:
        where = []
        for p in a.paint:
            if p not in paints:
                paints.append(p)
            where.append(paints.index(p))
        fs.append(a.f + base)
        ms.append(np.array(where)[a.m])
        cs.append(np.zeros(len(a.f), int) if a.c is None else np.where(a.c > 0, a.c + len(cuts), 0))
        cuts += a.cuts
        base += len(a.v)
    return Mesh(np.concatenate([a.v for a in meshes]), np.concatenate(fs), np.concatenate([a.n for a in meshes]), tuple(paints), np.concatenate(ms),
                np.concatenate([a.g for a in meshes]), tuple(cuts), np.concatenate(cs) if cuts else None)


def _mesh(v, f, paint: Paint, normals=None, name: str = "") -> Mesh:
    v, f = np.asarray(v, float).reshape(-1, 3), np.asarray(f, int).reshape(-1, 3)
    if normals is None:
        q = v[f]
        n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        normals = np.repeat(n[:, None], 3, axis=1)
    keep = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) > 1e-12
    return Mesh(v, f[keep], np.asarray(normals, float)[keep], (paint,), np.zeros(int(keep.sum()), int), np.full(int(keep.sum()), _part_id(name or f"{len(v)}-{len(f)}")))


# ----------------------------------------------------------------------------- outlines
def circle(r: float, n: int = 40, a0: float = 0.0, a1: float = math.tau) -> np.ndarray:
    """Points of a circle, or of an arc (both ends included)."""
    full = abs(a1 - a0) >= math.tau - 1e-6
    a = np.linspace(a0, a1, n, endpoint=not full)
    return np.stack([r * np.cos(a), r * np.sin(a)], 1)


def sector(r: float, inner: float, a0: float, a1: float, n: int = 28) -> np.ndarray:
    """A slice of ring: an eccentric weight, a magnet, a fan blade."""
    return np.concatenate([circle(r, n, a0, a1), circle(inner, n, a0, a1)[::-1]])


def rounded(w: float, h: float, r: float, n: int = 5) -> np.ndarray:
    """A rectangle with round corners."""
    r = min(r, w / 2, h / 2)
    return np.concatenate([circle(r, n, k * math.pi / 2, (k + 1) * math.pi / 2) + c
                           for k, c in enumerate([(w / 2 - r, h / 2 - r), (r - w / 2, h / 2 - r), (r - w / 2, r - h / 2), (w / 2 - r, r - h / 2)])])


def smooth_path(points, n: int = 8, closed: bool = True) -> np.ndarray:
    """A soft curve through the points (Catmull-Rom): organic outlines from ten or twelve points."""
    p = np.asarray(points, float)
    k = len(p)
    u = np.linspace(0, 1, n, endpoint=False)[:, None]
    rows = []
    for i in range(k if closed else k - 1):
        a, b, c, d = (p[j % k] if closed else p[min(max(j, 0), k - 1)] for j in (i - 1, i, i + 1, i + 2))
        rows.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u**2 + (3 * b - a - 3 * c + d) * u**3))
    return np.concatenate(rows if closed else [*rows, p[-1:]])


def gear_outline(teeth: int, r: float, depth: float = 0.0, *, inner: bool = False) -> np.ndarray:
    """Teeth of a gear whose pitch radius is r. Two gears mesh when r/teeth is the same and their centres are r1+r2 apart."""
    d = depth or 2.2 * r / teeth
    a = np.arange(teeth)[:, None] * math.tau / teeth + np.array([-0.31, -0.15, 0.15, 0.31]) * math.tau / teeth
    lo, hi = (r - d / 2, r + d / 2) if not inner else (r + d / 2, r - d / 2)
    rr = np.tile([lo, hi, hi, lo], teeth)
    a = a.ravel()
    return np.stack([rr * np.cos(a), rr * np.sin(a)], 1)


def _area(p: np.ndarray) -> float:
    q = np.roll(p, -1, 0)
    return float((p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]).sum() / 2)


def _ears(p: np.ndarray) -> list[tuple[int, int, int]]:
    """Triangles of a simple counterclockwise polygon."""
    idx, out, guard = list(range(len(p))), [], 0
    while len(idx) > 3 and guard < 4 * len(p):
        guard += 1
        for k in range(len(idx)):
            i, j, m = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = p[i], p[j], p[m]
            if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) <= 1e-12:
                continue
            q = p[[x for x in idx if x not in (i, j, m)]]
            s = [(v[0] - u[0]) * (q[:, 1] - u[1]) - (v[1] - u[1]) * (q[:, 0] - u[0]) for u, v in ((a, b), (b, c), (c, a))]
            if ((s[0] > 1e-12) & (s[1] > 1e-12) & (s[2] > 1e-12)).any():
                continue
            out.append((i, j, m))
            idx.pop(k)
            break
        else:
            break
    if len(idx) >= 3:
        out += [(idx[0], idx[k], idx[k + 1]) for k in range(1, len(idx) - 1)]
    return out


# ----------------------------------------------------------------------------- builders
def slab(outline, depth: float, paint: Paint, *, round_: float = 0.0, name: str = "", side: Paint | None = None) -> Mesh:
    """Any outline with thickness. round_: radius of its edges (a pad, a bone, the shell of a gadget)."""
    p = np.asarray(outline, float)
    if _area(p) < 0:
        p = p[::-1]
    n = len(p)
    e = np.roll(p, -1, 0) - p
    en = np.stack([e[:, 1], -e[:, 0]], 1) / np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9)
    vn = en + np.roll(en, 1, 0)
    vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9)
    round_ = min(round_, depth / 2)
    steps = [(-round_ * (1 - math.sin(u)), depth / 2 - round_ * (1 - math.cos(u)), u) for u in np.linspace(0, math.pi / 2, 5)] if round_ else [(0.0, depth / 2, math.pi / 2)]
    rings = steps + [(o, -z, math.pi - u) for o, z, u in reversed(steps)]
    v = np.concatenate([np.concatenate([p + vn * o, np.full((n, 1), z)], 1) for o, z, _ in rings])
    f, nn = [], []
    i, j = np.arange(n), (np.arange(n) + 1) % n
    turn = np.einsum("ij,ij->i", en, np.roll(en, 1, 0)) < 0.8                # a corner sharper than 37 degrees keeps its edge
    na, nb = np.where(turn[:, None], en, vn), np.where(turn[j][:, None], en, vn[j])
    for k in range(len(rings) - 1):
        u0, u1 = rings[k][2], rings[k + 1][2]
        q = lambda w, u: np.concatenate([w * math.sin(u), np.full((n, 1), math.cos(u))], 1)
        a, b = k * n, (k + 1) * n
        f += [np.stack([a + i, b + i, b + j], 1), np.stack([a + i, b + j, a + j], 1)]
        nn += [np.stack([q(na, u0), q(na, u1), q(nb, u1)], 1), np.stack([q(na, u0), q(nb, u1), q(nb, u0)], 1)]
    ears = np.array(_ears(p + vn * rings[0][0]))
    sides = _mesh(v, np.concatenate(f), side or paint, np.concatenate(nn), name or f"slab{n}")
    last = (len(rings) - 1) * n
    caps = _mesh(v, np.concatenate([ears, last + ears[:, ::-1]]), paint, None, name or f"slab{n}")
    return join([sides, caps])


def ring(outer, inner, depth: float, paint: Paint, *, name: str = "", side: Paint | None = None) -> Mesh:
    """A flat piece with a hole. Both outlines are given from the same angle; they may have different numbers of points."""
    a, b = np.asarray(outer, float), np.asarray(inner, float)
    na, nb = len(a), len(b)
    v = np.concatenate([np.concatenate([q, np.full((len(q), 1), z)], 1) for z in (depth / 2, -depth / 2) for q in (a, b)])
    walls = []
    k = na + nb
    for i in range(na):
        j = (i + 1) % na
        walls += [(i, k + i, k + j), (i, k + j, j)]
    for i in range(nb):
        j = (i + 1) % nb
        walls += [(na + j, k + na + j, k + na + i), (na + j, k + na + i, na + i)]
    caps, i, j = [], 0, 0
    while i < na or j < nb:
        if j >= nb or (i < na and (i + 1) / na <= (j + 1) / nb):
            tri = (i % na, (i + 1) % na, na + j % nb)
            i += 1
        else:
            tri = (i % na, na + (j + 1) % nb, na + j % nb)
            j += 1
        caps += [tri, (k + tri[0], k + tri[2], k + tri[1])]
    name = name or f"ring{na}-{nb}"
    soft = _soft(_mesh(v, walls, side or paint, None, name), 0.8)
    return join([soft, _mesh(v, caps, paint, None, name)])


def _soft(mesh: Mesh, limit: float) -> Mesh:
    """Average the normals of faces that meet at a wide angle, so that a polygon looks round."""
    n = mesh.n[:, 0]
    key = np.round(mesh.v[mesh.f] * 1e4).astype(np.int64).reshape(-1, 3)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.reshape(-1, 3)
    corner = np.zeros((inv.max() + 1, 3))
    size = np.linalg.norm(np.cross(mesh.v[mesh.f[:, 1]] - mesh.v[mesh.f[:, 0]], mesh.v[mesh.f[:, 2]] - mesh.v[mesh.f[:, 0]]), axis=1)
    for c in range(3):
        np.add.at(corner, inv[:, c], n * size[:, None])
    corner /= np.maximum(np.linalg.norm(corner, axis=1, keepdims=True), 1e-9)
    avg = corner[inv]
    ok = np.einsum("ijk,ik->ij", avg, n) > limit
    return replace(mesh, n=np.where(ok[..., None], avg, mesh.n))


def lathe(profile, paint: Paint, *, seg: int = 40, a0: float = 0.0, a1: float = math.tau, name: str = "") -> Mesh:
    """Turn a profile [(radius, z), ...] around z: cylinders, bottles, wheels, cones. a0 and a1 leave it open, to see inside.

    Go from the front to the back over the outside, and the outside will face outwards."""
    p = np.asarray(profile, float)
    full = abs(a1 - a0) >= math.tau - 1e-6
    a = np.linspace(a0, a1, seg + 1)
    k = len(p)
    v = np.concatenate([np.stack([p[:, 0] * math.cos(x), p[:, 0] * math.sin(x), p[:, 1]], 1) for x in a])
    d = np.diff(p, axis=0)
    dn = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)   # normal of each stretch, in (r, z)
    pa, pb = dn.copy(), dn.copy()                                            # at its two ends: shared when the profile bends softly
    for i in range(1, len(dn)):
        if dn[i] @ dn[i - 1] > 0.8:
            m = dn[i] + dn[i - 1]
            pa[i] = pb[i - 1] = m / np.linalg.norm(m)
    f, nn = [], []
    three = lambda q, x: np.stack([q[:, 0] * math.cos(x), q[:, 0] * math.sin(x), q[:, 1]], 1)
    i = np.arange(k - 1)
    for s in range(seg):
        x, y, b, c = a[s], a[s + 1], s * k, (s + 1) * k
        f += [np.stack([b + i, b + i + 1, c + i + 1], 1), np.stack([b + i, c + i + 1, c + i], 1)]
        nn += [np.stack([three(pa, x), three(pb, x), three(pb, y)], 1), np.stack([three(pa, x), three(pb, y), three(pa, y)], 1)]
    out = _mesh(v, np.concatenate(f), paint, np.concatenate(nn), name or f"lathe{k}-{p[:, 0].max():.3f}")
    if full:
        return out
    if np.allclose(p[0], p[-1]) or (p[0, 0] < 1e-9 and p[-1, 0] < 1e-9):          # a closed profile: the cut shows solid material
        q = p[:-1] if np.allclose(p[0], p[-1]) else p
        s = 1 if _area(q) > 0 else -1
        ears = np.array(_ears(q if s > 0 else q[::-1]))
        ears = ears if s > 0 else len(q) - 1 - ears
        faces = []
        for x, flip in ((a0, False), (a1, True)):
            v2 = np.stack([q[:, 0] * math.cos(x), q[:, 0] * math.sin(x), q[:, 1]], 1)
            faces.append(_mesh(v2, ears[:, ::-1] if flip else ears, paint, None, f"{name}cut{x:.2f}"))
        return join([out, *faces])
    return out + replace(out, f=out.f[:, ::-1], n=-out.n)


def cylinder(r: float, depth: float, paint: Paint, *, bevel: float = 0.0, seg: int = 40, inner: float = 0.0, name: str = "", a0: float = 0.0, a1: float = math.tau) -> Mesh:
    """A disc, a shaft, a tube (inner > 0), with its edges cut by `bevel`."""
    z, b = depth / 2, min(bevel, depth / 2, r)
    prof = [(inner, z), (r - b, z), (r, z - b), (r, b - z), (r - b, -z), (inner, -z)] if b else [(inner, z), (r, z), (r, -z), (inner, -z)]
    if inner:
        prof.append((inner, z))
    return lathe(prof, paint, seg=seg, a0=a0, a1=a1, name=name or f"cyl{r:.3f}-{depth:.3f}")


def box(w: float, h: float, d: float, paint: Paint, *, round_: float = 0.0, name: str = "") -> Mesh:
    return slab(rounded(w, h, round_) if round_ else [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], d, paint,
                round_=min(round_, d / 2) * 0.6, name=name or f"box{w:.3f}{h:.3f}")


def ball(r: float, paint: Paint, *, seg: int = 22, name: str = "") -> Mesh:
    u = np.linspace(0, math.pi, seg // 2 + 1)
    return lathe(np.stack([r * np.sin(u), r * np.cos(u)], 1), paint, seg=seg, name=name or f"ball{r:.3f}")


def gear(teeth: int, r: float, depth: float, paint: Paint, *, hole: float = 0.0, tooth: float = 0.0, name: str = "") -> Mesh:
    o = gear_outline(teeth, r, tooth)
    return ring(o, circle(hole or r * 0.2, max(16, teeth)), depth, paint, name=name or f"gear{teeth}")


def tube(path, r: float, paint: Paint, *, sides: int = 8, name: str = "", closed: bool = False) -> Mesh:
    """A wire, a hose or a handle along points (x, y, z)."""
    p = np.asarray(path, float)
    n = len(p)
    d = np.roll(p, -1, 0) - np.roll(p, 1, 0) if closed else np.gradient(p, axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    up = np.array([0.0, 0, 1]) if abs(d[0][2]) < 0.9 else np.array([1.0, 0, 0])
    rings, norms = [], []
    a = np.arange(sides) * math.tau / sides
    for i in range(n):
        up = up - d[i] * (up @ d[i])
        up /= max(np.linalg.norm(up), 1e-9)
        w = np.cross(d[i], up)
        q = np.cos(a)[:, None] * up + np.sin(a)[:, None] * w
        norms.append(q)
        rings.append(p[i] + q * r)
    v, q = np.concatenate(rings), np.concatenate(norms)
    f = []
    for i in range(n if closed else n - 1):
        b, c = i * sides, ((i + 1) % n) * sides
        k = np.arange(sides)
        m = (k + 1) % sides
        f += [np.stack([b + k, b + m, c + m], 1), np.stack([b + k, c + m, c + k], 1)]
    f = np.concatenate(f)
    name = name or f"tube{n}"
    out = _mesh(v, f, paint, q[f], name)
    if closed:
        return out
    k = np.arange(1, sides - 1)                                              # its two ends, so that a wire that is cut or ends in the air is solid
    end = (n - 1) * sides
    return join([out, _mesh(v, np.concatenate([np.stack([0 * k, k + 1, k], 1), end + np.stack([0 * k, k, k + 1], 1)]), paint, None, name)])


def coil(r: float, length: float, turns: float, wire: float, paint: Paint, *, sides: int = 7, name: str = "") -> Mesh:
    """A spring, or the winding of an electromagnet, along z."""
    u = np.linspace(0, 1, max(8, int(turns * 18)))
    a = u * turns * math.tau
    return tube(np.stack([r * np.cos(a), r * np.sin(a), (u - 0.5) * length], 1), wire, paint, sides=sides, name=name or f"coil{turns}")


def ribbon(path, width: float, thick: float, paint: Paint, *, name: str = "", edge: Paint | None = None) -> Mesh:
    """A strip that follows points (x, y), `width` wide in z and `thick` on the left of its travel: a shaving that curls, a tape, a spring of sheet, a page."""
    p = np.asarray(path, float)
    d = np.gradient(p, axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    q = p + np.stack([-d[:, 1], d[:, 0]], 1) * thick
    n = len(p)
    v = np.concatenate([np.concatenate([a, np.full((n, 1), z)], 1) for a in (p, q) for z in (width / 2, -width / 2)])     # rows: right front, right back, left front, left back
    i = np.arange(n - 1)
    quad = lambda a, b: np.concatenate([np.stack([a * n + i, b * n + i, b * n + i + 1], 1), np.stack([a * n + i, b * n + i + 1, a * n + i + 1], 1)])
    ends = [(0, 2 * n, 3 * n), (0, 3 * n, n), (n - 1, 2 * n - 1, 4 * n - 1), (n - 1, 4 * n - 1, 3 * n - 1)]
    name = name or f"ribbon{n}"
    faces = _soft(_mesh(v, np.concatenate([quad(0, 1), quad(3, 2)]), paint, None, name), 0.5)
    return join([faces, _mesh(v, np.concatenate([quad(2, 0), quad(1, 3), np.array(ends)]), edge or paint, None, name)])


def ground(xs, ys, bottom: float, depth: float, paint: Paint, *, top: Paint | None = None, name: str = "ground") -> Mesh:
    """A block whose upper side follows any profile ys over the rising xs: wood that is being cut, a road, waves, a graph with thickness. Cheap with hundreds of points."""
    x, y = np.asarray(xs, float), np.asarray(ys, float)
    n = len(x)
    row = lambda h, z: np.stack([x, h, np.full(n, z)], 1)
    low = np.full(n, float(bottom))
    v = np.concatenate([row(y, depth / 2), row(low, depth / 2), row(y, -depth / 2), row(low, -depth / 2)])
    i = np.arange(n - 1)
    quad = lambda a, b: np.concatenate([np.stack([a * n + i, b * n + i, b * n + i + 1], 1), np.stack([a * n + i, b * n + i + 1, a * n + i + 1], 1)])
    ends = [(2 * n, 3 * n, n), (2 * n, n, 0), (n - 1, 2 * n - 1, 4 * n - 1), (n - 1, 4 * n - 1, 3 * n - 1)]
    walls = _mesh(v, np.concatenate([quad(0, 1), quad(3, 2), quad(1, 3), np.array(ends)]), paint, None, name)
    return join([walls, _soft(_mesh(v, quad(2, 0), top or paint, None, name), 0.8)])


def copies(mesh: Mesh, places) -> Mesh:
    """The same piece many times (links, teeth, bolts, bricks): places are (x, y, angle) or (x, y, angle, z). Each copy keeps its own outline.

    Much faster than joining `mesh.turn().move()` one by one."""
    q = np.array([(*p, 0.0)[:4] for p in places], float).reshape(-1, 4)
    k = len(q)
    if not k or not len(mesh.f):
        return join([])
    if mesh.cuts:                                                            # each copy carries its own cut
        return join([replace(m := mesh.turn("z", a).move(x, y, z), g=m.g + j * 1000033) for j, (x, y, a, z) in enumerate(q)])
    c, s, o, i = np.cos(q[:, 2]), np.sin(q[:, 2]), np.zeros(k), np.ones(k)
    r = np.stack([np.stack([c, -s, o], 1), np.stack([s, c, o], 1), np.stack([o, o, i], 1)], 1)
    v = np.einsum("kij,nj->kni", r, mesh.v) + q[:, None, [0, 1, 3]]
    n = np.einsum("kij,mcj->kmci", r, mesh.n)
    f = mesh.f[None] + np.arange(k)[:, None, None] * len(mesh.v)
    return Mesh(v.reshape(-1, 3), f.reshape(-1, 3), n.reshape(-1, 3, 3), mesh.paint, np.tile(mesh.m, k), (mesh.g[None] + np.arange(k)[:, None] * 1000033).ravel())


@dataclass(frozen=True)
class Belt:
    """What runs around two wheels: the chain of a saw or of a bicycle, a conveyor, the track of a tank. Wheel 1 is at (0, 0) and wheel 2 at (distance, 0).

    It runs counterclockwise: along the bottom towards wheel 2 and back over the top. `belt.links(n, moved)` gives the places of n equal links for `copies`,
    with x of the piece along the belt and -y outwards (the outside is on the right of its travel). Its speed is the radius of the wheel times its angle."""

    r1: float
    r2: float
    distance: float

    def __post_init__(self) -> None:
        if min(self.r1, self.r2) <= 0 or self.distance <= abs(self.r1 - self.r2):
            raise ValueError("a Belt needs two radii over 0 and wheels that are not one inside the other")

    @property
    def _tilt(self) -> float:
        return math.asin((self.r1 - self.r2) / self.distance)

    @property
    def straight(self) -> float:
        return math.sqrt(self.distance**2 - (self.r1 - self.r2) ** 2)

    @property
    def length(self) -> float:
        return 2 * self.straight + self.r1 * (math.pi + 2 * self._tilt) + self.r2 * (math.pi - 2 * self._tilt)

    def at(self, s: float) -> tuple[float, float, float]:
        """Point and direction (radians) at a distance s along the belt; s = 0 is where it leaves wheel 1 at the bottom."""
        s, a, l = s % self.length, self._tilt, self.straight
        x0, y0 = self.r1 * math.cos(-math.pi / 2 + a), self.r1 * math.sin(-math.pi / 2 + a)
        if s < l:
            return x0 + s * math.cos(a), y0 + s * math.sin(a), a
        s, turn = s - l, self.r2 * (math.pi - 2 * a)
        if s < turn:
            w = -math.pi / 2 + a + s / self.r2
            return self.distance + self.r2 * math.cos(w), self.r2 * math.sin(w), w + math.pi / 2
        s, d = s - turn, math.pi - a
        if s < l:
            return self.distance + self.r2 * math.cos(math.pi / 2 - a) + s * math.cos(d), self.r2 * math.sin(math.pi / 2 - a) + s * math.sin(d), d
        w = math.pi / 2 - a + (s - l) / self.r1
        return self.r1 * math.cos(w), self.r1 * math.sin(w), w + math.pi / 2

    def links(self, n: int, moved: float = 0.0, every: int = 1, first: int = 0) -> list[tuple[float, float, float]]:
        """Places of the links first, first + every... of a belt of n links that has moved this much."""
        return [self.at(moved + i * self.length / n) for i in range(first, n, every)]

    def outline(self, extra: float = 0.0, n: int = 14) -> np.ndarray:
        """The closed shape that the belt surrounds, `extra` wider: the bar, the table of the conveyor."""
        b = Belt(self.r1 + extra, self.r2 + extra, self.distance)
        l, w = b.straight, b.r2 * (math.pi - 2 * b._tilt)
        s = [0.0, *(l + w * i / n for i in range(n + 1)), *(2 * l + w + b.r1 * (math.pi + 2 * b._tilt) * i / n for i in range(n))]
        return np.array([b.at(x)[:2] for x in s])


# ----------------------------------------------------------------------------- camera
@dataclass(frozen=True)
class Camera:
    """Looks at `target` from `yaw` (to the right) and `pitch` (from above), in radians. zoom: pixels of the canvas that one unit takes at the target."""

    target: tuple[float, float, float] = (0, 0, 0)
    yaw: float = 0.0
    pitch: float = 0.0
    zoom: float = 20.0
    roll: float = 0.0
    lens: float = 900.0                                   # distance in canvas pixels: small = strong perspective
    centre: tuple[float, float] = (180.0, 350.0)          # where the target is seen

    def _view(self) -> np.ndarray:
        cy, sy, cp, sp, cr, sr = math.cos(self.yaw), math.sin(self.yaw), math.cos(self.pitch), math.sin(self.pitch), math.cos(self.roll), math.sin(self.roll)
        a = np.array([[cy, 0, -sy], [0, 1, 0], [sy, 0, cy]])
        b = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
        c = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
        return c @ b @ a

    def see(self, v: np.ndarray) -> np.ndarray:
        """Canvas x, canvas y and nearness of world points."""
        p = (np.atleast_2d(np.asarray(v, float)) - np.array(self.target)) @ self._view().T * self.zoom
        w = self.lens / np.maximum(self.lens - p[:, 2], self.lens * 0.05)
        return np.stack([self.centre[0] + p[:, 0] * w, self.centre[1] - p[:, 1] * w, w], 1)

    def point(self, x: float, y: float, z: float = 0.0) -> tuple[float, float]:
        """Where a world point is seen: to hang a label or a flash from it."""
        q = self.see(np.array([[x, y, z]]))[0]
        return float(q[0]), float(q[1])


__all__ = ["Belt", "Camera", "Cut", "Mesh", "Paint", "ball", "box", "brushed", "circle", "coil", "copies", "cylinder", "gear", "gear_outline", "ground", "join", "lathe", "ribbon", "ring", "rounded",
           "sector", "slab", "smooth_path", "tube"]
