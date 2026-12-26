---
name: vf-pulse
description: Use when the user asks for the style pixelbeat or dithering (pixelado, dithered pixels) or for a short vertical video without a voice in which every action is synchronised with music and sound effects - satisfying loops of machines, bodies, processes, repositories or games; also when it shows gears, engines, pistons, chains or motors, or opens an object to see its inside (cortes, capas, rayos X). Planning it in beats, drawing it with vectorframes.pulse, tying sound to picture, checking and reviewing it.
---

# Pulse: videos in which everything falls on the beat

There is no narration. The music is the clock, the action is the text and the sound is the reward. You write one list of events; it moves the picture and it makes the sound.

## The procedure
```bash
python -m vectorframes new <slug> --request "<what they asked, with the words: estilo pixelbeat>" --language es
python -m vectorframes status <slug>                    # after every step: it says what is next
python -m vectorframes check <slug>                     # research, beats.md, grid, reading time, safe area, loop
python -m vectorframes safe <slug>                      # the frames inside TikTok, Reels and Shorts: open the image. Give no `y` to v.sign: its place is just under their tabs
python -m vectorframes preview <slug> --beats 8 8.25 8.5 12    # those moments, while you draw
python -m vectorframes boards <slug>                    # every beat, in review/beats_*.png: open them all
python -m vectorframes critique <slug> pulse            # the review
python -m vectorframes render <slug>                    # MP4 in build/, with its rhythm measured
python -m vectorframes rhythm <any.mp4> --sheet         # the same measure for a reference that the user gives
```

Pixels mixed with another style, characters or the giant hand: "Sharp scenes on the beat" in `references/api.md`.

## 1. Research (vf-research)
Three facts or more with their source. This format needs **a real number that can be seen and heard**: turns per minute, beats per day, stars per week, frames per second. If the topic has none, it is a topic for another format.

## 2. beats.md, before drawing
**Question.** What is asked on the first frame. "How does a hard disc read?" is a question; "The hard disc" is not.

**Tempo.** If the thing turns or beats, its real speed gives the tempo: `tempo_for(7200)` gives 112.5 bpm and 64 times slower, so that one turn is one beat and doubling the speed doubles the hits and raises them an octave.
If it does not, choose: 90 to 105 for the body and nature, 110 to 125 for machines, 125 to 140 for games and lists. 28 to 36 seconds are 14 to 18 bars.

**Map.** Parts of 8 or 16 beats. The shape that the references share, and why it works:

| Beats | What | Why |
|---|---|---|
| 0..8 | the thing at full strength, with the question already written | the feed gives you one second |
| 8..12 | it stops, slows down or opens | a promise: now you will see |
| 12..48 | three or four numbered parts, each one a question of two words, each with its own action and its own sound | something new every 4 seconds |
| one beat inside it | it thins out: only pad and bass, a held picture that still drifts | the next hit weighs double |
| 48..56 | everything together, faster at every beat (×2, ×2, ×2) | the payoff is felt before it is understood |
| 56..63 | one sentence that is remembered, on the picture of the start | it stays with them |
| 63..64 | the question opens again (`v.sign(63, 64 + 7.75, ...)`) | the loop has no seam |

The song has its own skill: read `vf-composing` before writing it.

It is not a law. Change it when the topic has a better one (a countdown, a race, a list that fills), and write why.

**In each part ask: what is the smallest action here that deserves a sound?** A bit read, a tooth that passes, a commit that arrives. Those small ones, many and exact, are what satisfies. Then ask which one is the big one, and leave the beat before it almost empty, never silent.

## 3. Draw and sound, part by part
Write events first, then draw with their names:
```python
v.on("latch", [12, 14, 16], "clack")                     # seen and heard
c.glow(x, y, 20 + 30 * v.glow("latch", t), GOLD, v.glow("latch", t))   # 1 on the hit, gone in a tenth of a second
angle = track(ck.to_beat(t), [(12, 0.0), (14, 0.6)], over=0.25)        # it travels just before the beat and ARRIVES on it
```
- **Arrive on the beat, do not leave on it.** The eye accepts a hit when the piece stops, not when it starts to move.
- The hit is seen in one frame: a piece that stops, a light, a jump of one or two pixels, a ring. Four things for the big ones, one for the small ones.
- The same action always has the same sound. A row of equal ones climbs (`climb=True`) or walks through the chord (`step=[0, 4, 7]`).
- Between hits something continues: the camera drifts, the disc turns, the light moves. Never a frozen frame, the music included: it never goes silent. Open `build/music.png` after every mix.
- **A machine, or the inside of anything**: read `references/machines.md` before drawing it. Gears, chains, engines, pistons and electric motors are ready, and so are cuts, layers that open one per beat, and X-rays.
- **Name what is seen.** In a video that explains, who watches does not know what the parts are: each one gets a dot, a line, its name and what it does in four words when it appears (`v.tag`, `v.name`), and who acts speaks in balloons (`v.say(a, b, text, "leo")`: with the id of who speaks, the place comes alone).
- Look at each part as soon as it draws: `preview --beats`. At full size at least once: big pixels hide errors in a small sheet.
- What moves too fast to be seen needs `@v.blur`.

## 4. Check, look, review, render
`check` measures; it does not judge. Open every sheet of `boards`: is each beat different from the one before? Does each part have its own framing? Can each tag be understood without the others?
Then the review. **You cannot hear it**: say that the sound was measured (grid, level, tone) and that nobody has listened to it.

## Weak and strong
Weak: a gear that turns to a beat while signs explain it. The picture is a background and the music is glued on. Cover the text and nothing is learned.
Strong: a head passes over a row of magnets; each change of direction clicks and lights a 1; eight clicks write an H; by the fourth letter the viewer is reading HOLA from the rhythm. The information IS the rhythm.

Weak: everything hits on every beat with the same strength. Strong: ticks on the quarters, a thump per bar, a beat with only the pad, and one boom.
