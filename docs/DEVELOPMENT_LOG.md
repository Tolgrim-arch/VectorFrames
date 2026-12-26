# Development log

## Origin
VectorFrames was split out of VectorAI-Tools (a vector-illustration improvement tool) once video work began to
dominate it. The goal is excellent short-form ads and vertical videos, operated by AI agents, rendered with
HyperFrames. The lessons carried over from VectorAI-Tools shaped the design:
- A CSS `transform` overrides the SVG `transform` attribute, and `transform-origin` re-centres it. So the
  runtime only sets the SVG `transform` attribute.
- Duplicate ids break DOM exporters, so ids are validated and prefixed per scene.
- Parity must be measured on real renders (ffmpeg frame grabs + MAE), not assumed.

## Milestones
1. **MVP**:
   - elements, AE-style animation (bezier eases, wiggle, loop, pop, stagger);
   - a baked-frame HyperFrames compiler with a dependency-free `__timelines` adapter;
   - Python preview and CLI.
   Demo spot: lint 0/0, parity MAE about 0.01.
2. **Audio, word timing, kinetic captions**:
   - ffmpeg conversion;
   - an offline forced aligner, improved in four iterations (see `benchmarks/README.md`);
   - an optional Whisper backend matched to the script;
   - captions with emphasis, hero words and karaoke;
   - global overlays, and a trimmed bake that keeps 125 caption words small.
   The PixelAI-Tools 45 s spot was cut on narration words.
3. **Offline Whisper model**:
   - published as a release asset by a manual GitHub Actions workflow, with a pinned revision and SHA-256 checks;
   - `models install` on any machine.
   Whisper's own decoder (PyAV) failed on this machine's version, so audio is decoded with ffmpeg and passed as
   samples.
4. **Procedural SFX**:
   - port of the author's SFX Studio DSP core with its 49 presets, sample-exact with the TypeScript original;
   - a `SoundDesign` layer: peak/end alignment, reward ladders, round-robin, panning, ambience, ducking,
     -14 LUFS.
   The PixelAI spot got 37 cues tied to words.
5. **Workflow and documentation** (this milestone):
   - `new` / `intake` / `review` commands;
   - five English skills encoding the user's production pipeline (script → user-recorded voice → storyboard →
     build → sound → review → render);
   - reproducible benchmarks;
   - a fix so scenes are baked on the global frame grid.

6. **Storytelling research**:
   - evidence review of TikTok, Reels and Shorts storytelling, with sources and confidence labels;
   - script and storyboard skills rebuilt around story engines, causal beats, open questions, a visual thread and
     a channel identity;
   - comment-bait calls to action removed, because Meta demotes them;
7. **Story engine** (rules moved from documentation into code, for every project):
   - `storyboard.py`: `storyboard.md` is executable. It sets cuts, camera, transitions, acting, text and sound;
   - `actor.py`: characters with 10 expressions and 12 actions, over any body;
   - `story.py`, `vectorframes check`: script and storyboard checks, including repetition against earlier projects.
     `render` stops on errors;
   - `vectorframes animatic`: a placeholder video before artwork or voice exist.
   Whether this raises retention is unknown until videos are published and measured.

8. **Any agent, no context** (found by following only the repository from a clean clone):
   - `doctor` and `status`: what the machine lacks, and where a project is, with the next command and skill;
   - commands take a project name; expected problems print one `error:` line with the next step, not a traceback;
   - `video.py` works before the voice exists (estimated times), and `render` refuses untimed voice or undrawn scenes;
   - `render` hides per-frame progress (about 900 lines) and checks the MP4 itself; HyperFrames telemetry is off;
   - `.agents/skills/` pointers for Codex and Antigravity. They follow the documented folders; not yet tried in either.

9. **One command per machine** (`vectorframes setup`), tried on a copy of the clone with no system ffmpeg:
   - ffmpeg comes from the `imageio-ffmpeg` wheel; HyperFrames also needs a real ffprobe, so a pinned one is downloaded
     from npm and both paths are passed to it (`HYPERFRAMES_FFMPEG_PATH`, `HYPERFRAMES_FFPROBE_PATH`);
   - `vectorframes voice` (edge-tts) is for tests only. Its `wss://` connection ignores `HTTPS_PROXY` and trusts only
     certifi, so the proxy and `SSL_CERT_FILE` are passed explicitly.
10. **Autonomous production** (user feedback: scripts and storyboards were filled-in forms, and every video needed a human director):
   - audit and reasons in `docs/SKILLS.md`: the checks themselves demanded the form, and the engine drew the generic character;
   - skills with references, a registry, and `read`, which delivers and records them in any agent;
   - review rounds (`critique`) instead of human approvals; `autonomous`, `assisted` and `supervised` modes;
   - `story.md`, `art.md`, `look.py` and drawn storyboards (`look`, `boards`); measured layout checks;
   - engine: gradients, blur, clips, strokes that draw themselves, movement along a path; no automatic sound, ambience or stand-in character;
   - rules removed from the checks: story engines, energy curve, BUT/SO joints, hook types, a turn every 8 seconds, "static scene" warnings.
   - tried with real agents on one brief, old against new: `evaluations/results.md`.
   This replaces the enforced parts of milestones 6 and 7.

11. **Sound measured, music added** (the user asked to check effects and music; there was no music at all):
    - at gain 1 the loudest 100 ms of the 49 presets spanned 24.5 dB, and 29.4 dB above 300 Hz, about what a phone speaker plays: `thud`, `landing` and `footstep` lost
      18-19 dB there, `whoosh` 13. Mixed effects now share one loudness and keep within 9 dB of it on a phone (`sound.polish`). The presets still match the
      original engine;
    - the export used ffmpeg's `loudnorm`, which rides the level and lifts silences; now one constant gain and a limiter;
    - the narration is brought to -16 LUFS before mixing;
    - `music.py`: seven moods composed from a seed, with parts tied to the story, that step back under the voice;
    - `examples/pixelai` keeps its approved mix with `polish=False`.
    - music is asked for in storyboard.md (`## Music`, `Music:` in the scenes), with `music set/check/preview` and its own skill, `vf-music`; `status`
      does not go past the animation without a decision;
    - an agent that had never seen the repository was asked only to add music, and did it; what slowed it down is fixed: `mix <project>` replaces
      running sound_design.py (which ended in a traceback without a recording), `set` takes `--volume` and `--ending`, `check` questions a music that
      changes too often, and a question added to a review protocol no longer reopens reviews that had passed.
    No agent can listen: whether it sounds good is for the user.
    The user listened (December 2026): good as background music, 10 % lower and then 5 % more. That level is now fixed (`MUSIC_GAIN`).

12. **Best of nine external repositories** (the user chose them; read as data, nothing run or installed, rewritten and credited in `docs/CREDITS.md`):
    - script: 18 hook formats with their first frame and how each fails, methods of professional writers with sources, `## Openings` and the `hooks` command, a `late-subject` warning (the defect that the
      last evaluation left untested);
    - look: about thirty style recipes tied to engine functions, and a pass that removes the machine look;
    - motion: a repertoire of named moves with their traps;
    - engine: `motion`, `technical`, `pixelscape`, `textures`, morphing in `Path`, new eases; `examples/kit.py` shows them;
    - memory: `lessons`, a committed file with titles in `status` and detail on demand. claude-mem gave the idea and was not installed: it adds hooks to every session, a second agent and telemetry by default;
    - frictions fixed: `preview` made one very long row, shrunk until unreadable; four tests failed on a machine without the preview packages; `parity.py` needed ffmpeg on the PATH.
    Checked: lint without errors or warnings, a draft MP4 of `examples/kit.py`, and its parity with the Python preview. Not checked: a whole video written with the new skills.

13. **Illustration** (the user asked for everything needed to make excellent SVGs, illustrations and SVG animations; VectorAI-Tools was read, not changed):
    - its 55 illustration skills became one, `vf-illustration`; its drawing modules were redesigned for this engine instead of copied;
    - new modules `colour`, `drawing`, `svgfile`, `character`, `space`, `nature`, `charts`, `particles`; the `draw` command with a sheet to judge a drawing; `iris` and `wipe` transitions; arcs in paths;
    - measured: 2,400 real SVG files (devicon, simple-icons, OpenMoji): 2,386 drawn, 14 refused with their reason (filters, masks, no shapes); in devicon two logos still differ from the original (poetry, hoppscotch: radial
      gradients). Animated SVG in Chromium against the Python preview: MAE 0.003 or less at seven moments; the HTML runtime with characters, changing colours and iris: 0.0002 or less on whole frames;
    - known limits: opacity of an imported group with overlapping shapes is applied to each shape; text in an exported SVG needs its font on the viewer's machine; resvg redraws the canvas for each clip, so previews full of `solid` take 1 to 2 s at full size.
    Not checked: a whole video made with these pieces.
14. **Flat hands, painted people, handmade finishes** (the user kept the first style of people, disliked detailed hands and sent four pictures for a second style):
    - `hand` draws one silhouette in one colour; pointing is an L of index and thumb, so that it cannot be read as an insult;
    - `painted.Painted`: proportions, edges and colours learnt from the pictures; the characters are new;
    - `finish=` on any element: a real SVG filter baked with the object, also in exported SVG; `handmade` trembles at 3 redraws per second;
    - found: resvg 0.5.0 applies the scale of a displacement twice, so previews came out shattered; `preview.svg_png` corrects its copy. Other viewers built on resvg will show exported SVGs with a finish wrongly; browsers are right;
    - measured in Chromium against the preview: ten painted people, MAE 0.008; the HTML runtime with finishes, 0.003 or less.
    Not checked: render time of a whole video full of finishes.
15. **Faces and bodies by pieces** (the user saw "same face syndrome" in the painted people and sent ten pictures):
    - `faces`: eyes, iris, lashes, brows, nose, mouth, skull and blush are independent, with their colours; one drawing of the face for both styles; eight bodies change torso, arms, legs and neck under every garment;
    - what is not said is chosen from the id, so a scene has different people without effort and each one is the same in all scenes;
    - `check_people` compares pieces, body, hair and colours; `draw`, `look`, `boards` and `critique` print its warnings;
    - the default eyes of `Character` are no longer one fixed pair: `Face(eyes="small", ...)` gives the previous ones; `lashes=` of `Painted` moved to `Face`.
16. **Corrections to the faces and 17 expressions** (the user reviewed the pieces one by one): `joined` and `ringed` smaller; lashes under the eye; flat eyelids without a line of their own, inside a contour that always stays, which ended the double lid; painted lips only for women; pupils in `bar`, `soft`, `split` and white ones; lips thin at the corners; `wide` nose turned over; six kinds of blush; eyes that become arcs, crosses or spirals, skin that turns red or green, and signs around the head.
17. **Styles with a name** (the user approved the painted people and wants to ask for them in one sentence): `styles/<name>/` with `STYLE.md`, `look.py` and images; `new` recognises
    "usa el estilo Vecinos" in the request, `styles <name> --project` applies it to a video that exists, and the stages that draw do not go on until it has been read.
18. **Silhouettes of the Vecinos** (the user found the women without a figure and the short sleeves like armour): `Body.curve` puts bust, waist, hips, thighs and calves in the outline, and every garment follows that
    profile; arms pass behind the bust; short sleeves are as wide as the arm. On the way, resvg sheared some painted pieces in previews when a filter region measured whole pixels: fixed in `finish.py`.
19. **Hair in two pieces** (the user asked for tails, pigtails, braids and fringes, a rounder bust, sleeves that cover the arm and curls without bald gaps): `hair=` is the cut and what is behind, `fringe=` the front, and any two combine.
    A braid over the shoulder is drawn between the chest and the head. People whose hair nobody said can get the new cuts, so some of them look different from before: say `hair=` to fix one.
20. **The Vecinos move over the floor, and GIFs** (the user asked to see them in several situations): `gait.py` solves hip, knee and ankle from where the feet are, so `walk`, `run`, `sit`, `stand`, `jump` and `dance` do not slide;
    whoever does not move keeps the legs of before, drawn in one piece. `gif` exports a loop, measures if it jumps when it repeats and warns if it is heavy. Known limit: a skirt, dress or coat does not fold when its owner sits.
21. **vector-irasutoya, the third style of people** (the user asked for the style of Irasutoya, in vector and moving, on the base of Vecinos): `Irasuto` inherits direction and gait from `Painted` and draws everything again: one shared face, 16 cuts of hair,
    35 feelings with their signs, 27 poses, animals and a robot, skirts that do fold when their owner sits. `irasuto_props` has 26 things, bubbles, titles and places. `alike` compares `tells` when a style gives everybody one face. `setup` installs the rounded font.
    The finish `felt` moves no edge: a displacement under 1 px does not wobble, it only leaves nicks, and without it previews are faster.
22. **Animals on four legs in vector-irasutoya** (the user asked for quadrupeds, such as dogs, rabbits and cats): `Pet` in `irasuto_pets.py`. The state is a set of points (hips, chest, head, feet) that postures, gaits, jumps and acts mix; legs are solved between them.
    A path can only morph between two shapes, so the body is a chain of flat discs and wedges of one colour, which bends freely and shows no joints. Walk, trot, gallop and hop differ in when each foot lands and how long it stays; a test measures that planted feet do not slide.
23. **Birds and animals of the farm in vector-irasutoya** (the user asked for pigeons, crows, gulls, eagles, sparrows, falcons, cows, pigs, chickens, ducks, geese and horses): cows, pigs and horses are rows of `Pet` with hoofs; `NOT_FOR` says what a species does not do.
    `Bird` in `irasuto_birds.py` shares `Beast` with `Pet`. An open wing is two flat pieces, each projected by a 2 x 2 matrix written as turn, scales, turn, because a `Group` has no shear. The water cuts a bird with a still clip: when it leaves the water, the clip goes 4000 units below.
24. **The giant hand and tools with a name** (the user asked for a jointed flat hand, and for a README where the tools are seen and called by name): `BigHand` draws one outline per frame (`Outline`) and holds the thing it touches, so contact never slips.
    `catalog.py` names 20 tools. A request that names one leaves it in brief.md and `status` asks to read it. A name that can also be a topic ("partículas") needs "usa" before it. A test joins the catalogue, `examples/tools.py` and README.md; `docs/images/tools.py` draws the pictures.
25. **Giant things for the hand** (the user asked for an eraser, a pencil, a magnet and a magnifying glass, useful, in the hand or alone): `bigtools.py`. The tool has the orders and the hand follows it (`BigHand.use`), so the same scene works with or without a hand.
    `Group` gained `mask=` and `hole=`, which may move: that is how the eraser removes something over any background. `handwriting.py` has an alphabet of one line, because set letters have no path that a pencil can follow.
    They have a skill of their own, `vf-giant-props`, so that an agent finds them by its description; in README.md the name is over each GIF. `erase(words=)` and `part()` came from writing its first example: "the last words" of a line had no box.
26. **The line of time** (the user asked for a tool that presents timelines): `chronology.py` reads the dates and directs (`play`, `go`, `whole`), `chronology_forms.py` draws five forms. Everything depends on one state, "from which order to which, and how far", so any form can rewind or be seen whole.
    Dates are days on one count, with their precision: it never says more than is known, and years before Christ work. Only `tape` and `lanes` measure time; the others are in order and can write the time that went by. The odometer hides its waiting digits from the layout check with ids that begin with deco.
    They have a skill of their own, `vf-timelines`, whose description names the five forms, and README.md has over each GIF the name to say. `tools` also understands those names ("Línea de Tiempo en Cinta").
27. **Maps and a globe** (the user asked for tools to show countries, journeys and ways between two points of the Earth): `geo.py` has the data by name and `world.py` draws it as `WorldMap` and `Globe`, with the same orders.
    `world.dat` stores each border once, and each point with the zoom from which it matters, so one file serves the whole planet and a small country. Outlines are drawn in the coordinates of the screen at every frame, because a scaled group would also scale its lines.
    On the ball, what is behind goes along the edge, country by country; it works because no country is wider than a quarter of the Earth. While the camera runs, less detail is stored. Labels choose their side by what they would cover.
    Their skill is `vf-maps`. Each of the six animations has a name over its GIF in README.md, in the description of the skill and in the catalogue; a test runs the recipes of the skill.
28. **Dithered videos tied to the music** (the user gave six references and asked for the tools to make videos like them): measured in `docs/research/PULSE.md`. `vectorframes/pulse/` is a second engine beside the vector one: a canvas of
    360x640 with z-buffer, ramps and Bayer steps, and a synthesizer, both reading one clock and one list of events. It needs numpy, so it belongs to the extra `preview` and not to the core.
    It has no voice, script or storyboard: `format: pulse` in a style starts a project with `beats.md`, one gate, and the same commands (`beats.py`). `voice`, `intake`, `hooks` and `animatic` refuse and say why.
    A check that listens was needed, because an agent cannot: `rhythm` compares the hits of the sound with the grid. Frictions fixed on the way: a killed render looked finished to `status` (now `_part.mp4` until it ends), and the
    palette of the filter turned small faces red (now it keeps rare colours).
29. **The library of movement** (the user asked for headbop, wiggle, 3D camera, rigging, deformation, lines by hand and shaders, "as if made by an expert in After Effects or Alight Motion"). Seven modules over one new idea in the engine: `Element.vary(t)`, any attribute of any node, baked per frame and applied by the runtime.
    `shaders.py` writes SVG filters whose numbers change; `deform.py` bends outlines (text through its glyphs) and cuts pictures in tiles; `camera3d.py` projects flat things and keeps native text while nothing turns; `moves.py`, `strokes.py` and `tricks.py` are built on them.
    Bones: weights by distance made elbows collapse; rigid moving least squares over points along each bone keeps the thickness. Preview (resvg) and Chrome were compared effect by effect: tiles and rotated blurs are avoided because they differ.
    The catalogue is the code: `python -m vectorframes moves` reads signatures and docstrings, so an agent finds a name, its arguments and its import in one command. The skill is `vf-motion-fx`; the six names are in README.md. The rule "no wiggle by default" became "alive, with a reason", because the author wants lively videos.
    Found on the way: `preview` did not notice repeated ids, and `render -o film.mp4` made a folder with that name. Both fixed.
30. **One GIF for each piece of movement** (the user asked for every animation in README.md, not five sheets): 135 small scenes in `examples/motion.py`, each with a drawing that explains the movement (a penguin that rocks, a flan that wobbles), and a table that `python docs/images/tools.py motion` writes with them.
    Every piece has a Spanish name in `library.SPANISH`, unique, shown under its GIF and understood by `python -m vectorframes moves cremallera`. A test joins library, scenes, names, files and README.
    `render_gif` writes once what repeats itself, so a dance is a third of the size (all of them: 11 MB). Found on the way: `moves scratch` hid one of its two pieces, and a point in px given to `pull` or `bulge` did nothing in silence; now it is an error that explains itself.
31. **Music** (the user asked to improve how it is made): `studio.py` replaces the thin additive instruments with synthesized ones, real drums, room, echo, side-chain and a soft master; it needs numpy. The composition gained sevenths and ninths,
    a melody in phrases of four bars on its own instrument, a walking note into the next chord and announced arrivals. `songfile.py` lets an agent write the song, and `musiclab.py` measures and draws it: an agent cannot hear, and the meter showed
    in the first try that the new bass was too heavy for a phone and the top too dull. Pulse keeps its sound, which the user had approved.
32. **The music of pixelbeat** moved to the instruments of `studio.py` (the user asked for the improvement): a pad of voice-led chords that never lets the sound stop, risers and crashes on the parts that add instruments, ghost notes, a walking bass at the end of a phrase. The clock, the patterns and `song.hz` did not change, so the picture stays in sync. `stops` became a breath instead of silence. Measured on disco-duro: the music at 900 to 3000 Hz is kept within 2 dB of the old one, so that the hits of the action are still heard.
33. **The skill `vf-composing`** (the user asked that any agent can write music as good or better): the recipe, a song of its own, the checks and the taste of the user. `mix` and `render` of a pixelbeat now also print the balance of music against the sounds of the action.
34. **Machines and X-rays in pixelbeat** (the user asked for gears, motors, pistons and chains ready to use, and for cuts that open an object layer by layer on the beat): `pulse/machines.py` and `pulse/xray.py`.
    Movement comes from the geometry (involute teeth, slider and crank, pins in the gaps of the sprocket, a field ahead of the rotor), and the tests measure it: teeth do not cross, rods keep their length, coils always push forward.
    A cut is not made in the mesh. In each pixel, the renderer counts how many times the ray enters and leaves each part beyond the plane; if it leaves once more, that pixel is solid. So any closed piece can be cut in any frame, even pieces that cross.
    The same count gives the thickness for X-rays. Found on the way: `tube` and `ground` were open at an end, so a cut would have shown them hollow; they are closed now.
35. **X-rays with a glass shell** (the user sent a picture: a dark shell with a bright edge, parts in full colour, and asked to cut them in half too). The first X-rays measured thickness: true, but the parts lost their colour and nobody could tell them apart. `Paint.veil` and `xray.see` replace them; `radiograph` stays for bodies.
    The light of the shell was measured in the picture: a narrow glow and a wide one inwards from the silhouette (blurs of the mask, so a box has it as well as a cylinder), and a line of one pixel. The merge of two features also taught that a method that `Coarse` overrides must not call itself through `self`: the camera would be converted twice.
36. **One size of pixel for pixelbeat** (the user did not notice the dithering, asked for larger pixels, found the double too much and chose 4 over 5 on the same video). The picture is drawn in `Coarse`, a canvas of fewer pixels that takes the same
    numbers as before, and the letters go on a canvas of 3 above it. 4.5 was not offered: pixels that do not divide 1080 and 1920 come out unequal.
37. **Styles that mix** (the user asked for the giant hand, living movement, pixelbeat, shaders, deformations, handmade and vector-irasutoya in one video). `new` kept only the first style and missed five of the seven names; now brief.md holds them all.
    `pulse/film.py` puts sharp scenes on the clock of pixelbeat, with windows of pixels inside, and crisp signs. `retimed`, `stepped` and `contour` came from the same video: a character frozen, held drawings, and line art of something that has no lines.
    A finish cut with straight edges what a blow widened for one drawing, because its filter was measured every 0.3 s: it now looks at the keys of the animations and at the moment that is drawn.
    The render was killed at a time limit of 30 minutes: resvg worked on filters far outside the picture. `crop.py` cuts them to the frame (a page of outlines went from 30 to 8 s), scenes that are held are drawn once, and `render` says how much is left.
38. **A video like that in half an hour** (the user asked why it had taken more than one). Half of the work had been the export, and nearly all of the export was resvg computing filters (385 ms for each million pixels of noise).
    `fastfilter.py` paints each filtered element with numpy, keeps what does not move, and gives resvg a picture. The same 38 s: from about 20 minutes to 6.6, with a similarity (SSIM) of 0.996 to the delivered video. Previews and boards gain the same.
    What it does not know (lights, linear colour) stays with resvg. Two traps: a pattern that is displaced needs the whole region of the filter, not only the part under the drawing, and an erosion must ignore what is outside the region.
    The user asked to see the render, and a comparison block by block found what the mean similarity hid: a fringe of one pixel in the neon (offsets were rounded, resvg cuts them) and small drawings one pixel out of place (a viewBox that does not start at 0). Compare the worst block of each frame, not the mean.
    The only visible difference left is a correction: resvg sheared some hills with a finish and left a thin crack across them.
39. **Chalk on the figures of vector-irasutoya** (the user asked for the chalk, a little smaller and subtle, on each figure by itself): the finish `soft_chalk` replaces `felt` in `Irasuto`, `Pet` and `Bird`. Its marks measure the same on the screen at any `size`
    (`Irasuto._brush`), each id has its own seed, and limbs have no patches of paint, which drew a disc on every knee. A filter belongs to its group: in animals, whose groups stand still while the body moves inside, the outline boiled, so `Beast._part` makes the filter ride on the body.
    With the chalk on, the user found the short finger lines of closed hands ugly and unnecessary: `Irasuto._hand` no longer draws them, and a test keeps every hand flat.
40. **A character from a picture** (the user sent a drawing and asked for its red-haired woman). What was missing went into `Irasuto`, not into one drawing: hair `sidelocks`, fringe `jagged`, feeling `sly`, a tie with a knot for shirts, and brows and stripes that keep the hue of dyed hair.
    Locks that fall over the shoulders are drawn twice, with the head and, under the chin, over the arms, so a hand on the cheek stays in front. New cuts stay out of the random choice: an id without `hair=` must keep the hair it had.
    The user named her Makima and asked to keep her: `irasuto_cast.py` holds the characters with a name, and `catalog.TOOLS` recognises them in a request ("usa a Makima").
41. **Faces, hands and signs from eight pictures** (the user sent them to have their vocabulary native in vector-irasutoya; redrawn, not traced). Ten feelings, five hands, six poses. What a face adds (blue forehead, thick brows, bags, cheek strokes, signs) are keys that any `feel` takes, and `fx` takes several.
    A hand at the nape needs the arm under the head: `_napes` draws it twice and switches, with the line of the ear masked by the arm. An elbow without a sleeve had a stray arc round it; the fold is now drawn on one side only.
    The first version of these hands copied the proportions of the pictures and the user found them enormous beside the others: every hand has the size of the fist, and a test measures them.
42. **The sprites of vector-irasutoya, looked at one by one** (the user asked for hands that hold, stronger faces, hair in two parts and an end to the bugs of arms and quadrupeds). A bent white sleeve showed a circle at the elbow because every piece had its rim: the rims are now one layer behind the body.
    Elbows are found by `_reach`, which also shortens an arm that comes towards us. `.hold` draws a thing between the palm and the fingers. A cut of hair is a dome, a fringe, a back and locks; `ROLLED` keeps the random choice as it was. The blush is clipped to the skull and goes under the hair.
    In `Pet`, `off` in `_chain` slides a chain to the edge of the body, so a belly has no strip under it. Hoofed front legs fold ahead; to stand straight they need slack given back in `_step`. Marks take the colour of the feeling (`_dye`).
43. **ShapeGuys** (the user sent six pictures of shapes with eyes and asked for characters with only eyes, pupils and brows, sometimes two legs, for adverts and to give life to objects). The pictures gave the grammar (straight lids, thick brows, half-dome shoes); the bodies are our own, because they will be used commercially.
    A face is a set of numbers and not a list of drawings, as in `Actor`: any mood turns into any other, and lids are circles cut by lines, stored as arcs. A lid that slopes used to hide the whole pupil when the eye looked towards the nose; `pupil` now looks for the nearest place where half of it is seen.
    The orders say where it goes; lean, jelly and what hangs are springs solved once at 120 steps per second, so each stop has its overshoot without keys. Feet are planted from the distance walked, and a test measures that they do not slide.
    `sounds()` places steps, landings and flights in a `SoundDesign`: writing those cues by hand for eleven characters was most of the work of the first video.
44. **The ShapeGuys take the look of vector-irasutoya** (the user asked for its colours, texture and style, with the same eyes, and for brows that are never black by default but the most characteristic colour of the figure, 20 % darker).
    The dark edge on the right of each body is gone: flat colour, `ink` lines and `soft_chalk`. The chalk is on each piece, inside its movement; a leg is now drawn from its hip along its own axis, because a leg redrawn under a still grain boils.
    `known_by` finds the colour: `main` when it is a colour; for white or grey things, the most vivid one by area. `brow_tone` measures lightness in OKLCH and goes further only when the brow would not be read on what is under it, which includes the parts that it crosses when it goes up (`crossed`): the first bag lost its brows on a flap of the same tone, and only the finished video showed it.
    Found on the way: who enters from below the floor already had its shadow on it.
45. **Warm brows** (the user found 20 % too much, and wanted a warm shade instead of a neutral one). Now 10 %, with the hue turned up to 14 degrees towards terracotta. Mixing with brown was tried first: it makes blues and greens grey.
46. **Brows with a character** (the user asked for thick and square, thin, hairy... "different personalities"). `shapeguys_brows.py`: eleven shapes along one line, so that every mood works with all of them, with habits of their own (rest, lean, agility, late hair). Each body has the one that suits it. The first version was too timid at the size of a phone; thin shapes also need more contrast than thick ones (`read`).
47. **Hands that hold, drawn again** (the user: thumbs on the wrong side, things taken badly, the dark fire out). The first grips were drawn as symbols; now each follows which way the palm looks. A palm to us (phone, coin) has its thumb on the inner side; one that looks inwards (mug, stick) passes the fingers in front and hides the thumb; whoever shows a sheet has the thumbs behind it.
    The elbow stays outside the body (`_bend`), and the forearm shortens instead. A box goes between the arms and the fingers. Each prop carries its grip (`held`), so `hold(thing)` is enough, and `held=` with the pose `hold` is the same thing.
    `timeline()` resolves each arm on its own: to let go of one thing used to take down the arms that held the next. A strip of frames of the change found that; a still picture did not.
48. **Twelve grips, one hand for each** (the user asked for hard criticism, and it was deserved: nearly the same block of a fist was glued to every thing). Each grip is now drawn from how that thing is taken: three fingers in the handle of a mug, tips that come round the edge of a phone, a pinch with three free fingers, a palm with fingers under a trophy, open hands under a box, a thumb on the buttons (`pad`, new).
    The user wants no lines inside a hand, so the fingers are apart by their silhouette: they open like a fan with a web at the root, and a test measures the gap. One thin line goes round the whole hand. Hands also reach a thing on a wide body, which they missed before.
49. **The ball of the sign of peace holds everything** (the user: the hands of 48 were out of the style, "uncanny valley"). They were correct and that was the fault: a figure with dots for eyes cannot have knuckles. `BALL` is now one shape for the fist, the signs and the eleven grips, with three low bumps for the shut fingers and at most a thumb or a first finger as thin as those of the sign of peace. The line of the hand is a crescent on the side of the thing, not a ring.
50. **Lit places: vector or 3D** (the user sent four illustrations and asked which technique gives that light). One scene in three techniques: vector shapes from geometry in metres look the same as real 3D (2.4 % apart), so places are described once and painted as vector,
    and in 3D only when the camera turns (`docs/research/BACKGROUNDS.md`, `examples/backgrounds/`). Comparing the two found a fault in each that looking at one alone had not shown.
51. **`reference`**: the pictures of the user were `.jfif`, and reading them gave pages of bytes. The command turns any picture into a PNG, makes a sheet and measures its colours and its shadows.
52. **A new resvg changed every preview without saying so**. A fresh `setup` installed resvg_py 0.6, which displaces right where 0.5 squared the amount, and the correction for 0.5 then flattened the brush in all previews. Nine tests showed it.
    The version is now fixed to 0.5 in `pyproject.toml`, and `preview.displaced` asks the installed one how it moves instead of assuming it.
53. **A small crayon for the places** (the user loved the lit scene, but the handmade edge of the 3D was "very large, not subtle at all"; the patch under the feet was discarded for the thrown shadow). Finish `crayon`, and wax marks in the 3D painter (see 54). Real 3D was then rendered inside HyperFrames for the first time (`examples/backgrounds/clip.py`),
    with the character on her feet while the camera walks, so 3D is now the painter for videos and vector the one for SVG. A shadow map needs the slope of the surface at each sample: with one bias for all, either light leaks under things or lit walls turn orange.
54. **No marks of a texture on the 3D** (the user: the shader made it ugly, the vector one was subtle and clean). The slanted wax went away and the 3D painter computes the formula of `Finish("crayon")`. A box now throws shadow with its faces towards the sun even if nobody sees them; light was slipping under the balcony.

55. **Lit places are a tool** (the user: "much better now, keep it so that future places are as beautiful"; five moments of the day for every ready place; a Japanese noodle stall). `places.py`, `places_gl.js`, `scenery/`, the command `place` and the skill `vf-places`. The morning is the approved light, untouched; the other four are the same recipe with other colours.
    Lessons: a shadow that enters from out of the picture has to change sides in the afternoon, because the sun does; a window half lit is a grey window, so things that shine are off or on; night is made by its lamps. HyperFrames waits for `window.__hf.buildReady` before the first frame, which is how the page gets its shaders ready.
    Found by looking and by testing: a place without characters had no shadows at all in 3D (its map was never painted, and every picture until then had somebody in it), and the full blue of the shadow gave a grey face to the cook behind his counter.
56. **Many ready places** (the user: "I want more reusable ready places": a Japanese house room by room, a station, a train stopped and moving, a temple, a festival, streets). Built from pieces with a frame of their own (`p.at(x, z, turn)`), so a stall or a facade is written once, facing us, and turned.
    Lessons: a room needs a second skin outside its walls or the sun draws an orange line in every corner; stalls turned 66 degrees show what they sell and at 90 they do not; light inside a shop has to reach its goods or they look like holes at night; art on a screen goes in front of its box, never on the same plane.
    Signs are real Japanese in outlines (Dela Gothic One, OFL), so a place needs no font. The country behind the windows of the train is four sheets that slide at four speeds and repeat without a seam. `place` without a name lists them all, and `docs/PLACES.md` shows them.
57. **Shops, news, laboratory, hospital, police** (the second half of the same request). Each trade has its outside and its inside, and the inside is seen from the street: `facade` has real holes. Six lamps are few for a shop full of light, so `with p.awake():` paints a lit room without lamps, and `Place(awake=)` keeps an office or a hospital pale at night instead of violet.
    Found by looking at all five moments: a hospital whose hall was dark at night because the tower behind crossed the room, and a star that went out. Nobody has a face in a photograph of a case, no brand and no emblem of a real body is used.
58. **Twenty-three more places** (asked by the user in one message): the room of a player, a studio, servers, a school with its classroom and corridor, ramen, sushi outside and inside with a belt that turns, clothes, a neighbourhood, a park, firefighters, a factory, four of the woods and two of the sea. Fifty-two in all. Nature needed distance, and that found a silent fault: the 3D painter cut everything beyond 90 m, so mountains, islands and two backdrops that already existed (the hills of the moving train, the city of the news) had never been drawn. Now it sees 4 km.
59. **The weather** (the user: "climatic visual effects for the videos: rain, a stormy day with thunder, a tornado, a hot day, a desert"). `weather.py`, `weather_dry.py`, `weather_sound.py`, two ready places (`desert`, `desert-road`) and the skill `vf-weather`. A weather is first a light: each moment of the day is bent towards a sky, so rain at dawn and rain at night are different, and the place needs no change.
    Rain is two sheets for each depth that repeat at different times; one drop in each cell, not at random, because random rain shows holes. Drops and puddles land where the floor sees the sky (`open_floor`), so nothing is wet under a roof. The bolts look for the column with most open sky. `Place.element` takes `behind=` and `within=((metres, elements), ...)`: the tornado stands between the mesas and the poles, and rain stays outside the windows of a room.
    Lessons: a flash has two blows at most, and strikes nearer than 1 s are refused (photosensitive epilepsy); a room in a storm has to lose its patch of sun (`Light.cover`); rain seen through a window has to be smaller and denser than rain around us, or it is not seen at all.
    `SoundDesign.track` mixes sound that is already made. Rain, wind, roar, cicadas and thunder are shaped noise; thunder is one N-wave for each piece of the bolt and then its echoes. Their loudness and spectrum were measured, nobody has listened to them yet.
60. **Inside the body** (the user: medical shorts as those of two references, "one of our irasutoya characters bitten by a venomous snake, and then a close-up of how the venom acts", perfect loop). `pulse/body.py` (vessel with its net, cells, venom, antibodies, wounds), `irasuto_snake.py`, `dive`, `window` and signs without a card in `pulse/film.py`, the skill `vf-body` and the film `projects/mordedura-serpiente`.
    The references were measured with rea-video: 32.0 s, 120 bpm, 64 beats, the first sentence again on the last beats. What is copied is that order; every drawing and the song are ours.
    Breaking and healing are one number: `healed(17, 48)` is 0, then 1, then 0, so the cure is the harm drawn backwards and nothing can stay half broken. Shapes work only on the part of the canvas they touch, and a frame full of cells takes 0.3 s.
    Found by looking: the outline of `Canvas.shape` came out by the opposite edge of the picture (`np.roll`), in every video that had a body cut by the frame. A clip has to be still, so the hole of `dive` is a fixed circle in a group that grows, and what is inside shrinks by the same amount.
    A lit 3D place that did not move was painted again in each frame, 9 s of a machine every time: the film was going to take an hour. `still(id, element, zoom=1.6)` paints it once per machine and every process of the render reads that picture.
61. **Digital failures** (the user, after the weather: "develop each one, all are good ideas"; this is one group of six). `faults.py`, `faults_power.py`, `faults_pixels.py`, `faults_sound.py` and the skill `vf-faults`: glitch, blue screen, blackout with sparks, world in pixels. A failure is a second copy of the same place, with its sheets, lamps or clock changed, and one copy is painted at a time: `places_gl.js` skips what is at opacity 0. So it needs no new painter and works in every place, under a weather and over flat scenes.
    Lessons: a mosaic hides the character that has to stay, so squares, character and cubes are three layers; a spark has to come from a lamp that is seen, not from the nearest one; a blue screen on a sign in perspective has to know which way the sign is read; a sentence that does not fit in the sky is left out whole, not cut.
    Three frictions were found and removed. **HyperFrames refuses a page of more than 16 MB** and a lit place carries 2 MB, so a video of eight places did not render: heavy scripts are now files next to `index.html`. **When it opened, the page painted every place of the video**, also those that nobody sees yet: 26 s for thirteen places, and HyperFrames gives a page 45 s; now it paints the visible one, and opens in 6 s. **The vector preview of a lit place takes half a minute a frame** and is not the picture of the video: `preview --real` paints with the browser, several frames at once.
    The loudness of the sounds was measured, nobody has listened to them yet.
62. **Destruction** (the user, after the weather: more effects of the world already made). `blasts.py` (explosion, fire, smoke), `rubble.py` (what flies, cracks, words that break), `destruction.py` (`Destruction`, which seats them in a place), `destruction_sound.py`, `place --destruction` and the skill `vf-destruction`. Drawn as outlines that change in each frame, in flat bands, so they belong to the illustration.
    A place learned three things: a lamp whose `level` lives, sheets that are `born` at a second (a crack, a scorch), and `sway`, with which buildings lean while the floor stays. Things of the drawing get in by their depth with `Place.amid`.
    Lessons: an explosion behind a wall or outside the picture was drawn and nobody saw it, so both are refused with floor that is seen; an opacity on a `Blend` undoes the blend; more than three explosions in one second are refused (epilepsy).
    A page over 16 MB is refused by HyperFrames, and baked outlines reach that in half a minute of video: the heavy scripts go beside the page (see 61).
    Each layer that passes in front (`amid`, a figure) painted the whole place again: 6 to 18 s for a frame. Now one picture serves them all, cut by a mask of up to four distances, and a pass of depth goes first so that nothing hidden is lit: 2 to 4 s, and the lights at the foot of a wall are no longer cut. Places with water keep one picture for each layer.
63. **Celebration and money** (the user, about more effects of the world like the weather: "develop each one, they are all good ideas"). `celebration.py`, `money.py`, `fireworks.py`, `celebration_sound.py` and the skill `vf-celebration`. Each piece falls in the metres of the place over a map of its heights (`Ground`), so coins stay on tables and roofs, and it is painted in the slice of depth where it is (`Place.amid`), so it passes behind walls and people. Fireworks are lamps: one for each family of colour, high over the place, with real shadows.
    Lessons: what falls in front of a face is removed, not faded; a lamp behind the towers lights nothing, so it looks for the point from which most of the place is seen; coins that share a heap slide to where it is lower or they grow a needle; sounds of 200 coins are 24 in a second, the nearest ones.
    A word written in the sky was hidden behind a building: `OpenSky` finds the piece of sky that nothing covers, and the word takes the size with which it is read whole. A video of six scenes had 42 MB of movement: what lies still is now written once (`_runs`), and it is 17.
64. **The great events** (the user, after the weather: "develop each one, all of them are good ideas"; this is the group for hooks). `spectacle.py`, `zerogravity.py`, `meteor.py`, `volcano.py`, `tsunami.py`, `spectacle_sound.py` and the skill `vf-spectacle`. What was new under them, and serves for more:
    - **A light that changes inside a scene**: the place is built twice, under two lights, and one dissolves over the other (`relit`, `dissolve`). A picture that is not seen is not painted, so it costs only while both are seen.
    - **Things that come off their place**: everything that `scenery` builds with one call is a piece (`Place.pieces`), and `Place.let` moves and turns it, with its shadow, in both painters. Zero gravity, an earthquake and what a wave takes away are the same tool.
    - **Friction found and mended**: `_noise1` started a random generator for each corner: with memory, and without drawing what is already covered, the wave compiles in 3 s instead of 50.
    - A wave that is only a wall behind the houses is a curtain. It works when it goes through the place: the same wall again at five distances, each one behind what is nearer.
65. **Energy and magic** (the user approved every group of world effects proposed after the weather, each in its thread). `energy.py` (the pieces), `magic.py` (`magic(color)` with the interface of `weather`: `over`, `around`, `sound`), `magic_sound.py`, the skill `vf-magic` and `examples/magic.py`. A portal, an aura and the points of light are vector drawings put `amid` the sheets of a lit place, each with a lamp of its own, so the floor, the walls and the people take their colour.
    Passages are new: a portal that shows the next scene and swallows the picture, a whip and a wave of light. All of them draw the elements of the next scene in a time that reaches its second 0 at the cut. That needed `retimed` to work with a lit place, whose camera went on by itself (`_Layer.clock`), and `Figure.when`, because who comes out of a door has the depth of where it lands.
    Lessons: flames that share one outline look like crystals, so each tongue is a shape; speed lines inside the group that grows become beams, so they stay out of it and go around the door; a blue lamp makes a skin green (`Lamp.dyes`).
    HyperFrames gives a page 45 s to open; a film with many places on a small machine may need more, so the render now allows 10 minutes. The film of 27 s with seven places took 57 minutes on 4 processors without a graphics card, before the single picture for all the layers of a place (62). The sounds were measured, nobody has listened to them yet.

66. **More nature** (the user, about the weather: "extremely good, they are part of the world"; asked for more, each group in its own thread). Eight more kinds for `weather`: snow, blizzard, fog, petals, autumn, aurora, rainbow and flood, in `weather_nature.py` with `seasons.py`, `place_water.py` and four files of pieces. Example: `examples/nature.py`.
    What makes them belong to the place is that they change it: snow lies on what sees the sky and has a thick edge, trees change their leaves by a tag (`Sheet.of`), fog stands between the houses, and water is a mirror of the place, with the figures in it.
    Water is painted from a copy of the depth: foam where something touches it, colour by how deep it is. `flood` and `afloat` belong to every place, so other effects use the same water.
    Lessons: warm lamps turn snow into sand, so its night has fewer; a `Path` that is only a line needs `fill=None` or it is filled black; a word that floats has to be sent away from the face with `x=`.
    Moving water painted the whole place again in each frame; now what is dry is painted once and kept (`dry` in `places_gl.js`), so a frame of still-level water went from 6 s to 1.2 s without a GPU.
    A shadow asks 12 of its 40 samples first, and 8 of the 24 of a lamp; if they agree it stops. Every place is a third faster and no pixel changes by more than one can see (mean difference 0.01 of 255).
67. **The medical short as a recipe** (the user, on the snakebite: "excelente, ¿creaste una skill para que se pueda recrear ese tipo de video?"). There was `vf-body`, with the pieces and the shape, and asking for "un short médico como el de la mordedura" still scaffolded a video with a voice and a look of its own. Now `beats.medical_in` recognises it, `new` puts style, format, `Recipe: vf-medical-short` and a starter: a whole film about a scraped knee (`vectorframes/starters/medical`), which `status` does not let through until its story has been replaced.
    What the first film had written by hand is in the tool: `looped` (one shot that crosses the end), `push`, `jolt` in `pulse/film.py`; `card`, `drip`, `plaster`, `splash` in `irasuto_care.py`. Found by making the second one: a closed wound left a gap in the epidermis, because the cells beside it were always pushed aside.
68. **Names and balloons** (the user, on the knee: "alguien como yo solo ve bolitas interactuando entre sí", with two pictures of what he wanted). `callouts.py` (`callout`, `balloon`, for any scene) and `pulse/names.py`: the pieces of `Body` leave a mark of where they are each time they are drawn, `v.name(a, b, "red")` follows it with a dot, a line and a card that finds its place alone, and `check` refuses a kind of piece that is seen for more than two beats and never named. `v.tag` and `v.say`, which refused videos with scenes, now work in them.
    Lesson: a review by somebody who already knows the subject never misses a name. It has to be measured, or asked as a list of everything that is seen.
69. **Somebody who eats ramen** (the user asked another agent, with little effort, for "un gif de un personaje comiendo ramen": the head was cut, the chopsticks floated and nobody ate). Its report and the GIF were checked against the code. True: (x, y) of a person is the floor and nothing said that the head was out; a person had to be turned into an element by hand; `gif` named the missing packages one by one; `ease_out`, `cx`, `width` were rejected without a hint. False: the primitives were exported already. By design: things are flat beside the chalk of the people.
    Now `.eat(dish)` does the whole action (`irasuto_food.py`: the hand goes in a straight line and the elbow is solved, the noodles are strands between the soup and the mouth, a bite ends where it begins), `.fit` frames, `.anchor` follows a part of the body, `gif` and `draw` say which head is never whole, `gif` writes `_moments.png` and its `--help` holds a complete file that a test runs. Names of CSS and GSAP are understood.
70. **The elbow out of the bowl** (the user, on the ramen: "¿podrías arreglar que el codo no esté dentro del tazón?", and "el codo bajo es solo si se come sin plato o tazón de por medio, por ejemplo, hamburguesa o café"). The solver of the arm only looked at the arm. Now it knows where the dish is: over one, the elbow is lifted and out, and the chopsticks enter as steeply as that needs; with a burger, an onigiri or a cup it hangs beside the body, which it did not do either.

71. **What the apps cover** (the user: "¿podrías investigar sobre límites del formato de video para reels/tiktok y YouTube shorts?"). The styles wrote their captions at y 1590, under the description of the three apps, and the check allowed it (it only complained under y 1613). The official templates were measured (`docs/research/SAFE_AREAS.md`) and their numbers live in one file, `platforms.py`: captions, titles of the storyboard, signs, names and balloons go to what is free, also to the side when the buttons take the right; `check`, `boards` and `critique` name what covers each text; `safe` draws the interfaces over a project, an MP4 or a picture. On the way: `layout` mixed the texts of two scenes that had the same id, so one could hide the problem of the other. The four pulse films that new ones are copied from (disk, chainsaw, snakebite, machines) had labels there too, and were moved.
72. **What a new session sees first.** `status` without a name painted every video again to judge it (over two minutes with seven projects) and called all of them unfinished, delivered ones included, because MP4s are not in git.
    `delivery.py`: `deliver <slug>` writes in production.json which version the user has (a digest of what the video is made from), a final render writes its version too, and the measures of a pulse video are kept in `build/measured.json`
    under the digest of the project and of the engine. The list paints nothing (0.4 s). `pytest` started with the Python of the system showed 26 failures that were not real: `tests/conftest.py` goes on inside .venv, and `test` uses every core.

## User feedback
- The PixelAI spot with sound was "very dopaminergic", mainly thanks to the sound effects.
- Animations should improve with a more polished storyboard system.
- Storytelling must improve.
- Scripts and storyboards were superficial, and the user should not have to direct every video (December 2026).
They are tracked in `docs/ROADMAP.md`.
73. **The short about a repository as a recipe** (the user: "Si, procede con el 1. Y después el de recetas"). Most of the videos that the user asks for are about repositories, and each one began from an empty page and with figures copied from a web page. Now `repo owner/name --project <slug>` asks GitHub without credentials, writes `repo.json` for the film and a dated section of research.md (kept apart from Facts: figures are not research), and leaves a form where the network refuses; `null` is "not known" and is never drawn as "none". Recipes became a table (`recipes.py`: request, skill, starter, styles), so the next one is a folder and a line. The starter is a film about VectorFrames itself, the only repository that this session could open; `status` does not let it through, nor its figures. Pieces: `repo_pieces.py`. Found on the way: `terminal` types what is asked to an assistant ("> ") too.
74. **News and controversies as a recipe** (the second of those that the user approved). The starter tells how The Crew was switched off, what the players did and what the European Commission answered, checked on 2026-12-25 against the Commission, PC Gamer and Video Games Europe. Researching it gave the first rule of the skill, to look for the end before the beginning: the lawsuit that the first articles tell as open had been withdrawn. Stamps say how sure each thing is, the scales end level, and whoever speaks for a company is nobody in particular. `check` now compares the figures of the signs of any video on the beat with research.md, as it already did with the narration. Pieces: `news_pieces.py`.
75. **Nobody shares a head or a body** (the user, on vector-irasutoya: "todos comparten la misma cabeza y el mismo cuerpo", with 14 pictures; he asked for a fat bald bad-tempered boss, muscle, a female body, babies and children, finer heads for girls, bent and wrinkled elders, other eyes). `irasuto_figures.py` holds the shapes as tables: 13 bodies, 10 heads, 12 eyes, 8 brows, 6 noses, 9 marks and 6 ages.
    Nothing was drawn twice: a head and a body are a *bend* of the classic ones, so every hair, beard, lapel and pocket follows (`head_bend`, `body_bend`). An arm in the air keeps its angles; a hand that touches something is solved again for where that is now (`_suited`), which is what made wide bodies fail before. The classic adults are the same path by path, checked on some 80 drawings.
    `ROLES` in `irasuto_cast.py` is a cast by role in Spanish and English (`cast("jefe")`), `vary=True` (the default of `person()` in look.py) chooses what is not said from the id, and the skill `vf-characters` leads there. `cane`, `bottle` and `swaddle` are for families.
    Lessons: a flat skull opened the hair like a pot, so hair does not follow the skull all the way; thick thighs hide the gap of shorts and make a skirt of them; a lash on top of a large eye frowns, two short ones at the side do not; a minor never takes the body of an adult (the code refuses it).
