"""The dithered pixel canvas: solids, flat shapes, light and text in a few colours per surface. Needs numpy and Pillow.

It is small (360x640) and shown three times larger with hard edges. Each surface has a ramp of 3 to 6 colours. Light chooses the step, and only where
two steps meet a Bayer pattern mixes them: flat areas stay clean and curves get the texture of old pixel art. That, a one-pixel dark outline
between parts and soft light added on top is the look; a filter over a finished video gives only noise.

`Coarse` is the same canvas with larger pixels, which is what `Pulse` uses (`PIXEL`): it is drawn with the same numbers, and what is written stays legible.
"""

from __future__ import annotations

import functools
import math
from dataclasses import replace

import numpy as np

from vectorframes.pulse.solid import Camera, Mesh

W, H, SCALE = 360, 640, 3
PIXEL, MIX = 4, 0.75                                          # size of the pixels of a picture in the video, and how much of it is dithered: chosen by the user for every pixelbeat video
GLASS = "#b8cfec"                                                              # the edge of a shell in X-rays (`Paint.veil`)
RAYS = ("#04101f", "#0a2540", "#134a6e", "#2a7fa3", "#63bfd0", "#b4ecec", "#f4ffff")     # a radiograph, from nothing to solid metal
_B2 = np.array([[0, 2], [3, 1]])
_B4 = np.block([[4 * _B2, 4 * _B2 + 2], [4 * _B2 + 3, 4 * _B2 + 1]])
BAYER = {4: (_B4 + 0.5) / 16, 2: (_B2 + 0.5) / 4}


@functools.lru_cache(maxsize=2048)
def rgb(hex_: str) -> tuple[int, int, int]:
    h = hex_.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


@functools.lru_cache(maxsize=512)
def _ramp(colours: tuple[str, ...]) -> np.ndarray:
    return np.array([rgb(c) for c in colours], np.float32)


def bayer(w: int, h: int, size: int = 4) -> np.ndarray:
    b = BAYER[size]
    return np.tile(b, (h // size + 1, w // size + 1))[:h, :w].astype(np.float32)


def choose(value: np.ndarray, steps: int, threshold: np.ndarray, mix: float) -> np.ndarray:
    """Step of the ramp for a light of 0..1. mix: how wide the dithered band between two steps is (0 none, 1 everywhere)."""
    return np.clip(np.floor(value * steps + (threshold - 0.5) * mix), 0, steps - 1).astype(np.int32)


class Canvas:
    """One frame. Draw from back to front: `sky`, `solids`, shapes, `glow`, `text`; the HUD goes last."""

    k = 1.0                                                                      # size of its pixels, in the units of what is drawn (see `Coarse`)

    def __init__(self, w: int = W, h: int = H, *, line: str = "#120d24", mix: float = 0.5) -> None:
        self.w, self.h, self.line, self.mix = w, h, line, mix
        self.px = np.zeros((h, w, 3), np.float32)
        self.bayer = bayer(w, h)
        self.section = np.zeros((h, w), bool)                                    # pixels that show a cut face, after `solids`
        self.under: tuple[int, np.ndarray, np.ndarray] | None = None               # the picture in larger pixels: their size, them, and how they look here
        self.texts: list[tuple[str, tuple[float, float, float, float]]] = []       # what was written and where, for the checks
        self.marks: list[tuple] = []                                             # what was drawn and where, for its names (pulse/names.py)

    # ------------------------------------------------------------------------- backgrounds
    def fill(self, colour: str) -> Canvas:
        self.px[:] = rgb(colour)
        return self

    def sky(self, ramp: tuple[str, ...], *, centre: tuple[float, float] | None = None, radius: float = 400, mix: float | None = None, bend: float = 1.0) -> Canvas:
        """A background in bands: from top to bottom, or around `centre` (the first colour is the one in the middle)."""
        y, x = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        v = np.hypot(x - centre[0], y - centre[1]) / radius if centre else y / self.h
        self.px[:] = _ramp(tuple(ramp))[choose(np.clip(v, 0, 0.9999) ** bend, len(ramp), self.bayer, 0.9 * self.mix if mix is None else mix)]
        return self

    # ------------------------------------------------------------------------- solids
    def solids(self, mesh: Mesh, cam: Camera, *, light: tuple[float, float, float] = (-0.45, 0.75, 0.6), outline: bool = True, inside: str = "") -> Canvas:
        """Draw a mesh seen by a camera. Paints with `ghost` are drawn last, as a clear shell with a bright edge;
        those with `veil`, as the shell of an X-ray: what is inside is solid and in full colour.

        inside: colour of the line between two parts ("" = the outline of the canvas).
        """
        veil = max((p.veil for p in mesh.paint), default=0)
        if 0 < veil < 1:                                                         # on its way: the solid thing dissolves into its X-ray, pixel by pixel
            turned, before = self.bayer < veil, self.px.copy()
            Canvas.solids(self, replace(mesh, paint=tuple(replace(p, veil=0.0) for p in mesh.paint)), cam, light=light, outline=outline, inside=inside)
            whole, self.px = self.px, before
            Canvas.solids(self, replace(mesh, paint=tuple(replace(p, veil=1.0) if p.veil else p for p in mesh.paint)), cam, light=light, outline=outline, inside=inside)
            self.px[~turned] = whole[~turned]
            return self
        veiled = np.array([p.veil > 0 for p in mesh.paint])[mesh.m] if len(mesh.f) else np.zeros(0, bool)
        ghost = np.array([p.ghost > 0 for p in mesh.paint])[mesh.m] & ~veiled if len(mesh.f) else veiled
        view = cam._view()
        lit = np.array(light, float)
        lit /= np.linalg.norm(lit)
        depth = np.full((self.h, self.w), -1e9, np.float32)
        self.section = np.zeros((self.h, self.w), bool)
        if (~ghost & ~veiled).any():
            hit, depth, face, nx, shade = self._raster(mesh, ~ghost & ~veiled, cam, view, lit)
            if hit.any():
                self._paint(mesh, hit, depth, face, nx, shade, outline, inside, tuple(round(q) for q in cam.point(0, 0, 0)))
        if ghost.any():
            hit, _d2, face, nx, shade = self._raster(mesh, ghost, cam, view, lit, behind=depth)
            if hit.any():
                self._shell(mesh, hit, face, nx, shade)
        if veiled.any():
            hit, near, face, nx, shade = self._raster(mesh, veiled, cam, view, lit)
            if hit.any():
                self._veil(mesh, hit, near, face, nx, depth)
        return self

    def _fragments(self, p: np.ndarray, both: np.ndarray, at: float = 0.5):
        """Every pixel of every triangle: which one, the pixel, its three weights and its nearness. Each triangle tests the pixels of its own box.

        p: (n, 3, 3) triangles as the camera sees them. both: triangles that are also wanted when they look away. at: point of the pixel that is asked.
        """
        h, w = self.h, self.w
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        area = (x[:, 1] - x[:, 0]) * (y[:, 2] - y[:, 0]) - (y[:, 1] - y[:, 0]) * (x[:, 2] - x[:, 0])
        x0, x1 = np.clip(np.ceil(x.min(1) - at), 0, w), np.clip(np.floor(x.max(1) - at) + 1, 0, w)
        y0, y1 = np.clip(np.ceil(y.min(1) - at), 0, h), np.clip(np.floor(y.max(1) - at) + 1, 0, h)
        ok = ((area < -1e-9) | (both & (area > 1e-9))) & (x1 > x0) & (y1 > y0)   # y grows downwards: what faces us turns clockwise here
        ids = np.nonzero(ok)[0]
        x, y, z, area = x[ok], y[ok], z[ok], area[ok]
        bx, by, bw, bh = x0[ok].astype(np.int64), y0[ok].astype(np.int64), (x1 - x0)[ok].astype(np.int64), (y1 - y0)[ok].astype(np.int64)
        # b1 and b2 are linear in x and y. In each row, the three "not negative" conditions leave a span: only the pixels of that span are visited
        g1x, g1y = (y[:, 2] - y[:, 0]) / area, -(x[:, 2] - x[:, 0]) / area
        g2x, g2y = -(y[:, 1] - y[:, 0]) / area, (x[:, 1] - x[:, 0]) / area
        r = np.repeat(np.arange(len(bh)), bh)
        row = by[r] + np.arange(len(r)) - np.repeat(np.cumsum(bh) - bh, bh)
        dy = row + at - y[r, 0]
        lo, hi = bx[r].astype(float), (bx + bw)[r] - 1.0                          # first and last column of the row
        for gx, at0 in ((g1x[r], dy * g1y[r]), (g2x[r], dy * g2y[r]), (-(g1x + g2x)[r], 1 - dy * (g1y + g2y)[r])):
            with np.errstate(divide="ignore", invalid="ignore"):
                edge = x[r, 0] - at - (at0 + 1e-6) / gx
            lo = np.where(gx > 0, np.maximum(lo, np.ceil(edge)), lo)
            hi = np.where(gx < 0, np.minimum(hi, np.floor(edge)), np.where((gx == 0) & (at0 < -1e-6), -1, hi))
        n = np.maximum(hi - lo + 1, 0).astype(np.int64)
        t, py = np.repeat(r, n), np.repeat(row, n)
        px = np.repeat(lo.astype(np.int64), n) + np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
        dx, dy = px + at - x[t, 0], np.repeat(dy, n)
        b1, b2 = dx * g1x[t] + dy * g1y[t], dx * g2x[t] + dy * g2y[t]
        b0 = 1 - b1 - b2
        d = b0 * z[t, 0] + b1 * z[t, 1] + b2 * z[t, 2]
        return ids[t], py * w + px, b0, b1, b2, d, area[t] < 0

    def _raster(self, mesh: Mesh, which, cam, view, lit, behind=None):
        """Nearest surface of each pixel. Where a cut goes through solid material, that surface is the cut."""
        h, w = self.h, self.w
        ids = np.nonzero(which)[0]
        opened = np.zeros(len(ids), int) if mesh.c is None else mesh.c[ids]
        hit, depth, face = np.zeros((h, w), bool), np.full((h, w), -1e9, np.float32), np.zeros((h, w), np.int32)
        nz, shade, self._cap = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32), np.zeros((h, w), np.int32)
        t, flat, b0, b1, b2, d, front = self._fragments(cam.see(mesh.v)[mesh.f[ids]], opened > 0, 0.5 if not opened.any() else 0.5037)
        if not len(t):
            return hit, depth, face, nz, shade
        cap, normal = np.zeros(len(t), np.int32), None
        if opened.any():
            t, flat, b0, b1, b2, d, cap, normal = self._open(mesh, cam, view, ids, opened, t, flat, b0, b1, b2, d, front, solid=behind is None)
        if behind is not None:
            seen = d > behind.ravel()[flat]
            t, b0, b1, b2, d, flat, cap = t[seen], b0[seen], b1[seen], b2[seen], d[seen], flat[seen], cap[seen]
        order = np.argsort(d, kind="stable")                                     # the last one written wins: the nearest
        win = np.full(h * w, -1, np.int64)
        win[flat[order]] = order
        at = np.nonzero(win >= 0)[0]
        s = win[at]
        hit.ravel()[at], depth.ravel()[at], face.ravel()[at] = True, d[s], ids[t[s]]
        q = mesh.n[ids[t[s]]]
        n = q[:, 0] * b0[s, None] + q[:, 1] * b1[s, None] + q[:, 2] * b2[s, None]
        n = n @ view.T
        if normal is not None:
            n = np.where(cap[s, None] > 0, normal[s], n)
            self._cap.ravel()[at] = cap[s]
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        nz.ravel()[at] = n[:, 2]
        self._n = np.zeros((h, w, 3), np.float32)
        self._n.reshape(-1, 3)[at] = n
        lam = n @ lit
        half = lit + np.array([0, 0, 1.0])
        half /= np.linalg.norm(half)
        self._spec = np.zeros((h, w), np.float32)
        self._spec.ravel()[at] = np.maximum(n @ half, 0) ** 14
        self._sheen = np.zeros((h, w), np.float32)                               # bands of a polished metal, which reflects a horizon
        self._sheen.ravel()[at] = 0.5 + 0.5 * np.sin(n[:, 1] * 5.2 + n[:, 0] * 2.1 + 0.6)
        shade.ravel()[at] = 0.5 + 0.5 * lam
        return hit, depth, face, nz, shade

    def _open(self, mesh, cam, view, ids, opened, t, flat, b0, b1, b2, d, front, solid):
        """Take away what the cuts remove and add their faces.

        Along the line of sight of a pixel, what a cut removes is one stretch. Where that stretch ends, the pixel is inside a part if beyond that point it leaves
        the part once more than it enters it: then the cut face is seen there. No outline is needed, so any closed mesh can be cut, at any place, in every frame.
        """
        c, cap = opened[t], np.zeros(len(t), np.int32)
        keep = front.copy()                                                      # what looks away is only there to be counted
        extra: list[tuple[np.ndarray, ...]] = []
        for k, cut in enumerate(mesh.cuts, 1):
            i = np.nonzero(c == k)[0]
            if not len(i):
                continue
            x, y, near = flat[i] % self.w + 0.5 - cam.centre[0], cam.centre[1] - flat[i] // self.w - 0.5, d[i]
            lo, hi, side = np.full(len(i), -np.inf), np.full(len(i), np.inf), np.zeros(len(i), int)
            normals = np.array([view @ np.array(n) for n, _ in cut.planes])
            for j, (n, (world, far)) in enumerate(zip(normals, cut.planes, strict=True)):      # what is removed is nearer than lo and farther than hi
                a = n[0] * x + n[1] * y - n[2] * cam.lens
                b = n[2] * cam.lens - (far - float(np.dot(world, cam.target))) * cam.zoom
                if abs(b) < 1e-9:
                    lo = np.where(a > 0, lo, np.inf)
                elif b > 0:
                    side, lo = np.where(-a / b > lo, j, side), np.maximum(lo, -a / b)
                else:
                    hi = np.minimum(hi, -a / b)
            keep[i] &= ~((near > lo) & (near < hi))
            if not solid:
                continue
            beyond = (near <= lo) & (lo < hi) & np.isfinite(lo)
            key, which = np.unique(flat[i[beyond]] * (1 << 32) + mesh.g[ids[t[i[beyond]]]], return_inverse=True)
            if not len(key):
                continue
            inside = np.bincount(which, np.where(front[i[beyond]], -1, 1)) > 0
            back = ~front[i[beyond]] & inside[which]                             # the nearest way out of each part tells its material and which part is the innermost
            j = i[beyond][back]
            order = np.lexsort((-d[j], which[back]))
            j = j[order][np.unique(which[back][order], return_index=True)[1]]
            at = np.searchsorted(i, j)
            extra.append((j, lo[at] + 1e-6 * (d[j] - lo[at]) + 1e-9, np.full(len(j), k), normals[side[at]]))
        o = np.nonzero(keep)[0]
        pick = np.concatenate([o, *(e[0] for e in extra)])
        d = np.concatenate([d[o], *(e[1] for e in extra)])
        cap = np.concatenate([cap[o], *(e[2] for e in extra)]).astype(np.int32)
        normal = np.concatenate([np.zeros((len(o), 3)), *(e[3] for e in extra)])
        return t[pick], flat[pick], b0[pick], b1[pick], b2[pick], d, cap, normal

    def _paint(self, mesh, hit, depth, face, nz, shade, outline, inside, hatch_from=(0, 0)) -> None:
        mat, part = mesh.m[face], mesh.g[face]
        out, low = self.px, np.zeros_like(self.px)                                # low: the same pixel two steps darker, for creases
        for i, p in enumerate(mesh.paint):
            where = hit & (mat == i)
            if not where.any():
                continue
            r = _ramp(p.ramp)
            v = 0.04 + shade[where] ** 1.5 * (0.80 - 0.30 * p.shine) + p.shine * (0.24 * self._sheen[where] + 0.50 * self._spec[where]) + 0.16 * (1 - p.shine) * self._spec[where]
            v = v * (1 - p.flat) + 0.55 * p.flat
            v = np.clip(v * (1 - p.glow) + p.glow, 0, 0.9999)
            k = choose(v, len(r), self.bayer[where], self.mix)
            out[where], low[where] = r[k], r[np.maximum(k - 2, 0)] * (0.75 if len(r) < 3 else 1)
        cap = self._cap
        self.section = cap > 0
        for k, cut in enumerate(mesh.cuts, 1):                                   # the cut: a flat tone of the material with the lines of a technical drawing
            for i, p in enumerate(mesh.paint):
                where = (cap == k) & (mat == i)
                if not where.any():
                    continue
                r = _ramp((cut.paint or p).ramp)
                n = len(r)
                out[where] = low[where] = r[max(n - 2, 0)]
                if cut.hatch and n > 2:
                    y, x = np.nonzero(where)
                    ax, ay = hatch_from
                    lines = (x - ax + np.where(part[where] % 2, 1, -1) * (y - ay)) % 6 == 0
                    out[y[lines], x[lines]] = r[n - 3]
        if not outline:
            return
        dark = np.array(rgb(self.line), np.float32)
        mid = np.array(rgb(inside), np.float32) if inside else dark
        edge_out, edge_in, crease = np.zeros_like(hit), np.zeros_like(hit), np.zeros_like(hit)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            q = lambda a, dy=dy, dx=dx: np.roll(a, (dy, dx), (0, 1))
            other = q(hit)
            if dx:
                other[:, 0 if dx > 0 else -1] = False
            else:
                other[0 if dy > 0 else -1] = False
            edge_out |= other & ~hit                                             # silhouette: the line is outside, the shape keeps its size
            step = q(depth) - depth
            line = ((q(part) != part) & (step > 0)) | (step > self.k * (0.012 + 0.03 * (1 - np.abs(nz))))
            both = (cap > 0) & (q(cap) == cap)                                   # two materials in the same cut are at the same depth: one of them carries the line
            edge_in |= hit & other & np.where(both, q(part) < part, line)
            if dx + dy > 0:
                crease |= hit & other & ((self._n * q(self._n)).sum(2) < 0.62)
        out[crease] = low[crease]
        out[edge_out], out[edge_in] = dark, mid

    def _shell(self, mesh, hit, face, nz, shade) -> None:
        mat = mesh.m[face]
        for i, p in enumerate(mesh.paint):
            where = hit & (mat == i)
            if not where.any():
                continue
            r = _ramp(p.ramp)
            tint = 1 - p.ghost
            v = np.clip(shade[where], 0, 0.9999)
            c = r[choose(v, len(r), self.bayer[where], self.mix)]
            rim = np.clip(1 - np.abs(nz[where]), 0, 1) ** 2.2
            a = np.clip(tint + 0.55 * np.floor(rim * 4 + self.bayer[where]) / 4 + 0.35 * (self._spec[where] > 0.55), 0, 1)[:, None]
            self.px[where] = self.px[where] * (1 - a) + c * a
            line = np.array(rgb(p.line or p.ramp[-1]), np.float32)
            edge = np.zeros_like(hit)
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                edge |= where & ~np.roll(where, (dy, dx), (0, 1))
            self.px[edge] = self.px[edge] * 0.25 + line * 0.75

    def _veil(self, mesh, hit, near, face, nz, depth) -> None:
        """The shell of an X-ray: a breath of light that grows towards its silhouette, and a bright line there. Solid things inside it are hardly veiled."""
        k = self.w / 360
        light = np.zeros_like(near)
        for r, much in ((round(7 * k), 0.22), (max(1, round(1.5 * k)), 0.16)):    # measured in a reference: a wide soft light and a narrow one
            pad = 3 * r + 2
            z = np.pad(hit.astype(np.float32), pad, mode="edge")                 # a thing that leaves the frame has no edge there
            for _ in range(3):
                z = _blur(z, r)
            light += much * np.clip(2 * (1 - z[pad:-pad, pad:-pad]), 0, 1)
        light += 0.09 + 0.14 * np.clip(1 - np.abs(nz), 0, 1) ** 2 + 0.30 * (self._cap > 0)
        part, rim, fold = mesh.g[face], np.zeros_like(hit), np.zeros_like(hit)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            q = lambda a, dy=dy, dx=dx: np.roll(a, (dy, dx), (0, 1))
            other = q(hit)
            if dx:
                other[:, 0 if dx > 0 else -1] = True
            else:
                other[0 if dy > 0 else -1] = True
            rim |= hit & ~other
            fold |= hit & q(hit) & (((q(part) != part) & (q(near) > near)) | (q(near) - near > self.k * 0.03 + 0.05 * (1 - np.abs(nz))) | ((dx + dy > 0) & (q(part) == part) & ((self._n * q(self._n)).sum(2) < 0.5)))
        solid = depth > -1e8
        light = np.where(fold, np.maximum(light, 0.34), light) * np.where(solid, 0.45, 1.0)
        light = np.where(rim, 0.95, light) * (hit & (near >= depth))             # what comes out of the shell is in front of it
        for i, p in enumerate(mesh.paint):
            where = hit & (mesh.m[face] == i)
            if where.any():
                c = np.array(rgb(p.line or GLASS), np.float32)
                self.px[where] += (c - self.px[where]) * light[where][:, None]

    def lit_section(self, colour: str = "#ffffff", amount: float = 1.0) -> Canvas:
        """Light the edge of what the last `solids` shows cut: call it on the beat of the cut, with `v.glow(name, t)`."""
        if amount > 0.02 and self.section.any():
            s = self.section
            edge = np.zeros_like(s)
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                edge |= s & ~np.roll(s, (dy, dx), (0, 1))
            c, k = np.array(rgb(colour), np.float32), min(amount, 1)
            self.px[edge] += (c - self.px[edge]) * k
            soft = s & ~edge & (self.bayer < 0.45 * k)
            self.px[soft] += (c - self.px[soft]) * 0.6 * k
        return self

    def radiograph(self, mesh: Mesh, cam: Camera, ramp: tuple[str, ...] = RAYS, *, power: float = 1.0, window: np.ndarray | None = None, clear: bool = False) -> Canvas:
        """What X-rays would see: each pixel is as bright as the material that the ray goes through is thick and `dense` (a field of `Paint`).

        Nothing has to be hidden or made clear: inside parts show by themselves. The thickness is measured in the units of the mesh; `power` is the
        exposure (more = brighter). window: a mask, to see only through it (`disc_mask`, `mask(points)`); the rest of the frame stays.
        clear: leave alone the pixels in which there is nothing, to put a second thing over another radiograph.
        """
        t, flat, _0, _1, _2, d, front = self._fragments(cam.see(mesh.v)[mesh.f], np.ones(len(mesh.f), bool), 0.5037)
        z = (cam.lens - cam.lens / d) / cam.zoom
        dense = np.array([p.dense for p in mesh.paint])[mesh.m]
        through = np.bincount(flat, np.where(front, z, -z) * dense[t], minlength=self.h * self.w).reshape(self.h, self.w)
        v = 1 - np.exp(-np.clip(through, 0, None) * 0.35 * power)
        around = np.median(np.stack([np.roll(v, k, (0, 1)) for k in ((0, 0), (0, 1), (0, -1), (1, 0), (-1, 0))]), axis=0)
        v = np.where(np.abs(v - around) > 0.25, around, v)                       # a ray that goes exactly along an edge can miss a face
        r = _ramp(tuple(ramp))
        c = r[choose(np.clip(v, 0, 0.9999), len(r), self.bayer, 0.9)]
        where = np.ones((self.h, self.w), bool) if window is None else window.copy()
        if clear:
            where &= v > 0.04
        self.px[where] = c[where]
        return self

    # ------------------------------------------------------------------------- flat shapes
    def disc_mask(self, x: float, y: float, r: float) -> np.ndarray:
        """Pixels inside a circle: a lens."""
        yy, xx = np.ogrid[0:self.h, 0:self.w]
        return (xx + 0.5 - x) ** 2 + (yy + 0.5 - y) ** 2 <= r * r

    def mask(self, points) -> np.ndarray:
        """Pixels inside a polygon."""
        from PIL import Image, ImageDraw

        im = Image.new("1", (self.w, self.h))
        pts = [(float(x), float(y)) for x, y in points]
        if len(pts) > 2:
            ImageDraw.Draw(im).polygon(pts, fill=1)
        return np.array(im, bool)

    def shape(self, points, ramp: str | tuple[str, ...], *, round_: float = 0.0, light: tuple[float, float] = (-0.5, -0.8), outline: str | None = "", alpha: float = 1.0) -> np.ndarray:
        """A flat shape, or a soft body: with `round_` (how many pixels its edge curves inwards) it takes volume, light and dithering.

        Returns its mask, to clip something to it.
        """
        m = self.mask(points)
        ramp = (ramp,) if isinstance(ramp, str) else tuple(ramp)
        if not m.any():
            return m
        if len(ramp) == 1 or not round_:
            c = _ramp(ramp)[len(ramp) // 2]
            self.px[m] = self.px[m] * (1 - alpha) + c * alpha
        else:
            r = max(1, round(round_))
            z = m.astype(np.float32)
            for _ in range(3):
                z = _blur(z, r)
            gy, gx = np.gradient(np.sqrt(np.clip(z, 0, 1)) * r * 2.6)
            n = 1 / np.sqrt(gx**2 + gy**2 + 1)
            k = math.hypot(*light, 0.9)
            v = 0.5 + 0.5 * ((-gx * light[0] - gy * light[1] + 0.9) * n / k)
            v = np.clip((v - 0.25) / 0.75, 0, 0.9999)
            c = _ramp(ramp)[choose(v[m], len(ramp), self.bayer[m], self.mix)]
            self.px[m] = self.px[m] * (1 - alpha) + c * alpha
        if outline is not None:
            e = np.zeros_like(m)
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                near = np.roll(m, (dy, dx), (0, 1))
                if dy:
                    near[0 if dy > 0 else -1] = False                              # what touches an edge has no line on the opposite one
                else:
                    near[:, 0 if dx > 0 else -1] = False
                e |= near & ~m
            self.px[e] = rgb(outline or self.line)
        return m

    def rect(self, x: float, y: float, w: float, h: float, colour: str, alpha: float = 1.0) -> Canvas:
        x0, y0, x1, y1 = (round(v) for v in (x, y, x + w, y + h))
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(self.w, x1), min(self.h, y1)
        if x1 > x0 and y1 > y0:
            c = np.array(rgb(colour), np.float32)
            self.px[y0:y1, x0:x1] = self.px[y0:y1, x0:x1] * (1 - alpha) + c * alpha
        return self

    def stroke(self, points, colour: str, *, width: int = 1, dash: int = 0, offset: float = 0, upto: float = 1.0, alpha: float = 1.0) -> Canvas:
        """A line of whole pixels. dash: length of its dashes, which move with `offset`; upto: how much of it is drawn."""
        p = np.asarray(points, float)
        seg = np.hypot(*np.diff(p, axis=0).T)
        total = seg.sum()
        if total < 0.5 or upto <= 0:
            return self
        s = np.arange(0, total * min(upto, 1), 0.5)
        acc = np.concatenate([[0], np.cumsum(seg)])
        x, y = np.interp(s, acc, p[:, 0]), np.interp(s, acc, p[:, 1])
        if dash:
            keep = ((s + offset) // dash) % 2 == 0
            x, y = x[keep], y[keep]
        xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
        c = np.array(rgb(colour), np.float32)
        m = np.zeros((self.h, self.w), bool)
        for dy in range(width):
            for dx in range(width):
                a, b = xi + dx - (width - 1) // 2, yi + dy - (width - 1) // 2
                ok = (a >= 0) & (a < self.w) & (b >= 0) & (b < self.h)
                m[b[ok], a[ok]] = True
        self.px[m] = self.px[m] * (1 - alpha) + c * alpha
        return self

    def circle(self, x: float, y: float, r: float, colour: str, *, width: int = 1, dash: int = 0, offset: float = 0, alpha: float = 1.0, squash: float = 1.0) -> Canvas:
        a = np.linspace(0, math.tau, max(12, int(r * 3)))
        return self.stroke(np.stack([x + r * np.cos(a), y + r * squash * np.sin(a)], 1), colour, width=width, dash=dash, offset=offset, alpha=alpha)

    def disc(self, x: float, y: float, r: float, colour: str, alpha: float = 1.0) -> Canvas:
        yy, xx = np.ogrid[0:self.h, 0:self.w]
        m = (xx + 0.5 - x) ** 2 + (yy + 0.5 - y) ** 2 <= r * r
        self.px[m] = self.px[m] * (1 - alpha) + np.array(rgb(colour), np.float32) * alpha
        return self

    def picture(self, rgba: np.ndarray, x: float, y: float, *, tint: str = "", alpha: float = 1.0) -> Canvas:
        """Put an image (h, w, 4) with its corner at x, y."""
        h, w = rgba.shape[:2]
        x, y = round(x), round(y)
        a, b, c, d = max(0, x), max(0, y), min(self.w, x + w), min(self.h, y + h)
        if c > a and d > b:
            q = rgba[b - y:d - y, a - x:c - x].astype(np.float32)
            k = q[..., 3:] / 255 * alpha
            col = np.array(rgb(tint), np.float32) if tint else q[..., :3]
            self.px[b:d, a:c] = self.px[b:d, a:c] * (1 - k) + col * k
        return self

    def vector(self, elements: list, t: float = 0.0, *, colours: list[str] | None = None, mix: float = 0.35) -> Canvas:
        """Anything VectorFrames can draw (characters, charts, logos, pictures) in 1080x1920, turned into pixels and dithered to `colours`.

        Without `colours`, 28 are chosen from the picture; say them yourself, so that they do not change from frame to frame.
        """
        import io

        from PIL import Image

        from vectorframes.preview import svg_png

        k = 1080 / self.w
        body = "".join(e.to_svg(t, "") for e in elements)
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="{round(self.h * k)}" viewBox="0 0 1080 {round(self.h * k)}">{body}</svg>'
        im = np.array(Image.open(io.BytesIO(svg_png(svg, 1 / k))).convert("RGBA").resize((self.w, self.h), Image.Resampling.BOX))
        solid = im[..., 3] > 127
        if solid.any():
            pal = np.array([rgb(c) for c in colours], np.float32) if colours else palette_of(im[solid][:, :3], 28)
            self.px[solid] = to_palette(im[..., :3].astype(np.float32), pal, self.bayer, mix)[solid]
        return self

    # ------------------------------------------------------------------------- light
    def glow(self, x: float, y: float, r: float, colour: str = "#fff2b0", amount: float = 1.0) -> Canvas:
        """Light added on top, in dithered rings: what is struck, burns or carries current."""
        if amount <= 0.01 or r < 1:
            return self
        x0, x1, y0, y1 = max(0, int(x - r)), min(self.w, int(x + r) + 1), max(0, int(y - r)), min(self.h, int(y + r) + 1)
        if x1 <= x0 or y1 <= y0:
            return self
        yy, xx = np.mgrid[y0:y1, x0:x1]
        d = np.clip(1 - np.hypot(xx + 0.5 - x, yy + 0.5 - y) / r, 0, 1) ** 1.8 * min(amount, 1.5)
        d = np.floor(d * 9 + self.bayer[y0:y1, x0:x1] * 0.9) / 9
        a = self.px[y0:y1, x0:x1]
        self.px[y0:y1, x0:x1] = 255 - (255 - a) * (1 - np.clip(d, 0, 1)[..., None] * np.array(rgb(colour), np.float32) / 255)
        return self

    def flash(self, amount: float, colour: str = "#ffffff") -> Canvas:
        """The whole frame lights up."""
        if amount > 0.01:
            self.px += (np.array(rgb(colour), np.float32) - self.px) * min(amount, 1)
        return self

    def dim(self, amount: float, colour: str = "#0a0a20") -> Canvas:
        return self.flash(amount, colour)

    def shift(self, dx: float, dy: float) -> Canvas:
        """Shake: move what is drawn so far by whole pixels, repeating the edge."""
        dx, dy = round(dx), round(dy)
        if dx or dy:
            yy, xx = np.clip(np.arange(self.h) - dy, 0, self.h - 1), np.clip(np.arange(self.w) - dx, 0, self.w - 1)
            self.px = self.px[yy][:, xx]
        return self

    def image(self) -> np.ndarray:
        return np.clip(self.px + 0.5, 0, 255).astype(np.uint8)

    def full(self) -> np.ndarray:
        """The frame of the video, 1080x1920. Large pixels stay whole also when they are not a multiple of the pixels of the letters."""
        big = self.image().repeat(SCALE, 0).repeat(SCALE, 1)
        if self.under is None or self.under[0] % SCALE == 0:
            return big
        pixel, px, before = self.under
        written = (self.px != before).any(2).repeat(SCALE, 0).repeat(SCALE, 1)
        return np.where(written[..., None], big, np.clip(px + 0.5, 0, 255).astype(np.uint8).repeat(pixel, 0).repeat(pixel, 1))


class Coarse(Canvas):
    """A canvas with larger pixels that is drawn with the same numbers as the normal one: 360 wide, 640 high.

    pixel: how many pixels of the 1080x1920 video each of its pixels takes (3 is the normal canvas). `w`, `h` and the shape of `px` are those of its own pixels.
    Letters do not fit in large pixels: what `hud` writes here waits in `late`, and `fine` puts it on a normal canvas, over the picture.
    """

    def __init__(self, pixel: int, *, line: str = "#120d24", mix: float = 0.5) -> None:
        if W * SCALE % pixel or H * SCALE % pixel:
            raise ValueError(f"pixel={pixel} does not fill 1080x1920 with whole pixels: use {', '.join(str(p) for p in range(SCALE, 13) if not (W * SCALE % p or H * SCALE % p))}")
        super().__init__(W * SCALE // pixel, H * SCALE // pixel, line=line, mix=mix)
        self.pixel, self.k = pixel, pixel / SCALE
        self.late: list = []                                                     # functions of a normal canvas

    def fine(self) -> Canvas:
        """A normal canvas with this picture, ready for the signs."""
        c = Canvas(line=self.line, mix=self.mix)
        c.px = self.px[(np.arange(H) * SCALE + 1) // self.pixel][:, (np.arange(W) * SCALE + 1) // self.pixel]
        c.under = (self.pixel, self.px, c.px.copy())
        for f in self.late:
            f(c)
        return c

    def _cam(self, cam: Camera) -> Camera:
        return replace(cam, zoom=cam.zoom / self.k, lens=cam.lens / self.k, centre=(cam.centre[0] / self.k, cam.centre[1] / self.k))

    def sky(self, ramp, *, centre=None, radius=400, **kw):
        return super().sky(ramp, centre=centre and (centre[0] / self.k, centre[1] / self.k), radius=radius / self.k, **kw)

    def solids(self, mesh, cam, **kw):
        return super().solids(mesh, self._cam(cam), **kw)

    def radiograph(self, mesh, cam, *a, **kw):
        return super().radiograph(mesh, self._cam(cam), *a, **kw)

    def disc_mask(self, x, y, r):
        return super().disc_mask(x / self.k, y / self.k, r / self.k)

    def mask(self, points):
        return super().mask([(x / self.k, y / self.k) for x, y in points])

    def shape(self, points, ramp, *, round_=0.0, **kw):
        return super().shape(points, ramp, round_=round_ / self.k, **kw)         # its points are converted by `mask`

    def rect(self, x, y, w, h, colour, alpha=1.0):
        if w <= 0 or h <= 0:
            return self
        x0, y0 = round(x / self.k), round(y / self.k)
        return super().rect(x0, y0, max(1, round((x + w) / self.k) - x0), max(1, round((y + h) / self.k) - y0), colour, alpha)

    def stroke(self, points, colour, *, width=1, dash=0, offset=0, **kw):
        size = lambda v: max(1, int(v / self.k + 0.5))
        return super().stroke(np.asarray(points, float) / self.k, colour, width=size(width), dash=dash and size(dash), offset=offset / self.k, **kw)

    def disc(self, x, y, r, colour, alpha=1.0):
        return super().disc(x / self.k, y / self.k, max(r / self.k, 0.71), colour, alpha)

    def picture(self, rgba, x, y, **kw):
        from PIL import Image

        size = (max(1, round(rgba.shape[1] / self.k)), max(1, round(rgba.shape[0] / self.k)))
        return super().picture(np.array(Image.fromarray(rgba.astype(np.uint8)).resize(size, Image.Resampling.BOX)), x / self.k, y / self.k, **kw)

    def glow(self, x, y, r, colour="#fff2b0", amount=1.0):
        return super().glow(x / self.k, y / self.k, r / self.k, colour, amount)

    def shift(self, dx, dy):
        return super().shift(dx / self.k, dy / self.k)


def _blur(a: np.ndarray, r: int) -> np.ndarray:
    for ax in (0, 1):
        p = np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], mode="constant")
        c = np.cumsum(p, axis=ax, dtype=np.float64)
        n = a.shape[ax]
        a = ((np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, np.arange(n), ax)) / (2 * r + 1)).astype(np.float32)
    return a


def palette_of(pixels: np.ndarray, n: int) -> np.ndarray:
    """n colours that represent these pixels. A colour that covers little (a face, a flower) also gets its place: a palette by area alone would give it to the sky."""
    q = np.clip(pixels.reshape(-1, 3), 0, 255).astype(np.int64) >> 3
    _, where, count = np.unique(q[:, 0] * 1024 + q[:, 1] * 32 + q[:, 2], return_inverse=True, return_counts=True)
    c = np.stack([np.bincount(where.ravel(), pixels.reshape(-1, 3)[:, k]) for k in range(3)], 1) / count[:, None]
    keep = count >= max(1, count.sum() * 5e-5)                                   # not the odd pixel of an edge
    c, w = c[keep], count[keep] ** 0.4
    if len(c) <= n:
        return np.rint(c).astype(np.float32)
    scale = np.sqrt([0.55, 0.77, 0.33])
    p = c * scale
    chosen = [int(w.argmax())]
    far = ((p - p[chosen[0]]) ** 2).sum(1)
    while len(chosen) < n:                                                       # first the most different ones, then each moves to the middle of what it represents
        chosen.append(int((far * w).argmax()))
        far = np.minimum(far, ((p - p[chosen[-1]]) ** 2).sum(1))
    m = p[chosen]
    for _ in range(12):
        near = ((p[:, None] - m[None]) ** 2).sum(2).argmin(1)
        mass = np.bincount(near, w, minlength=n)
        m = np.where(mass[:, None] > 0, np.stack([np.bincount(near, p[:, k] * w, minlength=n) for k in range(3)], 1) / np.maximum(mass, 1e-9)[:, None], m)
    return np.unique(np.rint(m / scale), axis=0).astype(np.float32)


def to_palette(img: np.ndarray, pal: np.ndarray, threshold: np.ndarray, mix: float = 0.35) -> np.ndarray:
    """Nearest colour of the palette, mixing the two nearest in a Bayer pattern where the original is between them."""
    h, w = img.shape[:2]
    out = np.empty((h, w, 3), np.float32)
    weight = np.array([0.55, 0.77, 0.33], np.float32)
    for y in range(0, h, 64):
        a = img[y:y + 64].reshape(-1, 1, 3)
        d = (((a - pal[None]) * weight) ** 2).sum(2)
        first = d.argmin(1)
        near = d[np.arange(len(d)), first]
        d[np.arange(len(d)), first] = np.inf
        second = d.argmin(1) if pal.shape[0] > 1 else first
        far = d[np.arange(len(d)), second] if pal.shape[0] > 1 else near + 1
        share = np.sqrt(near) / (np.sqrt(near) + np.sqrt(far) + 1e-6)             # 0 = exactly the first, 0.5 = halfway
        pick = np.where(threshold[y:y + 64].ravel() * mix > (0.5 - share) + mix * 0.5, second, first)
        out[y:y + 64] = pal[pick].reshape(-1, w, 3)
    return out


__all__ = ["GLASS", "MIX", "PIXEL", "RAYS", "SCALE", "Canvas", "Coarse", "H", "W", "bayer", "choose", "palette_of", "rgb", "to_palette"]
