# Review: pulse, round 4
<!-- review round=4 inputs=dfa679b794016100 locks=dfa679b794016100 started=2026-12-25T08:24:19 questions=cover,answer,silent,same,small,cause,rest,reading,true,names,drawing,loop -->

Reviewed: beats.md, video.py, look.py and the images in projects/mordedura-serpiente/review (open them)

<!-- Evidence, and the weakest part: name the image file and say in several words what is seen in it, or copy a literal phrase from the files, between quotes. -->
- Reviewer: the same agent that drew it, on the sheets of every beat and on frames at full size; the sound was measured, not heard
- Weakest part: beats 60 to 62, 'el sendero' again, where the hiker only comes in and nothing is discovered (beats_3.png)

## Measured by the tool

- 32.00 s, 16 bars at 120 bpm, 960 frames; 146 sounds in the picture (4.6 per second), 27 signs; music: custom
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
- Answer: From 9.5 to 10.75 four short names are open at once (fang, skin, venom, fat) over the venom that falls; three are one or two words and the film loses nothing if one is missed on the first turn of the loop. The names stand away from the sign and the line leads the eye to the thing.
- Evidence: beats_1.png, second row, cells of beats 9.6 and 10.35

### [true] Which figure or movement is not as in reality, and does the viewer have a way to know?
- Answer: Sizes and times: an antibody is far smaller than a red cell and the repair takes weeks, not four seconds. The video says 'y eso lleva tiempo'; the faces already say that it is a cartoon. Enzymes that cut the wall and those that use up the fibrinogen are different proteins with one drawing: written in research.md.
- Evidence: beats_3.png, first row: 'y eso lleva tiempo'; research.md, 'They share one drawing'

### [names] List every kind of thing that is seen. Which one would somebody who knows nothing of the subject call "a little ball" or "a box", and where does the picture tell them its name and what it does?
- Answer: Fang, skin, venom, fat, capillary, red cell, collagen, toxin, fibrin, the blood in the tube, antibody, platelet and white cell: each has a dot, a line, its name and what it does on the beat when it appears. The violet nuclei of the wall and the word FIBRINÓGENO over the bar are not explained apart; its sign says what it is for.
- Evidence: beats_1.png: 'GLÓBULO ROJO / lleva el oxígeno' and 'TOXINA / corta como tijera'; beats_2.png: 'ANTICUERPO / atrapa la toxina'

### [drawing] Which piece would be hardest to name without its tag, and what would make it clear?
- Answer: The threads of collagen, which look like a fence, and the green toxin, which looks like a virus. Now both carry their name while the blades close: 'red que sujeta' and 'corta como tijera'.
- Evidence: beats_1.png, third row, cells of beats 17.6 and 18.35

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

### Nothing said what the little balls were
- Where: beats 8 to 54, the version of round 3
- Origin: look
- Impact: somebody who knows no biology saw things that touch each other, without a story: the user said so about the film that followed this one
- Fix: thirteen names with a dot, a line and what each thing does, and three balloons
- Status: fixed

### The tail of the cry pointed at the chest
- Where: beats 3 to 4.75, first version with balloons
- Origin: build
- Impact: it was not clear who spoke
- Fix: it opens at 3.5, with the hiker in the air, and its tail ends beside the mouth
- Status: fixed
