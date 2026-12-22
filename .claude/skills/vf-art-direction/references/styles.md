# Style recipes

Starting points that this engine draws well. A recipe is a dialect, not a costume: take the one whose *world* touches your topic, change at least two of its decisions because of the topic, and write them in art.md. `visual-languages.md` says what each tradition means; this
says how to build it. Names in `code` are functions: `vf-video-build/references/kit.md`.

**Choose** by what has to be told: how something *is built* → A. *Evidence* → B. *Someone acts* → C. *Games and memory* → D. *An idea with no body* → E. Propose three from different groups, one of them uncomfortable, and compare them on your hardest scene, not on the opening.

## A. How it is built
- **Exploded machine**. The concept is a machine: queue = conveyor, cache = shelf at hand, permission = turnstile. `Iso` solids in four tones of three colours on plain paper; parts lift with `iso.lift`, guides with `iso.wire`, names with `leader`. Rigid movement, no bounce. Signature: it opens, one part changes, it closes.
- **Dimension sheet**. Ink on cream or white on deep blue, one accent. `dimension`, `leader`, hatching on cut faces with `hatch`. Close-up → pull back → layers lift → the whole sheet. Lines first, fills after, measures at the end. Only real measures.
- **Instruction manual**. Black line of one weight, a single flat colour for "the part that matters", big arrows, a character without a face. No words. Humour: treats something absurd with total seriousness. Good for repositories.
- **Transit map**. Lines at 0/45/90°, thick, with stops; the process is a journey and the failure a closed station. `Path(draw=)` with `along` for the train. Good for history, protocols, data travelling.
- **Circuit / plumbing**. Things flow through pipes; a valve is a decision. Constant speed, change by opening or closing. Good for permissions, streaming, money.
- **X-ray**. Dark ground, objects in translucent layers of one hue, the hidden thing in warm colour. A band crosses and reveals (`Group(clip=)` with content moving inside). Good for privacy and what an app carries.

## B. Evidence
- **Case file**. Document on a table, side light, one line lit, the rest in shadow. Paper `grain`, typewriter face, one red. Movement: hands' speed, stops dead. Good for clauses, leaks, lawsuits.
- **Swiss poster in motion**. White or one flat colour, a grid, one family, huge jumps of size, type as an object. `SplitText` with masks and `rise`, hard cuts. Good for figures and news. Fails when timid: words must touch the edges.
- **Kinetic headline**. The sentence is the scene: words push, crush and replace each other. At most 6 words per beat. Only for the lines worth reading; two in a video, not twenty.
- **Receipt / form**. Mono, dotted lines, a paper that keeps getting longer. `typed`, `counter`, a stamp with "hold". Good for prices and subscriptions.
- **Data in one shape**. A single quantity with a body: a bar that leaves the frame, a stack that does not fit. Same scale throughout. Good for before / after.
- **Archive table**. Things laid out from above with labels, like a museum drawer. Slow camera, exact shadows. Good for collections and history.
- **Interface as a stage**. `phone`, `window` or `terminal` so large that a button is a landscape. Real words and output. Good for demos and dark patterns.

## C. Someone acts
- **Paper theatre**. Cut layers, short hard shadows, visible hinges; scenery slides in on rails. Movement on twos (`on_twos`). Good for disputes: representation, not reality.
- **Red and black papercut**. Two inks and the paper, silhouettes with holes for light. Good for legends, warnings, power.
- **Mid-century cartoon**. Loose shapes, colour that does not match the line (`misprint`), textures, big attitudes, few details. Good for everyday technology and humour.
- **Silhouette theatre**. Black figures against one graded light. Haze between planes. Good for solitude, scale, endings.
- **Comic page**. Panels as time; gutters as cuts; the camera travels through the page. `halftone` in shadows, ink of variable weight as filled shapes. Good for conflicts with sides.
- **One-line drawing**. A single stroke that never lifts and becomes each thing (`draw`, then `Path(to=, morph=)`). Few colours, much air. Good for ideas and biographies.

## D. Games and memory
- **Pixel world**. `pixelscape` (city, forest, mountains, sea, cave, space) with sprites from `pixel_art` at the same `px`. Whole-pixel movement (`snapped`), held poses, 70 % calm surface, lights as the only saturated colour. Good for games, nostalgia.
- **Level select**. The story as a map with zones that unlock; the obstacle is a boss with a bar. Good for lists and progress. Fails when all is decorated and nothing is played.
- **One-bit**. Two colours and dithering, large pixels, dry cuts. Austere and distinctive: good for old software and mysteries.
- **Cartridge and box**. The object as a product: spine, sticker, worn edges, back cover text. Good for ownership and preservation.
- **Terminal at night**. A single window, one phosphor hue, real commands. Nothing else on screen. Not "hacker" rain: patience and precision.

## E. Ideas without a body
- **Engraving**. Shade made only of parallel lines (`hatch`, with `wobble`), one ink, old plate composition with an absurd modern object. Good for science, law, history.
- **Risograph**. Two or three inks that overlap at 80 % and do not register (`misprint`), `halftone`, paper `grain`. Good for culture, music, independent projects.
- **Bauhaus shapes**. Each character is a shape with a behaviour: circle, square, triangle and flat primaries. Their relations tell the story. Good for abstract conflicts; no faces needed.
- **Thermal / scientific imaging**. A scale of 5 to 6 tones where hot = what matters. The scale is explained once. Good for the invisible: heat, attention, traffic.
- **Chart as landscape**. The curve is terrain, someone walks it, the fall is a cliff. Good for prices, players, growth. Real data, same axes.
- **Assembly line**. A repeated process seen from the side, one item marked. The interest is in the item that goes wrong. Good for algorithms, moderation, factories.
- **Countdown object**. One thing that is running out in the whole video: candle, battery, sand, bar. Everything happens in its light.

## Bend it
Change one of these and the recipe becomes yours: the *ink* (from the topic, not from the style), the *scale* (a whole city on a coin), the *time* (it ages during the video), the *rule* (nothing leaves the frame; only the red moves), the *point of view* (from inside the machine).

## Signature shot
Each video needs one image that only it could have, at the emotional peak, made with the native move of its medium: the sheet unfolds, the engraving is redrawn, the map is torn along a line, the pixels rearrange. Plan it first, give it the best 3 seconds, and do not repeat it.

## Leaving a scene in the medium
Transitions made of the same material: a page turns, a layer lifts, the train enters the tunnel, the ink floods, the panel is crossed. One family of transitions per video, and plain cuts for the rest.

*Several recipes were prompted by the collection of [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) (style names only; descriptions are our own), [dimensional-drawing](https://github.com/enesozturk/dimensional-drawing),
[anatomy](https://github.com/wheresryan22/anatomy) and [pixelcore](https://github.com/xikhar/pixelcore).*
