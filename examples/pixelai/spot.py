"""PixelAI-Tools vertical spot (9:16, ~45 s), driven by the narration's word timings.

Every cut and every asset reveal is placed on the word that names it (see `palabras.json`,
produced by `python -m vectorframes transcribe narracion.m4a --script guion.txt`).
"""

from __future__ import annotations

from itertools import pairwise
from pathlib import Path

from vectorframes import Audio, Composition, Ellipse, Group, Rect, Scene, Text, keys, loop, pop_in, wiggle
from vectorframes.align import load_words
from vectorframes.captions import caption_elements, find_phrase
from vectorframes.shapes import camera, flash, iso_box, pixel_art, visible

HERE = Path(__file__).parent
W, H = 1080, 1920
BG, INK, GREEN, CYAN, MAGENTA, RED, WHITE = "#0b0f14", "#141b24", "#39ff88", "#00e5ff", "#ff2bd6", "#ff3b3b", "#f4f7fb"
MONO = "'JetBrains Mono', monospace"

words = load_words(HERE / "palabras.json")


def T(phrase: str, after: float = 0.0) -> float:
    return find_phrase(words, phrase, after=after)[0]


# ----------------------------------------------------------------------------- sprites
SLIME = ["....GGGG....", "..GGGGGGGG..", ".GGGGGGGGGG.", ".GGWKGGWKGG.", "GGGWKGGWKGGG", "GGGGGGGGGGGG",
         "GGGGGMMGGGGG", "GGGGGGGGGGGG", ".DDDDDDDDDD.", "..DD....DD.."]
SLIME_P = {"G": "#39ff88", "D": "#1fa85a", "W": "#ffffff", "K": "#0b0f14", "M": "#0b0f14"}
GEM = ["...CCC...", "..CWCCC..", ".CWCCCCB.", "CCCCCCCBB", ".CCCCCBB.", "..CCCBB..", "...CBB...", "....B...."]
GEM_P = {"C": "#00e5ff", "W": "#e9feff", "B": "#0a8fb0"}
TREE = ["...LLL...", "..LLLLL..", ".LLHLLLL.", "LLLLLLHLL", ".LLLLLLL.", "LLHLLLLLL", ".LLLLLLL.", "...TT....", "...TT....", "..TTTT..."]
TREE_P = {"L": "#2ecc71", "H": "#7dffb0", "T": "#8a5a3c"}
SKULL_BAD = ["..xxxx..", ".xxxxxx.", "xxoxxoxx", "xxxxxxxx", ".xx..xx.", "..xxxx.."]


def typed(id: str, text: str, t0: float, *, x: float, y: float, size: float = 40, color: str = GREEN, cps: float = 28) -> Group:
    """Terminal typing: one monospace glyph per element, revealed at `cps` characters per second."""
    g = Group(id, x=x, y=y)
    adv = size * 0.6
    for i, ch in enumerate(text):
        if ch == " ":
            continue
        g.add(Text(f"{id}c{i}", text=ch, x=i * adv + adv / 2, size=size, weight=700, family=MONO, fill=color,
                   opacity=visible(t0 + i / cps)))
    return g


def chip(id: str, label: str, t: float, *, x: float, y: float, fill: str, color: str = BG, size: float = 44) -> Group:
    w = len(label) * size * 0.64 + size * 1.2
    g = Group(id, x=x, y=y, children=[Rect(f"{id}b", w=w, h=size * 1.7, r=size * 0.85, fill=fill),
                                      Text(f"{id}t", text=label, size=size, weight=800, family=MONO, fill=color)])
    g.scale(pop_in(t, dur=0.35))
    return g


def window(id: str, *, x: float, y: float, w: float, h: float, title: str) -> Group:
    return Group(id, x=x, y=y, children=[
        Rect(f"{id}bg", w=w, h=h, r=28, fill=INK),
        Rect(f"{id}bar", y=-h / 2 + 34, w=w, h=68, r=28, fill="#1d2633"),
        *[Ellipse(f"{id}d{i}", x=-w / 2 + 44 + i * 40, y=-h / 2 + 34, rx=11, ry=11, fill=c) for i, c in enumerate((RED, "#ffb000", GREEN))],
        Text(f"{id}tt", text=title, y=-h / 2 + 34, size=28, weight=600, family=MONO, fill="#7f8ea3"),
    ])


# ----------------------------------------------------------------------------- scenes (local time)
def s1_hook(dur: float) -> Scene:
    s = Scene("hook", dur, background="#1a0d12")
    blurry = Group("blur", x=W / 2, y=860)
    for i, row in enumerate(SLIME):  # each pixel row glitches on its own
        r = pixel_art(f"row{i}", [row], {**SLIME_P, "G": "#5d8f6e", "D": "#40604c"}, px=58, y=(i - len(SLIME) / 2) * 58)
        r.x = wiggle(7, 26, seed=i + 2)
        blurry.add(r)
    ghost = pixel_art("ghost", SLIME, {k: RED for k in SLIME_P}, px=58, x=W / 2 + 18, y=860, opacity=0.35)
    ghost.x = wiggle(9, 30, seed=11, base=W / 2 + 18)
    cam = camera("cam1", W, H, [ghost, blurry], scale_x=keys((0, 1), (dur, 1.18, "linear")), scale_y=keys((0, 1), (dur, 1.18, "linear")))
    s.add(cam)
    title = Group("t1", x=W / 2, y=330, rotation=wiggle(6, 2.5, seed=4), children=[
        Rect("t1b", w=900, h=150, r=20, fill=RED),
        Text("t1t", text="¿PIXEL ART BORROSO?", size=74, weight=900, fill=WHITE)])
    title.scale(pop_in(0.15, dur=0.4))
    s.add(title)
    s.add(Text("err", text="ERROR: artifacts=37  scale=???", x=W / 2, y=1250, size=34, weight=700, family=MONO, fill=RED,
               opacity=loop((0, 1), (0.12, 0.2, "hold"), (0.24, 1, "hold"))))
    return s


def s2_logo(t0: float, dur: float) -> Scene:
    s = Scene("logo", dur, background="#000000")
    tl = lambda p: T(p, after=t0) - t0
    s.add(flash("f2", W, H, 0.0, color=GREEN))
    t_logo = tl("PixelAI Tools")
    icon = pixel_art("icon", ["PPPP.", "P...P", "PPPP.", "P....", "P...."], {"P": GREEN}, px=44, x=W / 2, y=640)
    icon.scale(pop_in(t_logo - 0.25, dur=0.5, ease="back_out"))
    icon.rotation = keys((t_logo - 0.25, -90), (t_logo + 0.25, 0, "snappy"))
    s.add(icon)
    name = Text("name", text="PixelAI-Tools", x=W / 2, y=880, size=118, weight=900, fill=WHITE)
    name.scale(pop_in(t_logo, dur=0.45))
    s.add(name)
    s.add(Text("tag", text="Motor determinista CLI", x=W / 2, y=1000, size=52, weight=600, family=MONO, fill=CYAN,
               opacity=keys((t_logo + 0.4, 0), (t_logo + 0.7, 1))))
    s.add(Rect("bar", x=W / 2, y=1080, w=560, h=8, fill=GREEN, scale_x=keys((t_logo + 0.3, 0), (t_logo + 0.8, 1, "smooth"))))
    return s


def s3_engine(t0: float, dur: float) -> Scene:
    s = Scene("engine", dur, background=BG)
    tl = lambda p: T(p, after=t0) - t0
    s.add(flash("f3", W, H, 0.0))
    win = window("term", x=W / 2, y=470, w=960, h=520, title="~/pixelai — zsh")
    win.y = keys((0, -300), (0.35, 470, "snappy"))
    s.add(win)
    s.add(typed("l1", "$ pixelai validate receta.json", 0.3, x=90, y=330))
    s.add(Text("ok1", text="✓ receta válida", x=W / 2 - 220, y=400, size=36, weight=700, family=MONO, fill=CYAN, opacity=visible(1.6)))
    s.add(typed("l2", "$ pixelai render receta.json", 1.9, x=90, y=480))
    s.add(Text("ok2", text="✓ slime.png  64×64  seed=7", x=W / 2 - 140, y=550, size=36, weight=700, family=MONO, fill=CYAN,
               opacity=visible(tl("diseñado"))))
    # sprite assembling pixel by pixel
    t_build, px = 0.9, 40
    build = Group("build", x=W / 2, y=1000)
    n = 0
    for y, row in enumerate(SLIME):
        for x, c in enumerate(row):
            if c == ".":
                continue
            ts = t_build + n * 0.022
            build.add(Rect(f"p{y}_{x}", x=(x - 5.5) * px, y=(y - 4.5) * px, w=px, h=px, fill=SLIME_P[c],
                           scale_x=pop_in(ts, dur=0.25), scale_y=pop_in(ts, dur=0.25)))
            n += 1
    build.y = loop((0, 1000), (0.6, 985, "smooth"), (1.2, 1000, "smooth"))
    s.add(build)
    s.add(chip("c1", "PYTHON CLI", tl("Python"), x=W / 2 - 230, y=1280, fill=GREEN))
    s.add(chip("c2", "RECETAS VALIDADAS", tl("comandos"), x=W / 2 + 150, y=1180, fill=CYAN))
    s.add(chip("c3", "PARA AGENTES DE IA", tl("agentes"), x=W / 2, y=1300, fill=MAGENTA, color=WHITE))
    for i, (cx, cy) in enumerate(((210, 1100), (880, 930), (260, 840), (820, 1140))):  # sparkle when "producción" lands
        tp = tl("producción")
        s.add(pixel_art(f"spk{i}", [".W.", "WWW", ".W."], {"W": WHITE}, px=14, x=cx, y=cy,
                        scale_x=keys((tp + i * 0.05, 0), (tp + 0.2 + i * 0.05, 1.4, "back_out"), (tp + 0.6 + i * 0.05, 0)),
                        scale_y=keys((tp + i * 0.05, 0), (tp + 0.2 + i * 0.05, 1.4, "back_out"), (tp + 0.6 + i * 0.05, 0))))
    return s


def s4_montage(t0: float, dur: float) -> Scene:
    s = Scene("montage", dur, background="#0f1620")
    tl = lambda p: T(p, after=t0) - t0
    grid = Group("grid", x=W / 2, y=900)
    for i in range(-6, 7):  # isometric floor grid
        grid.add(Rect(f"gx{i}", x=i * 80, y=i * 40, w=1400, h=3, fill="#1d2b3a", rotation=-26.565))
        grid.add(Rect(f"gy{i}", x=i * 80, y=-i * 40, w=1400, h=3, fill="#1d2b3a", rotation=26.565))
    grid.y = loop((0, 900), (2, 940, "linear"))
    s.add(grid)
    beats = [("edificios", "ISOMÉTRICOS 2:1"), ("criaturas", "CRIATURAS"), ("naturaleza", "NATURALEZA"),
             ("gemas", "GEMAS + VFX"), ("sprite stacks", "SPRITE STACKS")]
    times = [tl(p) - 0.08 for p, _ in beats] + [dur]
    for i, (_, label) in enumerate(beats):
        a, b = times[i], times[i + 1]
        if i:
            s.add(flash(f"fl{i}", W, H, a, color=CYAN, dur=0.12))
        asset = _asset(i, a, b)
        asset.opacity = visible(a, b)
        s.add(asset)
        s.add(chip(f"lab{i}", label, a, x=W / 2, y=360, fill=(GREEN, CYAN, GREEN, MAGENTA, CYAN)[i],
                   color=WHITE if i == 3 else BG, size=52))
        s.elements[-1].opacity = visible(a, b)
    return s


def _asset(i: int, a: float, b: float) -> Group:
    cx, cy = W / 2, 980
    if i == 0:
        g = Group("bld", x=cx, y=cy + 260)
        g.add(iso_box("b1", 420, 420, 300, top="#9be7ff", left="#3a7bd5", right="#2a5aa0"))
        g.add(iso_box("b2", 300, 300, 260, top="#c3f1ff", left="#4a8be5", right="#3168b8", x=10, y=-300))
        for k in range(3):
            g.add(Rect(f"win{k}", x=50 + k * 50, y=-120 - k * 25, w=28, h=60, fill="#ffe14d", rotation=-26.565))
    elif i == 1:
        g = pixel_art("slm", SLIME, SLIME_P, px=46, x=cx, y=cy)
        g.scale_y = loop((0, 1), (0.25, 0.86, "smooth"), (0.5, 1.04, "smooth"), (0.75, 1, "smooth"))
    elif i == 2:
        g = Group("nat", x=cx, y=cy, children=[pixel_art(f"tr{k}", TREE, TREE_P, px=26 + k * 8, x=(k - 1) * 260, y=40 - k * 30,
                                                          rotation=wiggle(1.2, 3, seed=k + 3)) for k in range(3)])
    elif i == 3:
        g = Group("gemg", x=cx, y=cy, children=[pixel_art("gem", GEM, GEM_P, px=48)])
        for k in range(8):  # VFX ring
            ang = k * 45
            g.add(Group(f"ray{k}", rotation=loop((0, ang), (3, ang + 360, "linear")), children=[
                Rect(f"rayr{k}", x=300, w=40, h=10, r=5, fill=WHITE, opacity=loop((0, 0.9), (0.4, 0.2, "smooth"), (0.8, 0.9, "smooth")))]))
        g.y = loop((0, cy), (0.7, cy - 30, "smooth"), (1.4, cy, "smooth"))
    else:
        g = Group("stack", x=cx, y=cy + 120)
        for k in range(9):  # sprite stack: rotated slices piled up
            g.add(Rect(f"sl{k}", y=-k * 26, w=300 - abs(k - 4) * 18, h=300 - abs(k - 4) * 18, r=12,
                       fill=("#ff2bd6", "#ff5ce0", "#ff8de9")[k % 3], scale_y=0.5,
                       rotation=loop((0, 0), (4, 360, "linear"))))
    g.scale_x = keys((a, 0.3), (a + 0.3, 1, "punch"))
    if i != 1:
        g.scale_y = keys((a, 0.3), (a + 0.3, 1, "punch"))
    return g


def s5_rig(t0: float, dur: float) -> Scene:
    s = Scene("rig", dur, background=BG)
    tl = lambda p: T(p, after=t0) - t0
    s.add(flash("f5", W, H, 0.0, color=MAGENTA))
    t_qa = tl("control de calidad")
    # rigged creature: body + arm bones (UI overlay)
    rig = Group("rig", x=W / 2, y=760, opacity=visible(0, t_qa + 0.4))
    rig.add(pixel_art("rbody", SLIME, SLIME_P, px=40))
    for side in (-1, 1):
        arm = Group(f"arm{side}", x=side * 250, y=40, rotation=loop((0, -25 * side), (0.5, 25 * side, "smooth"), (1.0, -25 * side, "smooth")))
        arm.add(Rect(f"armr{side}", x=side * 70, w=140, h=36, r=18, fill="#1fa85a"))
        arm.add(Rect(f"bone{side}", x=side * 70, w=140, h=8, r=4, fill=MAGENTA))
        arm.add(Ellipse(f"j{side}", rx=16, ry=16, fill=MAGENTA))
        rig.add(arm)
    rig.add(Rect("spine", y=-10, w=10, h=300, r=5, fill=MAGENTA, opacity=0.8))
    rig.add(Ellipse("hip", y=140, rx=18, ry=18, fill=MAGENTA))
    rig.scale(pop_in(0.1, dur=0.4))
    s.add(rig)
    s.add(chip("bones", "RIGGING 2D", tl("rigging"), x=W / 2, y=330, fill=MAGENTA, color=WHITE, size=52))
    s.elements[-1].opacity = visible(0, t_qa)
    # QA review sheet
    card = Group("qa", x=W / 2, y=820, opacity=visible(t_qa))
    card.add(Rect("qab", w=860, h=880, r=36, fill="#f4f7fb"))
    card.add(Text("qat", text="REVIEW SHEET", y=-360, size=58, weight=900, family=MONO, fill=BG))
    rows = [("contratos", "Contrato"), ("puntajes", "Puntaje"), ("hojas de revisión", "Hoja de revisión")]
    for k, (cue, label) in enumerate(rows):
        tc = tl(cue)
        y = -200 + k * 150
        card.add(Text(f"qr{k}", text=label, x=-120, y=y, size=48, weight=700, fill=BG, opacity=visible(tc - 0.1)))
        card.add(Group(f"ck{k}", x=300, y=y, children=[Ellipse(f"ckb{k}", rx=46, ry=46, fill=GREEN),
                                                       Text(f"ckt{k}", text="✓", size=60, weight=900, fill=BG)]).scale(pop_in(tc, dur=0.35)))
    for k, (fmt, cue) in enumerate((("PNG", "PNG"), ("GIF", "GIF"))):
        tc = tl(cue)
        card.add(chip(f"fmt{k}", fmt, tc, x=-150 + k * 300, y=300, fill=(CYAN, MAGENTA)[k], color=BG if k == 0 else WHITE, size=64))
    card.scale(pop_in(t_qa, dur=0.4))
    s.add(card)
    return s


def s6_end(t0: float, dur: float) -> Scene:
    s = Scene("end", dur, background="#000000")
    tl = lambda p: T(p, after=t0) - t0
    s.add(flash("f6", W, H, 0.0))
    sprites = [(SLIME, SLIME_P), (GEM, GEM_P), (TREE, TREE_P)] * 3
    t_card = tl("Búscalo")
    for k, (rows, pal) in enumerate(sprites):
        gx, gy = (k % 3 - 1) * 300, (k // 3 - 1) * 300
        tile = Group(f"tile{k}", x=W / 2 + gx, y=820 + gy, opacity=visible(0, t_card), children=[
            Rect(f"tb{k}", w=270, h=270, r=24, fill=INK), pixel_art(f"ts{k}", rows, pal, px=18)])
        tile.scale(pop_in(0.05 + k * 0.07, dur=0.35))
        s.add(tile)
    for k, (word, col) in enumerate((("CÓDIGO LIMPIO", GREEN), ("REPRODUCIBLE", CYAN), ("CONTROL TOTAL", MAGENTA))):
        cue = ("Código", "Resultados", "Control")[k]
        s.add(chip(f"v{k}", word, tl(cue), x=W / 2, y=260, fill=col, color=BG if k < 2 else WHITE, size=54))
        s.elements[-1].opacity = visible(tl(cue), (tl("Resultados"), tl("Control"), t_card)[k])
    end = Group("endcard", x=W / 2, y=820, opacity=visible(t_card))
    end.add(pixel_art("eicon", ["PPPP.", "P...P", "PPPP.", "P....", "P...."], {"P": GREEN}, px=36, y=-260))
    end.add(Text("e1", text="Tolgrim-arch/", y=-40, size=78, weight=800, family=MONO, fill="#9fb0c5"))
    end.add(Text("e2", text="PixelAI-Tools", y=70, size=104, weight=900, family=MONO, fill=WHITE))
    gh = chip("gh", "en GitHub", tl("GitHub"), x=0, y=230, fill=GREEN, size=58)
    end.add(gh)
    end.scale(pop_in(t_card, dur=0.5, ease="back_out"))
    s.add(end)
    s.add(Text("cta", text="lleva tus juegos al siguiente nivel ▶", x=W / 2, y=1210, size=40, weight=700, family=MONO, fill=CYAN,
               opacity=keys((tl("lleva"), 0), (tl("lleva") + 0.3, 1))))
    return s


# ----------------------------------------------------------------------------- assemble
AUDIO_END = words[-1].end
cuts = [0.0, T("Eso se acabó"), T("el motor"), T("Con un solo comando"), T("Necesitas"), T("Código limpio"), AUDIO_END + 0.8]
cuts = [round(c - (0.08 if i else 0), 3) for i, c in enumerate(cuts)]  # cut a hair before the word
durs = [b - a for a, b in pairwise(cuts)]
scenes = [s1_hook(durs[0]), s2_logo(cuts[1], durs[1]), s3_engine(cuts[2], durs[2]), s4_montage(cuts[3], durs[3]),
          s5_rig(cuts[4], durs[4]), s6_end(cuts[5], durs[5])]

composition = Composition(width=W, height=H, fps=30, title="PixelAI-Tools spot", scenes=scenes,
                          audio=Audio(str(HERE / ("mezcla.m4a" if (HERE / "mezcla.m4a").exists() else "narracion.m4a"))))
composition.overlay(*caption_elements(
    words, "neon", y=1500, until=composition.duration,
    keywords=["PixelAI", "Python", "determinista", "isométricos", "criaturas", "naturaleza", "gemas", "rigging", "GitHub"],
))
