# Review: pulse, round 2
<!-- review round=2 inputs=b183240066499f4b locks=b183240066499f4b started=2026-12-23T01:25:17 questions=cover,answer,silent,same,small,cause,rest,reading,true,drawing,loop -->

Reviewed: beats.md, video.py, look.py and the images in projects/motosierra/review (open them)

<!-- Evidence, and the weakest part: name the image file and say in several words what is seen in it, or copy a literal phrase from the files, between quotes. -->
- Reviewer: same agent, no independent reader available; from the sheets, 72 consecutive frames of a test render, the events and the spectrogram
- Weakest part: beats_2.png, first row, beats 28 to 31: the tooth hangs still over the wood while its two parts are named; it is the slowest stretch

## Measured by the tool

- 37.80 s, 16 bars at 101.587 bpm, 1134 frames; 214 sounds in the picture (5.7 per second), 30 signs; music: custom
- nobody has listened to this mix: timing and level are measured, taste is not

## Questions

### [cover] What does the first frame say to someone who does not know the topic, and what would make them stay one second more?
- Answer: A chainsaw already sunk in a log, throwing sawdust, with the question over it and a slice lying on the grass; the bar going down one bite per beat is what holds the eye
- Evidence: beats_1.png, first frame: the orange saw behind the log, the cut slice in front and the plate already open

### [answer] Which beat answers the question of the start, and is the answer seen happening or only written?
- Answer: Beats 28 to 40: the stop, the edge 0.6 mm higher, the dive and the chip are seen happening on one enormous tooth
- Evidence: "each tooth has a stop that lets it bite 0.6 mm, and it dives into the wood and out like a dolphin"

### [silent] Cover the texts: what does someone still learn from the picture alone?
- Answer: An explosion pushes a piston, weights open and grab a drum, a tooth dives and takes out a shaving, teeth of two colours clean the two halves of the groove. That the chain reaches 100 km/h would be lost
- Evidence: beats_2.png, last row: the teal tooth and the orange tooth, and the floor of the groove with its step

### [same] Which two parts look most alike in framing, action and sound, and what makes them worth having both?
- Answer: The start and the end are the same picture on purpose, one single cut that crosses the loop; the climb of beat 48 uses that framing too, but with the body clear and the engine inside
- Evidence: beats_3.png, first row: the clear body with the small engine of part 1 beside the log

### [small] Which small action satisfies most, and where does a stretch pass with nothing small to follow?
- Answer: The shaving that curls in front of the edge and lets go at the half of each beat, eight times. The quietest stretch is 28 to 32, where the tooth only waits and is measured
- Evidence: "From 32 it dives and comes out, a chip per beat"

### [cause] For each kind of sound, what exactly is seen in that frame? Which sound has the weakest cause?
- Answer: Bang is the flash in the cylinder, clank the weights against the drum, chop the edge that enters the wood, pop the chip that lets go, splash the dolphin; the weakest is the tick that accompanies the camera at beats 28 to 31
- Evidence: "soft ticks, rising blips, a big clack; then the chain clanks on"

### [rest] Where does it thin out without going silent, and what does the next hit gain? (build/music.png has no black column)
- Answer: There is no silence, because the user asked for none: at 8 to 12 and 28 to 32 the drums leave and pad and bass stay, so the first bite at 32 lands on an emptier floor
- Evidence: "the drums thin out, bass and pad stay: never silence"

### [reading] Which sign or tag asks to be read while something more interesting moves?
- Answer: The note about the clutch, open from beat 24 while the weights open; it stays four beats, two of them before the big hit of 26
- Evidence: beats_2.png, first row: the note under the plate over the orange weights

### [true] Which figure or movement is not as in reality, and does the viewer have a way to know?
- Answer: The dive of the tooth is drawn deeper than the 0.6 mm that were measured before it, and 13,000 rpm is the speed without load; the first is not said in the picture, the second is covered by the word HASTA. research.md says both
- Evidence: beats_2.png, second row: the tooth sunk in the wood deeper than the two dashed lines measured in the first row

### [drawing] Which piece would be hardest to name without its tag, and what would make it clear?
- Answer: The end view of the groove: links and bar seen from the front are not a familiar picture. The colours of the two teeth and their tags with the same colours carry it
- Evidence: beats_2.png, last row: the tags IZQUIERDO and DERECHO at the two halves of the floor of the groove

### [loop] What is different between the last frame and the first?
- Answer: Nothing jumps: the cut begins at 60 and crosses the end, the slice lies on the grass in both, and the question opens at 63 and stays
- Evidence: beats_3.png, last frame, beside beats_1.png, first frame: same saw, same log, same plate

## Defects

<!-- One block per defect. A quote or image as evidence; the stage where it was born; what the viewer loses; the concrete change.
### What is wrong, in one line
- Where:
- Origin: research | story | script | look | storyboard | motion | build | sound
- Impact:
- Fix:
- Status: open     (later: fixed | rejected: why it was not a defect | unresolved, ships: why | unresolved, blocks: why)
-->

### The figure of the doubled speed falls on the name of the piston
- Where: beats_1.png, third row, first frame: the ×2 is over the brass box and its tag
- Origin: build
- Impact: neither the figure nor the tag is read at the moment when the engine doubles
- Fix: take it to the empty lower right corner
- Status: fixed

### The dolphin touches the frame of its window at the top of the jump
- Where: build/video.mp4 at 21.6 s: the tail is cut by the golden frame
- Origin: build
- Impact: the surprise of the video looks badly fitted
- Fix: a lower jump
- Status: fixed
