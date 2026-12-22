# Review: plan, round 1
<!-- review round=1 inputs=c78ba449f20db470 locks=d0a7cbbdff26bbd7 started=2026-12-22T19:44:20 questions=draw,silent,adds,rules,idea,time,variety,link,opening,ending,true,feasible -->

Reviewed: art.md, storyboard.md, script.md

<!-- Evidence, and the weakest part: copy a literal phrase from the files, between quotes. -->
- Reviewer: same agent, no independent reader available
- Weakest part: "La IA te dio un retrato" leaves the clinic for a wall that has nothing to do with it.

## Questions

### [draw] Which scene could two illustrators draw in clearly different ways, and what is missing in its description: place, size, light, position or order?
- Answer: The scene of the computer: where Leo stands is contradictory. The rest say place, size and order.
- Evidence: "abajo a la izquierda, Leo de espaldas no: de tres cuartos"

### [silent] Told only with `Picture` and `Happens`, what is the story, and in which scene would someone without sound get lost?
- Answer: A patient, a rash, a diagnosis, an X-ray, a cure, the next one. Without sound the weak point is the portrait, which leaves the clinic without a door.
- Evidence: "Pared vacía de color crema, sin pantalla ni camilla."

### [adds] For each scene, what does the viewer learn from the picture that the voice does not say? Which one only illustrates its sentence?
- Answer: All add; the text of the licence in the computer only repeats the voice.
- Evidence: "Gratis para uso personal"

### [rules] What does each symbol, colour and object mean, and in which scene is that rule broken or needs the voice to be understood?
- Answer: Screen on the wall: colours. Yellow: what has been found. Red: disease first and strawberry afterwards, on purpose.
- Evidence: "el rojo del sarpullido vuelve como fresa"

### [idea] Would the visual idea serve another topic? What in these pictures belongs only to this one?
- Answer: It would not serve another program: pulse, grid and pixels are what this one does.
- Evidence: "measures a rhythm, finds a skeleton (the grid)"

### [time] Read each scene against its real seconds: which one asks to see or read more than fits, and which has seconds where nothing new is seen?
- Answer: The portrait asks for a touch, a turn, a return and a thought in under three seconds.
- Evidence: "En «retrato» Leo toca el marco con la mano."

### [variety] Write the size and the point of view of each scene in a row. Where are three alike together, and which is the image that nobody forgets?
- Answer: Close, whole body, fan, extreme close, wall, bed, bed, screen, room. Two beds together, on purpose: it is the same shot. The rash and the cure stay in the memory.
- Evidence: "Exactamente el mismo encuadre que la escena 6"

### [link] What stays, transforms or returns from each scene to the next? Which one could be removed or moved without anyone noticing?
- Answer: The screen, the bed and the turquoise go on; the fan and the square could swap, but the voice fixes their order.
- Evidence: "Son colores de verdad del archivo"

### [opening] What is in the very first frame, without text, and why would someone stop?
- Answer: A huge pixel slime lying on an examination bed under a screen with a 10. It is odd and clear.
- Evidence: "el slime real, de 860 px de ancho, llena el tercio central"

### [ending] How does the last image answer the first, and what does it pay that was planted earlier?
- Answer: Same room, another patient, and the screen counts again: the count of the opening becomes a habit.
- Evidence: "La consulta del primer plano, con otro paciente"

### [true] What is drawn or written on screen that research.md does not support, or that a company or a person could call unfair?
- Answer: Everything measured is in research.md. The clinic is a metaphor and nobody is accused. The number of the potion is measured.
- Evidence: "se para en 29.546"

### [feasible] Which image is hard for the engine, and does its force depend on detail that will not be there?
- Answer: The fan and the pulse. The pulse uses the data of the columns; it does not depend on fine detail.
- Evidence: "sus picos salen de las medidas reales de cada columna"

## Defects

<!-- One block per defect. A quote or image as evidence; the stage where it was born; what the viewer loses; the concrete change.
### What is wrong, in one line
- Where:
- Origin: research | story | script | look | storyboard | motion | build | sound
- Impact:
- Fix:
- Status: open     (later: fixed | rejected: why it was not a defect | unresolved, ships: why | unresolved, blocks: why)
-->

### The portrait asks for four actions in under three seconds
- Where: "En «retrato» Leo toca el marco con la mano."
- Origin: storyboard
- Impact: nothing of it is read, and the important one (there is nothing behind) is lost.
- Fix: one action: in the pause the frame turns until it is a line. Leo only looks.
- Status: open

### The text of the licence repeats the voice
- Where: "Gratis para uso personal"
- Origin: storyboard
- Impact: the viewer reads what they are hearing and misses the screen.
- Fix: what the voice leaves out: "Uso comercial: pide permiso".
- Status: open

### Leo has two positions in the scene of the computer
- Where: "abajo a la izquierda, Leo de espaldas no: de tres cuartos"
- Origin: storyboard
- Impact: it cannot be drawn.
- Fix: Leo stands to the left of the table, whole, turned to the screen.
- Status: open
