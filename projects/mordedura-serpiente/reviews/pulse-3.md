# Review: pulse, round 3
<!-- review round=3 inputs=0653db44702272b3 locks=0653db44702272b3 started=2026-12-25T04:03:14 questions=cover,answer,silent,same,small,cause,rest,reading,true,drawing,loop -->

Reviewed: beats.md, video.py, look.py and the images in projects/mordedura-serpiente/review (open them)

<!-- Evidence, and the weakest part: name the image file and say in several words what is seen in it, or copy a literal phrase from the files, between quotes. -->
- Reviewer: the same agent that drew it, on the sheets of every beat and on frames at full size; the sound was measured, not heard
- Weakest part: beats 60 to 62, 'el sendero' again, where the hiker only comes in and nothing is discovered (beats_3.png)

## Measured by the tool

- 32.00 s, 16 bars at 120 bpm, 960 frames; 130 sounds in the picture (4.1 per second), 11 signs; music: custom
- nobody has listened to this mix: timing and level are measured, taste is not

## Questions

### [cover] What does the first frame say to someone who does not know the topic, and what would make them stay one second more?
- Answer: A hiker walks smiling towards a coiled snake that they have not seen, and three big lines ask what this venom does. The danger is visible before a word is read: one stays to see the bite, which comes one second later.
- Evidence: beats_1.png, first cell: the foot in the air, the snake with its head up in the path, 'ESTE VENENO' in yellow

### [answer] Which beat answers the question of the start, and is the answer seen happening or only written?
- Answer: Beats 16 to 26 answer it, and it is seen: six threads are cut one by one, the wall opens on 20 and the cells leave through the hole. The words only name it.
- Evidence: beats_1.png, third row: cut threads that hang, then the opening with a red cell inside it

### [silent] Cover the texts: what does someone still learn from the picture alone?
- Answer: Without texts: a snake bites, green balls with scissors cut a golden net, red cells escape, a drip brings blue pieces that put the green ones to sleep, and a white cell cleans. That is the whole mechanism. What is lost is the fibrinogen and the advice of not moving.
- Evidence: beats_2.png and beats_3.png, rows 2 and 1

### [same] Which two parts look most alike in framing, action and sound, and what makes them worth having both?
- Answer: 20..26 and 38..46 have the same wide vessel. In the first the cells go out and the tissue bruises; in the second nothing leaves and the enemies go grey one by one, with a counter. The likeness is wanted: it is the same place before and after the medicine.
- Evidence: beats_2.png: 'HEMORRAGIA' in the first cells and 'ANTICUERPOS QUE' in the third row

### [small] Which small action satisfies most, and where does a stretch pass with nothing small to follow?
- Answer: The catch: the antibody closes, the enzyme shuts its eyes and the bell climbs a step. The thinnest stretch is 60 to 62, where the hiker only enters the path; the steps and the tongue of the snake fill it.
- Evidence: beats_2.png, third row, circles on each catch; beats_3.png, cells of beat 60 and 61

### [cause] For each kind of sound, what exactly is seen in that frame? Which sound has the weakest cause?
- Answer: Snips are blades that close, bubbles are cells that pass through the hole, bells are drops of the drip and catches, clacks are the red circles on the cards. The weakest cause is the scratch on beat 1, when the snake only draws back.
- Evidence: video.py: v.on("warn", 1, "scratch"), and beats_1.png, cell of beat 1.6

### [rest] Where does it thin out without going silent, and what does the next hit gain? (build/music.png has no black column)
- Answer: At 30 and 31 the band stops and only the pad and two heartbeats stay, over the wound without a plug. The hospital enters after it, and the filter does not open whole until the antibodies on 40.
- Evidence: build/music.png: the high part empties in the middle and returns; there is no black column

### [reading] Which sign or tag asks to be read while something more interesting moves?
- Answer: 'UNA RED SUJETA TUS CAPILARES' is read while the first enzymes land on 13 and 14. They land under the net, far from the words, and the sign is on screen from 12 to 15.9. The bar of the fibrinogen is right under its sign, so the eye does not travel.
- Evidence: beats_1.png, second row, cells of beats 13.6 and 14.35

### [true] Which figure or movement is not as in reality, and does the viewer have a way to know?
- Answer: Sizes and times: an antibody is far smaller than a red cell and the repair takes weeks, not four seconds. The video says 'y eso lleva tiempo'; the faces already say that it is a cartoon. Enzymes that cut the wall and those that use up the fibrinogen are different proteins with one drawing: written in research.md.
- Evidence: beats_3.png, first row: 'y eso lleva tiempo'; research.md, 'They share one drawing'

### [drawing] Which piece would be hardest to name without its tag, and what would make it clear?
- Answer: The threads of the clot on beat 26: few and pale. They are over the hole, the enzymes cut them and the bar falls with each cut, which explains them. The green enzyme could be taken for a virus, but its blades cut on every hit.
- Evidence: beats_2.png, first row, beats 26 to 28: pale threads across the opening

### [loop] What is different between the last frame and the first?
- Answer: Nothing jumps: both belong to one shot of twelve beats that starts at 60. Measured, the last frame differs from the first as much as the first from the second (3.87 against 3.87 levels of 255). The hiker is in the middle of the same step.
- Evidence: beats_3.png, last cell, against beats_1.png, first cell: the same step and the same three lines

## Defects

<!-- One block per defect. A quote or image as evidence; the stage where it was born; what the viewer loses; the concrete change.
### What is wrong, in one line
- Where:
- Origin: research | story | script | look | storyboard | motion | build | sound
- Impact:
- Fix:
- Status: open     (later: fixed | rejected: why it was not a defect | unresolved, ships: why | unresolved, blocks: why)
-->

### The words were over the net of the upper wall and could not be read
- Where: beats 12 to 30, first version of the sheets
- Origin: look
- Impact: gold letters over a gold net: the sign and the picture spoiled each other
- Fix: the camera of the vessel was written again (KEYS): from far the vessel is under the sign, from near the sign is over the blood
- Status: fixed

### The white cell jumped between the spilt cells
- Where: beats 50.75 to 52.6
- Origin: motion
- Impact: a jerk eight times a second where a sweep was expected
- Fix: it goes along each row and comes back by the next, and what it touches is what disappears
- Status: fixed

### The crosses hid the three things that must not be done
- Where: beats 56 to 59
- Origin: look
- Impact: the viewer saw red and not what is forbidden
- Fix: a ring with one bar, a name under each, and the card is seen before it is crossed out
- Status: fixed

### The path was empty for a second and a half
- Where: beats 60 to 61.5
- Origin: storyboard
- Impact: nobody to follow just before the loop
- Fix: the hiker is in the picture from beat 60
- Status: fixed

### The lens opened beside the bite and not in it
- Where: beats 7 to 8
- Origin: motion
- Impact: the camera entered by the calf, so the inside did not look like the inside of the wound
- Fix: the lens grows from the skin between the two holes; seen at 6.8, 7.2 and 7.6 at full size
- Status: fixed
