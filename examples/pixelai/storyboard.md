# Storyboard — PixelAI-Tools spot (as built)

Vertical 9:16, 1080×1920, 30 fps, 45.2 s. Narration: `narration.m4a` (Spanish, commercial TTS voice).
Word timings: `words.json` (Whisper small matched to `script.txt`). Sound: `sound_design.py` → `mix.m4a`.

## Style bible
- Palette: near-black #0b0f14, ink #141b24, neon green #39ff88, cyan #00e5ff, magenta #ff2bd6, error red #ff3b3b.
- Type: Inter 900 for titles, JetBrains Mono 700–800 for terminal, chips and captions (`neon` preset, y = 1500).
- Motion language: pixel-by-pixel builds, `punch` pops, hard cuts with a flash, rising reward ladders in sound.

## Scenes

| # | Scene | Starts on word | Start (s) | Visual | Camera | Sound |
|---|---|---|---|---|---|---|
| 1 | hook | "Tu" | 0.00 | Blurry, glitching pixel slime; red question title shakes | push-in 1.0→1.18 | glitch, retro-damage, error |
| 2 | logo | "Eso se acabó" | 4.60 | Black, green flash; pixel P icon spins in on "PixelAI"; name + tagline | static | cinematic-hit, riser→logo-reveal |
| 3 | engine | "el motor" | 7.92 | Terminal types validate/render; slime builds pixel by pixel; chips on Python/comandos/agentes | window drop-in | tick, pop ladder, sparkle |
| 4 | montage | "Con un solo comando" | 16.86 | Isometric grid; one asset per named word: building, slime, trees, gem + VFX, sprite stack | grid drift | punch ladder, bounce, magic-burst |
| 5 | rig | "Necesitas" | 25.74 | Rigged slime with bones; review sheet with checks on contratos/puntajes/hojas; PNG/GIF badges | static | power-up, confirm ladder, pickups |
| 6 | end | "Código limpio" | 35.84 | Asset grid; value chips; end card Tolgrim-arch/PixelAI-Tools + "en GitHub" | static | blip ladder, cinematic-hit, achievement, stinger |

## Known weaknesses (user feedback)
- Animation polish: several scenes are static compositions with pops; camera language is minimal.
- Storytelling: the narration came first; the visual story follows it literally instead of building its own arc.
See `docs/ROADMAP.md` (storyboard system, storytelling).
