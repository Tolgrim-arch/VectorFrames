# Review: storyboard, round 2
<!-- review round=2 inputs=2888068f6392c268 locks=8bd225a5adbd0347 started=2026-12-22T19:53:17 questions=true,silent,adds,happens,match,eye,skeleton,carry,rhythm,noticed,opening,ending,readable -->

Reviewed: storyboard.md, video.py, look.py and the images in projects/pixelrestore/review (open them)

<!-- Evidence, and the weakest part: name the image file and say in several words what is seen in it, or copy a literal phrase from the files, between quotes. -->
- Reviewer: same agent, no independent reader available
- Weakest part: boards_1.png, scene 1: for the first two seconds only a number and a breathing slime; the jump to 12.218 has to come with force.

## Measured by the tool

- layout: text is inside the safe area, readable in size and contrast, and does not collide

## Questions

### [true] Which figure, date, name or quotation drawn on screen is not in research.md, or could be taken for a fact when it is only an illustration?
- Answer: All the numbers are in the research. The clinic is a metaphor. The label of the licence is the summary of its terms.
- Evidence: "Uso comercial: pide permiso"

### [silent] What does a viewer understand without sound, and at which scene do they get lost?
- Answer: The disease, the test with red, the grid, the cure and the next patient are followed. The portrait is the one that needs the voice.
- Evidence: boards_2.png, scene 5 shows the frame turned into a thin line and Leo surprised

### [adds] Which scene only shows what the voice says, and what could it tell instead?
- Answer: The fan could only repeat the voice, but the different codes on equal colours are what makes it believable.
- Evidence: boards_1.png, scene 3 shows eleven strips with different hexadecimal codes

### [happens] In which scene are all the moments almost the same image, although `Happens` says otherwise?
- Answer: None now: in scene 6 a yellow column goes across the body while the voice says that the rhythm is measured.
- Evidence: boards_2.png, scene 6; "un cuadro de luz recorre el cuerpo columna a columna"

### [match] Which description does not correspond to what is drawn?
- Answer: None after the corrections of the plan: sheet above Leo, cursor on the label, doctor at the right behind the bed.
- Evidence: "el cursor pulsa la etiqueta"

### [eye] At each cut, where was the eye and where does the new subject appear? Which cut confuses?
- Answer: From the rash at the right to the fan at the left is the widest jump, softened because the colour is the same.
- Evidence: boards_1.png, last frame of scene 2 and first of scene 3

### [skeleton] Which scenes share the same composition and size, and is the repetition deliberate?
- Answer: Scenes 6 and 7 share it so that the cure is seen as a change; 1 and 9 so that the end answers the beginning.
- Evidence: "La consulta del primer plano, con otro paciente"

### [carry] What element travels through the video, and what does its change tell?
- Answer: The number of the wall: ten imagined, 12.218 real, ten recovered, then 29.546 for the next one.
- Evidence: boards_3.png, scene 9 shows 29.546 on the wall screen

### [rhythm] Where does the video accelerate and where does it rest? Take the longest scene: what new thing is seen every three seconds, and what would be lost by halving it?
- Answer: It runs in 2 to 5 and slows in the X-ray, the longest: line, marker, grid and number, one new thing every two seconds.
- Evidence: boards_2.png, scene 6 lasts from 23.2 to 32.0 s

### [noticed] Would someone who was not told the visual idea notice it? In which frame?
- Answer: Yes, from the first frame, by the cross and the bed, and again in the X-ray.
- Evidence: boards_1.png, scene 1 shows a red cross beside the screen

### [opening] Would the first frame, still and without text, stop someone? Why?
- Answer: A big pixel creature on a medical bed is an odd pair and its colours are strong against the pale wall.
- Evidence: boards_1.png, first frame shows the slime filling the width

### [ending] How does the last frame answer the first, and does it have time?
- Answer: The next patient takes the bed with a worse number; there is a hold of 1.6 s to read it and the address.
- Evidence: "github.com/Tolgrim-arch/PixelRestore"

### [readable] What text or detail will not be read on a phone in the time it is there?
- Answer: The number, the address and the labels are read in a phone; the panels of the program in scene 8 are only recognised, and nothing depends on them.
- Evidence: boards_3.png, scene 8 shows the small panels of the real program at the right

## Defects

<!-- One block per defect. A quote or image as evidence; the stage where it was born; what the viewer loses; the concrete change.
### What is wrong, in one line
- Where:
- Origin: research | story | script | look | storyboard | motion | build | sound
- Impact:
- Fix:
- Status: open     (later: fixed | rejected: why it was not a defect | unresolved, ships: why | unresolved, blocks: why)
-->

### The X-ray does not change for four seconds
- Where: boards_2.png, scene 6, second and third frames show the same vertical lines
- Origin: build
- Impact: while the voice says how the rhythm is measured, nothing measures it, and it is the core of the program.
- Fix: from «mide» a bright marker goes along the lines at the measured step, jumping from one to the next, and leaves the body ready for the horizontal lines.
- Status: fixed
