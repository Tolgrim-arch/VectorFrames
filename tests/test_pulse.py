"""Videos tied to the music: time, slow motion, letters, dithering, sound, projects without a voice, and the meter of rhythm."""

import re

import pytest

np = pytest.importorskip("numpy")
import itertools

from PIL import Image

from vectorframes import beats, dither, rhythm, styles
from vectorframes.cli import main
from vectorframes.guide import status
from vectorframes.pulse import (
    Belt,
    Camera,
    Canvas,
    Clock,
    Paint,
    Pulse,
    Song,
    Spin,
    box,
    copies,
    gear,
    ground,
    hud,
    join,
    letters,
    ribbon,
    step,
    synth,
    tempo_for,
    track,
)

RED = Paint(("#400000", "#a00000", "#ff4040"))


# ----------------------------------------------------------------------------- time
def test_a_length_that_would_not_loop_is_refused_with_the_tempos_that_do():
    with pytest.raises(ValueError, match="Use bpm") as e:
        Clock(121, 16)
    near = float(re.search(r"= ([\d.]+)\)", str(e.value))[1])
    assert abs(near - 121) < 0.5
    assert Clock(112.5, 16).frames == 1024


def test_the_machine_gives_the_tempo():
    assert tempo_for(7200) == (112.5, 6)
    with pytest.raises(ValueError, match="hits_per_turn"):
        tempo_for(50)


def test_every_turn_of_a_spin_falls_on_the_beat_even_after_a_glide():
    ck = Clock(112.5, 16)
    spin = Spin(ck, 7200, [(0, 1), (8, 64), (48, 32), (52, 1)], glide=[0, 3, 0, 0])
    for a, z, each in ((11, 48, 1), (48, 52, 0.5)):
        said = [ck.to_beat(t) for t in spin.hits() if a - 1e-6 <= ck.to_beat(t) < z - 1e-6]
        assert np.allclose(said, np.arange(a, z, each), atol=1e-4)
    assert spin.loops and spin.shown_rpm(ck.at(20)) == 112.5 and spin.divider(ck.at(50)) == 32
    turns = [spin.turns(t) for t in np.linspace(0, ck.duration, 500)]
    assert all(b >= a for a, b in itertools.pairwise(turns))


def test_a_movement_arrives_on_its_beat():
    keys = [(0, 0.0), (8, 1.0), (16, 3.0)]
    assert track(6.9, keys, over=1) == 0 and track(8, keys, over=1) == 1 and 0 < track(7.5, keys, over=1) < 1 and track(99, keys) == 3
    assert step(2.0, 1) == 2 and step(2.5, 1) == 2


# ----------------------------------------------------------------------------- pixels
def test_the_alphabet_has_the_letters_of_spanish_and_no_two_are_alike():
    text = "ABCDEFGHIJKLMNÑOPQRSTUVWXYZÁÉÍÓÚÜ0123456789¿?¡!%×→"
    for size in ("small", "big", "huge"):
        shapes = [letters.line(ch, size) for ch in text]
        assert len({(s.shape, s.tobytes()) for s in shapes}) == len(text)
    assert letters.width("HOLA", "big") > letters.width("HOLA")
    with pytest.raises(ValueError, match="漢"):
        letters.line("漢")


def test_a_solid_uses_only_the_colours_of_its_paint_and_mixes_only_neighbours():
    c = Canvas(line="#000000").fill("#0000ff")
    c.solids(join([gear(12, 3, 1, RED, name="g"), box(1, 6, 1, RED, name="b")]), Camera((0, 0, 0), 0.4, -0.5, 30))
    seen = {tuple(p) for p in c.image().reshape(-1, 3)}
    allowed = {(0, 0, 255), (0, 0, 0), (0x40, 0, 0), (0xA0, 0, 0), (0xFF, 0x40, 0x40)}
    assert seen <= allowed and len(seen) >= 4
    assert c.image()[320, 180].tolist() != [0, 0, 255]


def test_a_row_of_the_rasteriser_leaves_no_holes():
    c = Canvas(line="#00ff00").fill("#0000ff")
    c.solids(box(8, 8, 1, Paint(("#ff0000",), flat=1)), Camera((0, 0, 0), 0.0, 0.0, 30, 0.3), outline=False)
    red = c.image()[..., 0] == 255
    for row in red[np.nonzero(red.any(1))[0]]:
        at = np.nonzero(row)[0]
        assert len(at) == at[-1] - at[0] + 1


def test_the_filter_keeps_the_size_and_gives_a_few_colours(tmp_path, capsys):
    y, x = np.mgrid[0:96, 0:60]
    Image.fromarray(np.stack([x * 4, y * 2, 255 - x * 4], -1).astype(np.uint8)).save(tmp_path / "a.png")
    assert main(["dither", str(tmp_path / "a.png"), "--colors", "8"]) == 0
    b = np.asarray(Image.open(tmp_path / "a_dither.png").convert("RGB"))
    assert b.shape == (96, 60, 3) and len(np.unique(b.reshape(-1, 3), axis=0)) <= 8
    assert (b[::4, ::4] == b[3::4, 3::4]).all()                                # whole pixels of 4x4
    out = dither.image(tmp_path / "a.png", tmp_path / "two.png", palette=["#000000", "#ffffff"])
    assert len(np.unique(np.asarray(Image.open(out)).reshape(-1, 3), axis=0)) == 2
    assert main(["dither", str(tmp_path / "a.png"), "-o", str(tmp_path / "a.png")]) == 2 and "same file" in capsys.readouterr().err


# ----------------------------------------------------------------------------- one list for picture and sound
def small(bars=2, bpm=120, song=True):
    ck = Clock(bpm, bars)
    v = Pulse(ck, Song(ck, "arcade", [(0, "kick hat bass")]) if song else None)
    v.on("hit", ck.every(1), "thump")

    @v.draw
    def picture(c, t):
        c.fill("#202040")
        c.disc(180, 320, 40 + 90 * v.glow("hit", t), "#ffcc00")
        hud.wave(c, 180, 320, v.since("hit", t))

    return v


def test_the_same_events_are_seen_and_heard():
    v = small(song=False)
    assert v.glow("hit", 0.5) == 1 and v.count("hit", 0.6) == 2 and v.since("hit", 0.1) == pytest.approx(0.1)
    x = v.mix()
    assert x.shape == (round(4 * synth.SR), 2) and np.abs(x).max() <= 1
    e = np.abs(x).sum(1)
    k = int(0.02 * synth.SR)
    for beat in range(1, 8):
        i = round(beat * 0.5 * synth.SR)
        assert e[i:i + k].mean() > 1.5 * e[i - 2 * k:i - k].mean()
    assert v.check() == []


def test_check_says_what_a_viewer_would_notice():
    v = small(4)
    v.times.clear()
    v.events.clear()
    v.on("hit", [0, 1.07], "tick")
    v.on("quiet", 2)
    v.sign(4, 4.5, ["UNA FRASE LARGA", "QUE NO DA TIEMPO"])
    v.tag(8, 12, "BOTONES DE LA APP", (200, 300), (300, 360))
    said = "\n".join(v.check())
    for part in ("off the beat: 1", "nothing happens for", "seen but silent: quiet", "needs about", "buttons of the app"):
        assert part in said, part


def test_mistakes_say_what_to_write():
    v = small()
    with pytest.raises(ValueError, match="clack"):
        v.on("x", 0, "crash")
    with pytest.raises(KeyError, match="hit"):
        v.glow("nope", 1)
    with pytest.raises(ValueError, match="outside"):
        v.on("x", 99, "tick")
    with pytest.raises(ValueError, match="engine"):
        Song(v.clock, "jazz", [])


def test_a_render_is_measured_on_the_beat(tmp_path, capsys):
    out = small(4).render(tmp_path / "v.mp4", crf=30)
    r = rhythm.measure(out)
    assert (r.duration, r.fps) == (8, 30) and abs(r.bpm - 120) < 0.3
    assert r.on_grid > 0.8 and r.together == 1 and r.error_ms < 8
    assert main(["rhythm", str(out), "--sheet"]) == 0
    assert "on the grid" in capsys.readouterr().out and (tmp_path / "v_beats.png").is_file()
    d = dither.convert(out, colors=6)
    assert d.name == "v_dither.mp4" and rhythm.measure(d).duration == 8


# ----------------------------------------------------------------------------- projects without a voice
MAP = "## Question\nq\n## Tempo\n- 120\n## Map\n- 0..4: a gear | a clack\n- 4..8: a light | a bell\n- 8..16: both | all\n## Loop\nit closes"


def test_the_words_of_the_user_start_a_project_without_a_voice(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    for said in ("Usa el estilo pixelbeat para un short del corazón", "Usa el estilo Pulso para un short del corazón", "Usa el estilo dithering para un short del corazón", "con el estilo pixelado dithering", "in the Dithering style"):
        assert styles.named_in(said) == "pixelbeat"
    assert styles.named_in("qué es el dithering") == ""
    assert main(["new", "late", "--request", "Usa el estilo dithering para un short del corazón"]) == 0
    d = tmp_path / "projects" / "late"
    assert not (d / "script.md").exists() and (d / "beats.md").is_file() and beats.is_pulse(d)
    assert "research" in str(status(d))
    assert main(["voice", "late"]) == 2 and "has no voice" in capsys.readouterr().err
    (d / "research.md").write_text("## Facts\n" + "\n".join(f"- fact {i} | https://example.com/{i} | 2026-12-22" for i in range(3)), encoding="utf-8")
    assert "'## Map' is empty" in str(status(d))
    (d / "beats.md").write_text(MAP, encoding="utf-8")
    assert "nothing happens in video.py yet" in str(status(d))
    assert main(["preview", "late", "--beats", "0", "4"]) == 0
    assert (d / "build" / "sheet.png").is_file()
    assert main(["render", "late"]) == 2 and "not rendered" in capsys.readouterr().err
    assert main(["status"]) == 0 and "late" in capsys.readouterr().out


def test_the_plan_is_read():
    assert beats.plan_problems(MAP) == []
    for a, b, says in ((" | a clack", "", "not what is heard"), ("- 4..8", "- 5..8", "nothing between beats 4 and 5"), ("- 8..16", "- 2..16", "in order"), ("it closes", "", "'## Loop' is empty")):
        assert any(says in p for p in beats.plan_problems(MAP.replace(a, b))), says


def test_the_first_video_of_this_kind_has_no_measured_problem():
    v = beats.load(styles.HOME.parent / "projects" / "disco-duro" / "video.py")
    assert v.check() == []


def test_a_sign_may_cross_the_loop_and_one_that_does_not_is_a_jump():
    def video(*sign):
        v = Pulse(Clock(120, 2), None)
        v.on("hit", range(8), "tick")
        v.sign(*sign, ["¿CÓMO LEE UN", "*DISCO DURO*?"], note="AHORA", note_at=2)
        v.draw(lambda c, t: c.sky(("#101030", "#202050")))
        return v

    ck = Clock(120, 2)
    good, bad = video(7, 8 + 5), video(0, 5)
    assert not [p for p in good.check() if "loop" in p] and [p for p in bad.check() if "The signs are what changes" in p]
    text = lambda v, beat: v.canvas(ck.at(beat)).image()[90:160, 106:254]                # without the stripes of its sides, which move
    assert np.array_equal(text(good, 1), text(bad, 1)) and np.array_equal(text(good, 3), text(bad, 3))
    assert not np.array_equal(text(good, 7.8), text(bad, 7.8))
    with pytest.raises(ValueError, match="less than the video"):
        good.sign(1, 10, ["NO"])


def test_the_song_never_stops_and_keeps_the_clock():
    ck = Clock(120, 8)
    m, _ = Song(ck, "engine", [(0, "kick"), (2, ""), (4, "all")], stops=[(15, 1)]).render()
    assert len(m) == round(ck.duration * synth.SR)
    level = [float(np.abs(m[i : i + 2400]).max()) for i in range(0, len(m) - 2400, 2400)]
    assert min(level) > 0.005


# ----------------------------------------------------------------------------- pieces for machines that cut
def test_a_belt_closes_and_its_links_keep_their_distance_and_look_outwards():
    b = Belt(3, 2, 30)
    p = np.array([b.at(s)[:2] for s in np.linspace(0, b.length, 1500)])
    d = np.hypot(*np.diff(p, axis=0).T)
    assert np.allclose(p[0], p[-1], atol=1e-6) and np.ptp(d) < 1e-4
    _x, y, a = b.at(b.straight / 2)
    assert y < 0 and abs(a) < 0.1                                            # along the bottom towards wheel 2
    assert np.allclose(b.links(20, b.length / 20)[0], b.links(20)[1])
    with pytest.raises(ValueError, match="Belt"):
        Belt(5, 1, 3)


def test_copies_are_the_same_as_moving_one_by_one():
    m, places = box(2, 1, 1, RED), [(0, 0, 0.0), (5, 1, 0.7, 2), (-3, 2, -1.2)]
    one = join([m.turn("z", q[2]).move(q[0], q[1], q[3] if len(q) > 3 else 0) for q in places])
    many = copies(m, places)
    assert np.allclose(one.v, many.v) and np.allclose(one.n, many.n) and len(set(many.g)) == 3 * len(set(m.g))
    assert len(copies(m, []).f) == 0


def test_ribbon_and_ground_show_their_outside():
    for m in (ribbon([(-3, 0), (0, 0.5), (3, 0)], 4, 0.5, RED), ground([-3, 0, 3], [0, 1, 0], -2, 4, RED)):
        q = m.v[m.f]
        volume = np.einsum("ij,ij->i", q[:, 0], np.cross(q[:, 1], q[:, 2])).sum() / 6
        assert volume > 0
        c = Canvas()
        c.solids(m, Camera((0, 0, 0), 0.4, 0.4, 20))
        assert c.px.any()


def test_a_motor_can_be_silenced_and_rasp_dirties_it():
    ck = Clock(120, 2)
    spin = Spin(ck, 12000, [(0, 1)])

    def sound(**kw):
        v = Pulse(ck, None)
        v.motor(spin, **kw)
        tr = synth.Track(ck.duration)
        v._sounds[0](tr)
        return tr.a[:, 0]

    half = sound(gain=lambda t: 0.0 if t < 2 else 1.0)
    n = len(half) // 2
    assert np.abs(half[: n - 200]).max() < 1e-6 < np.abs(half[n + 200:]).max()
    high = lambda x: (synth.band(x, 1500, 4000) ** 2).sum() / (x**2).sum()
    assert high(sound(rasp=1.0)) != pytest.approx(high(sound()), rel=0.05)


def test_the_balance_says_when_the_music_buries_the_action():
    ck = Clock(120, 2)
    v = Pulse(ck, Song(ck, "arcade", [(0, "all")]))
    v.on("latch", [1, 3, 5], "clack")
    v.music = 0.1
    assert "the hits are heard" in v.balance()
    v.music = 20
    assert "buried" in v.balance()


# ----------------------------------------------------------------------------- larger pixels
def _sized(pixel):
    v = Pulse(Clock(112.5, 16), pixel=pixel)
    v.sign(0, 8, ["HOLA"])

    @v.draw
    def picture(c, t):
        c.sky(("#102030", "#204060", "#306090"), centre=(180, 300), radius=400).solids(box(6, 6, 6, RED), Camera((0, 0, 0), 0.4, 0.3, 20, centre=(180, 330)))
        c.stroke([(20, 560), (340, 560)], "#ffffff").rect(30, 580, 1, 1, "#ffffff").glow(180, 330, 40)
        hud.write(c, "ABC", 40, 520, "#ffffff")
    return v


@pytest.mark.parametrize("pixel", [4, 5, 6])
def test_larger_pixels_show_the_same_picture_with_whole_pixels_and_legible_letters(pixel):
    fine, large = (np.array(_sized(p).image(0.5)).astype(float) for p in (3, pixel))
    assert large.shape == (1920, 1080, 3)
    art = large[800 // pixel * pixel:1500 // pixel * pixel]
    assert (art.reshape(-1, pixel, 1080 // pixel, pixel, 3) == art.reshape(-1, pixel, 1080 // pixel, pixel, 3)[:, :1, :, :1]).all()
    assert (large[240:380] == fine[240:380]).all(2).mean() > 0.35                 # the sign is the same, letter by letter
    assert np.abs(large[1560:1590, 120:200] - fine[1560:1590, 120:200]).mean() < 25                     # and so is what the picture writes
    small = lambda a: a.reshape(32, 60, 18, 60, 3).mean((1, 3))
    assert np.abs(small(large) - small(fine)).mean() < 6


def test_a_pixel_that_does_not_fill_the_frame_is_refused():
    with pytest.raises(ValueError, match="use 3, 4, 5, 6, 8"):
        _sized(7)


# ---------------------------------------------------------------- sharp scenes with pixels inside
def mixed():
    from vectorframes import Rect

    ck = Clock(120, 2)
    v = Pulse(ck, Song(ck, "arcade", [(0, "hat")]))
    v.on("hit", [0, 4], "clack")
    v.sign(0, 4, ["*UNO*"], number=1)

    @v.scene(0, 4, "#ff0000")
    def one(s):
        return [Rect("r", x=s.of(lambda b: 200 + 100 * b), y=1500, w=200, h=200, fill="#00ff00")]

    @v.scene(4, 8, "#0000ff")
    def two(s):
        return [s.pixels("w", lambda c, t: c.rect(0, 0, 360, 640, "#ffff00"), w=540)]

    return v


def test_sharp_scenes_and_pixels_live_in_the_same_video(tmp_path):
    v = mixed()
    a, b, c = (np.asarray(v.image(v.clock.at(beat), 1).convert("RGB")).astype(int) for beat in (1, 3, 5))
    assert a.shape == (640, 360, 3) and tuple(a[10, 350]) == (255, 0, 0)
    assert tuple(a[500, 100]) == (0, 255, 0) and tuple(b[500, 100]) == (255, 0, 0) and tuple(b[500, 166]) == (0, 255, 0)
    assert tuple(c[10, 10]) == (0, 0, 255) and tuple(c[320, 180]) == (255, 255, 0)
    assert (np.abs(a[60:180] - [255, 0, 0]).sum(axis=2) > 60).any(), "the sign is above the scene"
    v.render(tmp_path / "x.mp4", start=1.8, end=2.2)
    assert (tmp_path / "x.mp4").stat().st_size > 1000


def test_scenes_cover_every_beat_once():
    ck = Clock(120, 2)
    for parts, why in (([(0, 4), (5, 8)], "4"), ([(0, 5), (4, 8)], "4")):
        v = Pulse(ck, Song(ck, "arcade", [(0, "hat")]))
        for a, b in parts:
            v.scene(a, b)(lambda s: [])
        with pytest.raises(ValueError, match=why):
            v.image(0.0, 1)
    with pytest.raises(ValueError, match="fit"):
        v.scene(4, 9)


def test_a_sign_is_a_card_from_its_first_drawing():
    v = mixed()
    first = np.asarray(v.image(v.clock.at(0), 1).convert("RGB")).astype(int)[:200]
    assert (np.abs(first - [255, 0, 0]).sum(axis=2) > 60).any(axis=0).sum() > 40


def test_the_size_that_the_user_chose_is_the_one_of_every_new_video():
    v = _sized(4)
    assert (Pulse(Clock(112.5, 16)).pixel, Pulse(Clock(112.5, 16)).mixing) == (v.pixel, v.mixing) == (4, 0.75)
    assert v.image(0.5, 1).size == (360, 640) and v.image(0.5).size == (1080, 1920)


def test_drawings_that_are_held_are_drawn_once_and_the_signs_still_move():
    from vectorframes.pulse import film

    v = mixed()
    times = [2.1, 2.2, 2.3]                                                      # the second scene stands still; no sign is open there
    v.sign(4.3, 5, ["*DOS*"])
    together = film.held(v, times, 1 / 3)
    alone = [film.frame(v, t, 1 / 3) for t in times]
    for a, b in zip(together, alone, strict=True):
        assert np.abs(np.asarray(a).astype(int) - np.asarray(b).astype(int)).max() < 12
    assert list(v._frames(times, 1)) == [np.array(x).tobytes() for x in together]
