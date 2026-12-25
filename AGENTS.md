# AGENTS.md

VectorFrames turns a request ("make a vertical Spanish short about <repo>") into a finished MP4. You do the whole production
and you judge it; the user gives the idea and receives the video.

## Start here (any agent, any session)
```bash
python3 -m vectorframes setup              # new machine: .venv with every package, ffmpeg, ffprobe and edge-tts (not Node)
python -m vectorframes doctor              # what this machine is missing and how to install it (works before installing)
python -m vectorframes status              # every project: stage, what is wrong, what to read, the next command
python -m vectorframes new <slug> --request "<what the user asked for>" --language es   # only a script or a storyboard? add --deliver script
python -m vectorframes read vf-video-workflow --project <slug>
```
Then repeat: `status <slug>`, do what it says, `status <slug>`. If `python` does not exist, use `python3`.

## Styles (named or chosen by you)
"Usa el estilo Vecinos para crear un video de..." (or vector-irasutoya) asks for a look that is already decided, in `styles/`. `new --request "<their words>"` recognises it, writes it in brief.md and
puts its pieces in look.py; `status` then tells you when to read it. For a project that exists: `python -m vectorframes styles vecinos --project <slug>`. For a picture without a video:
`python -m vectorframes styles vecinos`, then draw with its rules. `python -m vectorframes styles` lists them all. Two styles can be mixed ("mezcla pixelbeat y vector-irasutoya", `--style a,b`): brief.md names both and video.py is ready for it. A name that is not there: say so and show the list, do not invent it.
**When the user does not name a style**, run `python -m vectorframes styles` and `python -m vectorframes tools` before writing `art.md`. Prefer adopting a built-in style that fits, or combining strengths and pieces from more than one style (`--style a,b`) with ready-made tools, rather than drawing everything from scratch with plain primitives.

**The user gives pictures as a reference** (`.jfif`, `.webp`, a folder): `python -m vectorframes reference <files>` before opening them; many readers return those formats as bytes. It writes PNGs, one sheet, the colours and the shadow. Never trace or commit them.

## Tools (named or chosen by you)
"Usa la Mano Gigante para llevarse la palabra" asks for one piece, by the name it has in README.md; several can be combined, with or without a style. `new --request "<their words>"` writes them in brief.md (`- Tools:`) and `status` tells you when to read each one. An effect asked for without its name ("un bosque con niebla") is recognised too; `Maybe:` is a hint, you decide. `[approved by the user]`: do not change its look.
For a project that exists, or a picture without a video: `python -m vectorframes tools mano-gigante [--project <slug>]`. `python -m vectorframes tools` lists them all. What the user named has to be seen or heard in the video; even when the user did not name any, use the built-in tools and `vf-motion-fx` (`python -m vectorframes moves`) whenever they make the video stronger.

## Skills: read before each stage (mandatory)
Do not write a deliverable from what you already know about scripts or storyboards. At the start of each stage run
`python -m vectorframes read <skill> --project <slug>`, read it whole, and then the references it lists whose condition is true.
The command works in every agent, whatever its own skill loader does, and records what this production has consulted. The
review of a stage does not open until its skills have been read.

| When | Skill | Delivers |
|---|---|---|
| A video is requested or continued | `vf-video-workflow` | the loop |
| Before writing about anything | `vf-research` | research.md |
| After research, before any narration | `vf-storytelling` | story.md |
| To write the narration | `vf-scriptwriting` | script.md |
| Before drawing anything | `vf-art-direction` | art.md (written); later look.py, styleframes |
| To draw anything: an SVG or illustration on its own (`python -m vectorframes draw`), or the figures, places and diagrams of a video | `vf-illustration` | .svg and .png, or pieces for look.py |
| The user names the Mano, Lápiz, Goma, Imán or Lupa Gigante, or something is grabbed, written by hand, underlined, rubbed out, attracted or enlarged | `vf-giant-props` | a scene, or a .gif or .svg |
| The user names the Globo Terráqueo, the Mapa Animado or one of their animations (Vuelo por el Globo, Giro al Lugar, Zoom al País, Ruta con Paradas, Travesía en Barco, Mapa de Datos), or a country, a city, a journey or data by country is shown | `vf-maps` | a scene, or a .gif or .svg |
| A place, a background, a street, a shop or a room is seen, a character stands in a world with light and shadow, or the user names the Escenarios 3D, the tienda de consolas, the puesto de fideos or a moment of the day (amanecer, mañana, mediodía, tarde, noche) | `vf-places` | a scene, or a file with `place(light)` and the sheet of its five moments |
| The user names the Efectos Espectaculares, a meteorite, a tsunami, a volcano, an eclipse or zero gravity, or a hook needs something enormous | `vf-spectacle` | a scene, and its sound |
| The user names the Efectos Climáticos, or there is rain, a storm, thunder, a tornado, heat, a desert, a sandstorm, snow, fog, petals, autumn, an aurora, a rainbow or a flood in a scene, or a story of terror | `vf-weather` | a scene, and its sound |
| The user names Energía y Magia, or there is a portal, an aura, glowing particles, speed lines, or a change of place that has to be an event | `vf-magic` | a scene, its sound, or the passage between two |
| The user names the Efectos de Destrucción, or something explodes, burns, smokes, collapses, cracks or trembles in a scene | `vf-destruction` | a scene, and its sound |
| The user names the Fallos Digitales, or there is a glitch, a bug, a blue screen, a crash, a blackout, sparks or a world in pixels | `vf-faults` | a scene, and its sound |
| The user names the Efectos de Celebración, or there is confetti, fireworks, a party, or coins or banknotes that fall in a scene | `vf-celebration` | a scene, and its sound |
| The user wants a whole medical short like the one of the snakebite ("un short médico de...", "qué pasa en tu cuerpo si..."): `new --request` prepares it with a film to begin from | `vf-medical-short` | the MP4 |
| The user names the Cuerpo por Dentro or the Serpientes, or a scene of any video is medical: a haemorrhage, a wound, a bite, an infection, how something heals | `vf-body` | a scene |
| The user names the ShapeGuys, or wants a shape, an object, a product or a logo to come alive with eyes, brows and sometimes legs | `vf-shapeguys` | a scene, or a .gif or .svg |
| The user names the Línea de Tiempo (en Camino, Cinta, Sendero, Horizonte or Épocas), or there is a history in dates, a wait of years or periods to compare | `vf-timelines` | a scene, or a .gif or .svg |
| The user names Movimientos Vivos, Cámara 3D, Shaders, Deformación Elástica, Trazos a Mano or Trucos Visuales, or anything has to move, shine, bend, be marked by hand, open or break; **before writing keyframes** look at `python -m vectorframes moves` | `vf-motion-fx` | a scene, or a .gif or .svg |
| To decide what is seen, **always written and reviewed before drawing** | `vf-storyboarding` | storyboard.md; later boards |
| Whenever you write look.py or video.py | `vf-video-build` | scenes, MP4 |
| To animate | `vf-motion-design` | video.py |
| To add, change or remove music | `vf-music` | `## Music` in storyboard.md |
| Music of high quality, a new song or sound (pixelbeat too) | `vf-composing` | the song, and `build/music.png` opened |
| To design the sound | `vf-sound-design` | sound_design.py, mix.m4a |
| A short video without a voice in which everything falls on the music (`new` sees it in the request, or `--format pulse`), or the style pixelbeat | `vf-pulse` (instead of the stages above) | beats.md, video.py, MP4 |
| At each of the five gates | `vf-creative-review` | reviews/ |

`python -m vectorframes skills` prints this from the registry (`.claude/skills/registry.json`).

## Between sessions
`status` shows what past videos taught about the current stage (`projects/LESSONS.md`; detail with `python -m vectorframes lessons show <id or words>`). When the user corrects you, or something cost you several
rounds, save it: `python -m vectorframes lessons add "<instruction>" --stage <stage> --why "<what happened>"`, and commit it. No other memory survives.

## Autonomy
The default mode is `autonomous`: nobody approves scripts, storyboards or scenes. You review them with
`critique <slug> <gate>`, correct the defects and go on. Do not ask the user for creative decisions. The only routine thing they provide is
the voice, and work continues while it arrives. brief.md changes to `assisted` or `supervised` only if the user asks.
Never use a paid or online voice service for a final video; a local engine is used only if the user configured it.
`voice <slug> --test` (edge-tts, online) exists for tests and benchmarks: timing a script, trying boards or animation, draft renders.

## Music in three commands
The tool composes and synthesizes original music offline (needs numpy, installed by `setup`): never look for tracks or services.
```bash
python -m vectorframes music list
python -m vectorframes music set <slug> <mood>     # then `- Music: 0 on "word"` (1 soft .. 3 full; the music never stops) in the scenes where the story changes
python -m vectorframes music check <slug>
python -m vectorframes music analyze <slug>              # you cannot hear: figures and a picture; `mix` writes build/music.png: open it
python -m vectorframes music new <slug> --like <mood>    # no mood fits: write chords, melody and drums in song.md
```
Then `python -m vectorframes mix <slug>` joins voice, music and effects; without a recording, `music preview <slug>` gives an MP3.

## Engineering rules
- **A friction is a bug.** If a command, check or skill misleads you or limits a video, fix it here with a test before going on.
- Keep the core stdlib-only and deterministic. All animation is evaluated in Python and baked per frame on the
  global frame grid; the JS runtime only applies values.
- HTML contract (tested):
  - a `window.__timelines[id]` adapter;
  - no `data-layer`;
  - no template-literal selectors;
  - no CSS `transform-origin`;
  - no external scripts.
- Element ids must be unique per scene (the compiler prefixes them with `s{i}_` per scene and `ov_` for overlays).
- ffmpeg and ffprobe are found with `vectorframes.tools`, never called by bare name; no binaries in git.
- No network at render or transcription time. Whisper only loads local models (`models install`).
- **Never commit video or audio of a project** (recordings, music, mixes): `projects/*/audio/` and `build/` are ignored. Keep a copy of the voice outside the VM and say where it is.
- Before committing: `pytest` and `ruff check .`.
- Errors a user can fix end in one `error:` line that says what to do next; `VECTORFRAMES_DEBUG=1` shows the traceback.
- Skills have one copy, in `.claude/skills/`. After changing a skill's `name`, `description` or references, update `registry.json` and run
  `python -m vectorframes skills sync`, then `skills check` (tested). Keep every document under 12 KB so that no agent receives it cut.
- A check may block only what is objectively missing, false or against policy. Never make a creative recipe an error: agents then fill it in.
  Why, and what code cannot verify: `docs/SKILLS.md`.
- External skills and repositories are read, never run or installed. What is taken is rewritten in our own words and credited in `docs/CREDITS.md`.
- Report measured facts (lint result, duration, LUFS, parity MAE, intake warnings); never invent quality scores.
- All repository text (code, docs, skills, commits) is in English. On-screen text and narration use the
  video's language.
