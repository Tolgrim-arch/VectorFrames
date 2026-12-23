# Review: pulse, round 2
<!-- review round=2 inputs=c5fa813ae752bcb5 locks=c5fa813ae752bcb5 started=2026-12-23T02:17:30 questions=cover,answer,silent,same,small,cause,rest,reading,true,drawing,loop -->

Reviewed: beats.md, video.py, look.py and the images in projects/siete-estilos/review (open them)

<!-- Evidence, and the weakest part: name the image file and say in several words what is seen in it, or copy a literal phrase from the files, between quotes. -->
- Reviewer: same agent, no independent reader available
- Weakest part: beats_2.png, first row: calm and fear look the same in a still sheet, and only the movement (a slow breath against a tremble) tells them apart; it is what the part is about, but it asks for attention

## Measured by the tool

- 38.00 s, 19 bars at 120 bpm, 1140 frames; 245 sounds in the picture (6.4 per second), 9 signs; music: custom
- nobody has listened to this mix: timing and level are measured, taste is not

## Questions

### [cover] What does the first frame say to someone who does not know the topic, and what would make them stay one second more?
- Answer: A giant hand holds a paper dog by the ear under the question "¿Cómo cobra vida un dibujo?"; at beat 1 it shakes the dog and the dog does not react, and that failed attempt is what one stays to see solved
- Evidence: beats_1.png, first row: the cut-out dog with its white border, tilted by the hand at 1.60 and 2.35 with the same face

### [answer] Which beat answers the question of the start, and is the answer seen happening or only written?
- Answer: Beats 10 to 24 give the main answer: the same fifteen drawings pass at 4, 8, 16 and 30 per second and the picture becomes a run. The other four parts add one thing each, and 56 to 64 joins them. It is seen happening; the figure is only a label
- Evidence: beats_1.png, second and third rows: the window with the drawing in front, and the number that grows from 4 to 30 above the drum

### [silent] Cover the texts: what does someone still learn from the picture alone?
- Answer: That a stack of still drawings runs when the drum turns fast, that one face has four moods by its movement, that a thing pressed gets wide, that the same dog can be paint, paper, chalk or a neon tube, and that the hand is lines too. The words of the moods would be lost, not the difference between them
- Evidence: beats_2.png, first row: four squares with the same dog, one squashed, one tilted, one still

### [same] Which two parts look most alike in framing, action and sound, and what makes them worth having both?
- Answer: The walk through the paper country and the run through the worlds share size and profile of the dog. They are worth having both: in the first each material lasts two beats and is named, in the second nothing is read and the cuts reach half a beat
- Evidence: beats_2.png, third row, labels PINTADO, RECORTADO, CON TIZA, TEMBLANDO; beats_3.png, second row, the same pose in four worlds

### [small] Which small action satisfies most, and where does a stretch pass with nothing small to follow?
- Answer: The fist that flattens the dog at 33 and 34 with its dust. The quietest stretch is the page of code from 68 to 73, where one line after another lights up with each blip
- Evidence: beats_2.png, second row: dust at both sides of the paws; beats_3.png, third row: the yellow line that goes down through the code

### [cause] For each kind of sound, what exactly is seen in that frame? Which sound has the weakest cause?
- Answer: Each tick is a drawing that arrives in the window, each thump a fist or a landing, zaps are the tube that fails, clacks are cuts of world, blips are lines of code that light up. The weakest is the bell on the waves of colour from 52 to 55, a ring for a flash
- Evidence: "v.on("draw", STEPS[52:], "tick", gain=0.4)"

### [rest] Where does it thin out without going silent, and what does the next hit gain? (build/music.png has no black column)
- Answer: At 48 only the pad stays while the tube is off and the finger comes; the switch at 49, the light at 50 and the boom at 52 gain from it
- Evidence: "Dark. Only pad for a beat"

### [reading] Which sign or tag asks to be read while something more interesting moves?
- Answer: The note "PIERDE ALTO, GANA ANCHO" opens on the second blow, at 34, while the dog is flat; it stays until 39.75 and the bounces repeat what it says, so it can be read late
- Evidence: beats_2.png, second row: the dark note under the sign from 34.35 to 38.35

### [true] Which figure or movement is not as in reality, and does the viewer have a way to know?
- Answer: 16 per second falls between the 15 that would divide 30 evenly, so some drawings last two frames and some one; the average is exact. A real zoetrope is seen through the slits and here the drawing in front is shown large in a window; the video does not say how the eye does it, because that is disputed
- Evidence: beats_1.png, third row: the counter with 16 POR SEGUNDO and then 30 POR SEGUNDO under the window

### [drawing] Which piece would be hardest to name without its tag, and what would make it clear?
- Answer: The drum: someone who never saw a zoetrope sees a red ring with slits and a strip of dogs inside, on gears. The window above, which shows the drawing in front, makes its use clear without the name
- Evidence: beats_1.png, second row: red drum with golden rim, dogs on the inner wall and the window above it

### [loop] What is different between the last frame and the first?
- Answer: Nothing jumps: the fingers hold the ear in the same point, the dog is paper again since 75 and the question opens at 75.75 and stays until 7.5 of the next turn
- Evidence: beats_4.png, last frame, beside beats_1.png, first frame: same hand, same card, same question

## Defects

<!-- One block per defect. A quote or image as evidence; the stage where it was born; what the viewer loses; the concrete change.
### What is wrong, in one line
- Where:
- Origin: research | story | script | look | storyboard | motion | build | sound
- Impact:
- Fix:
- Status: open     (later: fixed | rejected: why it was not a defect | unresolved, ships: why | unresolved, blocks: why)
-->

### The part of the moods begins with an empty page
- Where: beat 24.00, first drawing of the scene: a small sign and no square
- Origin: build
- Impact: on the cut with the strongest hit so far there is nothing to see for one drawing, as a blink
- Fix: the first square was already arriving when the scene begins, so it lands on the beat
- Status: fixed

### Fear hardly trembles
- Where: beats 26 to 32, violet square, eight consecutive drawings from 14.5 to 14.75 s
- Origin: motion
- Impact: beside calm it looks like the same square, and the part loses one of its four voices
- Fix: a tremble 2.4 times wider; and the square of anger shakes more with each blow
- Status: fixed

### Blips without a picture on the page of code
- Where: beats 67.5 to 71
- Origin: motion
- Impact: something sounds every half beat and nothing changes: the ear stops believing the hits
- Fix: with each blip one line of the program lights up, going down from the function of the hand
- Status: fixed
