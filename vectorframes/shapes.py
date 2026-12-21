"""Reusable vector builders: pixel-art sprites, isometric boxes, camera rigs, flashes."""

from __future__ import annotations

from typing import Any

from vectorframes.animation import Anim, Key
from vectorframes.elements import Element, Group, Path, Rect


def _n(v: float) -> str:
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def pixel_art(id: str, rows: list[str], palette: dict[str, str], px: float = 24, **kw: Any) -> Group:
    """Pixel sprite as vector paths (one path per colour), centred on its origin.

    rows: strings of palette keys; '.' or ' ' is transparent.
    """
    h, w = len(rows), max(len(r) for r in rows)
    ox, oy = -w * px / 2, -h * px / 2
    paths: dict[str, list[str]] = {}
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            c = row[x]
            if c in ". ":
                x += 1
                continue
            run = 1
            while x + run < len(row) and row[x + run] == c:
                run += 1
            paths.setdefault(c, []).append(f"M{_n(ox + x * px)} {_n(oy + y * px)}h{_n(run * px)}v{_n(px)}h{_n(-run * px)}z")
            x += run
    g = Group(id, **kw)
    for i, (c, ds) in enumerate(sorted(paths.items())):
        g.add(Path(f"{id}_{i}", d="".join(ds), fill=palette[c]))
    return g


def iso_box(id: str, w: float, d: float, h: float, *, top: str, left: str, right: str, **kw: Any) -> Group:
    """2:1 isometric box (flat-shaded, lineless); origin at the bottom-front corner."""
    hw, hd = w / 2, d / 2
    qw, qd = w / 4, d / 4
    # ground diamond corners: front (0,0), right (hw, -qw), back (hw-hd, -qw-qd), left (-hd, -qd)
    f, r, b, lft = (0, 0), (hw, -qw), (hw - hd, -qw - qd), (-hd, -qd)

    def poly(pts: list[tuple[float, float]]) -> str:
        return "M" + "L".join(f"{_n(x)} {_n(y)}" for x, y in pts) + "Z"

    up = lambda p: (p[0], p[1] - h)
    g = Group(id, **kw)
    g.add(Path(f"{id}_l", d=poly([lft, f, up(f), up(lft)]), fill=left))
    g.add(Path(f"{id}_r", d=poly([f, r, up(r), up(f)]), fill=right))
    g.add(Path(f"{id}_t", d=poly([up(f), up(r), up(b), up(lft)]), fill=top))
    return g


def camera(id: str, width: int, height: int, children: list[Element], **kw: Any) -> Group:
    """Group pivoting on the frame centre: animate its scale/rotation/x/y for punch-ins, shakes and drifts.

    Children use normal frame coordinates.
    """
    inner = Group(f"{id}_in", x=-width / 2, y=-height / 2, children=children)
    kw.setdefault("x", width / 2)
    kw.setdefault("y", height / 2)
    return Group(id, children=[inner], **kw)


def visible(t0: float, t1: float | None = None) -> Anim:
    """Opacity that switches on at t0 (and off at t1) with hard cuts."""
    ks = [Key(0, 0), Key(t0, 0, "hold"), Key(t0 + 0.001, 1, "hold")]
    if t1 is not None:
        ks += [Key(t1, 1, "hold"), Key(t1 + 0.001, 0, "hold")]
    return Anim(ks)


def flash(id: str, width: int, height: int, at: float, *, color: str = "#ffffff", dur: float = 0.18) -> Rect:
    """Full-frame flash frame for hard cuts."""
    return Rect(id, x=0, y=0, w=width, h=height, anchor="top_left", fill=color,
                opacity=Anim([Key(0, 0), Key(at, 0, "hold"), Key(at + 0.001, 0.9, "hold"), Key(at + dur, 0, "out")]))
