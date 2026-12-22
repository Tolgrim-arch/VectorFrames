# Review: pulse, round 4
<!-- review round=4 inputs=c7e892068bdaa745 locks=c7e892068bdaa745 started=2026-12-22T22:51:32 questions=cover,answer,silent,same,small,cause,rest,reading,true,drawing,loop -->

Reviewed: beats.md, video.py, look.py and the images in projects/disco-duro/review (open them)

<!-- Evidence, and the weakest part: name the image file and say in several words what is seen in it, or copy a literal phrase from the files, between quotes. -->
- Reviewer: same agent, from the frames, the events and the meter over the rendered video
- Weakest part: beats_2.png at beats 28 to 35: the head is a dark slab with a golden strip, and without its tag nobody would call it a head

## Measured by the tool

- 34.13 s, 16 bars at 112.5 bpm, 1024 frames; 193 sounds in the picture (5.7 per second), 28 signs; music: engine
- nobody has listened to this mix: timing and level are measured, taste is not

## Questions

### [cover] What does the first frame say to someone who does not know the topic, and what would make them stay one second more?
- Answer: An open drive with its disc turning and the question written over it; the arm jumping twice a second is what holds the eye
- Evidence: beats_1.png, first frame: the plate with the question is already open over the whole drive

### [answer] Which beat answers the question of the start, and is the answer seen happening or only written?
- Answer: Beat 46: the fourth letter falls and the row of changes has written HOLA, so it is seen happening and not told
- Evidence: "each change of direction is a 1. Eight sixteenths are a letter: H, O, L, A"

### [silent] Cover the texts: what does someone still learn from the picture alone?
- Answer: A disc turns, an arm with a coil jumps over it, and coloured cells that change side become letters; that it flies would be lost
- Evidence: beats_2.png at beats 40 to 47 shows the arrows, the figures and the letters without needing the plate

### [same] Which two parts look most alike in framing, action and sound, and what makes them worth having both?
- Answer: The start and the end are the same picture on purpose, so that it loops; the first and second numbered parts show the same drive, one follows the disc and the other the arm
- Evidence: "The question opens again at beat 63 and stays"

### [small] Which small action satisfies most, and where does a stretch pass with nothing small to follow?
- Answer: The bits, sixteen every four beats, satisfy most. The part of the disc now counts its turns from beat 16 with a figure and a rising note
- Evidence: beats_1.png, second and third rows: the large figures 1, 2, 3 and 4 beside the red mark

### [cause] For each kind of sound, what exactly is seen in that frame? Which sound has the weakest cause?
- Answer: Clack is the arm that stops, zap the flash of the coil, thump the mark at the right edge, coin a letter; the weakest is the pluck of the flight, which only follows a small bounce of the head
- Evidence: "plucks per beat, ticks of the air, a boom for the hair"

### [rest] Where does everything stop, and what does the next hit gain from it?
- Answer: Half a beat at 47.5 with music and cells stopped and HOLA complete; then the drive returns with a boom and the climb
- Evidence: "At 47.5 everything stops"

### [reading] Which sign or tag asks to be read while something more interesting moves?
- Answer: The line about the hair, at beat 32, arrives with the hair itself; it stays three beats and a half and the hair waits still while it is read
- Evidence: beats_2.png, second row: the tag over the brown cylinder of the hair

### [true] Which figure or movement is not as in reality, and does the viewer have a way to know?
- Answer: The bits are written without the encoding of real drives and the cells are enormous; the viewer is not told in the picture, research.md says it
- Evidence: beats_2.png, last row: a row of large blue and red cells under the reader, one for each bit

### [drawing] Which piece would be hardest to name without its tag, and what would make it clear?
- Answer: The head seen from the side is the hardest: a dark block; its tag and the golden strip that continues in the arm are what explain it
- Evidence: beats_2.png, first row: the dark block with the golden strip and its tag

### [loop] What is different between the last frame and the first?
- Answer: Only the glow of the first jump of the arm. The question opens again one beat before the end and stays, so plate, camera and drive are the same
- Evidence: beats_3.png, last frame at beat 63.35: the plate of the question is already over the drive, as in the first frame of beats_1.png

## Defects

<!-- One block per defect. A quote or image as evidence; the stage where it was born; what the viewer loses; the concrete change.
### What is wrong, in one line
- Where:
- Origin: research | story | script | look | storyboard | motion | build | sound
- Impact:
- Fix:
- Status: open     (later: fixed | rejected: why it was not a defect | unresolved, ships: why | unresolved, blocks: why)
-->

### The loop jumped although the check had said that it did not
- Where: beats_3.png, last frame: it had no plate, and beats_1.png begins with one and with a push of the camera
- Origin: build
- Impact: whoever sees it twice notices the cut, and the references have none
- Fix: the question opens at beat 63 and crosses the loop; the camera does not push on beat 0. The check now compares the whole picture, signs included
- Status: fixed
