# Review: storyboard, round 1
<!-- review round=1 inputs=861b7289831c9056 locks=a3e150c045e25578 started=2026-12-22T02:26:57 questions=true,silent,adds,happens,match,eye,skeleton,carry,rhythm,noticed,opening,ending,readable -->

Reviewed: storyboard.md, video.py, look.py and the images in projects/caida-bioware/review (open them)

<!-- Evidence, and the weakest part: name the image file and say in several words what is seen in it, or copy a literal phrase from the files, between quotes. -->
- Reviewer: independent
- Weakest part: boards_2.png, escena 4: seis figuras del tejado son trapecios con brazos en ángulo y sin cabeza visible; no se entiende que estén acostadas.

## Measured by the tool

- layout: text is inside the safe area, readable in size and contrast, and does not collide

## Questions

### [true] Which figure, date, name or quotation drawn on screen is not in research.md, or could be taken for a fact when it is only an illustration?
- Answer: Las cifras y fechas dibujadas están en la investigación. «1,5 millones» queda ambiguo porque no dice que son jugadores.
- Evidence: boards_3.png, escena 9: «The Veilguard: 1,5 millones», sin unidad, encima de las filas de sillas.

### [silent] What does a viewer understand without sound, and at which scene do they get lost?
- Answer: Se entiende la sala, el edificio, la nave, las sillas impuestas y las luces que se van. Se pierde en las escenas 4 y 5, por la postura y la nieve.
- Evidence: boards_2.png, escena 5: una franja clara y recta cruza los cuerpos y deja las piernas debajo.

### [adds] Which scene only shows what the voice says, and what could it tell instead?
- Answer: La 9 es la más literal, media sala llena para «la mitad»; se salva porque enseña el hueco preparado. Las demás añaden algo.
- Evidence: "El hueco se mide de un vistazo: medio patio preparado para gente que no vino."

### [happens] In which scene are all the moments almost the same image, although `Happens` says otherwise?
- Answer: La 10 repite el racimo en sus dos últimos cuadros, a propósito. En la 4 el segundo y el tercero son casi iguales, y el aplauso apenas se nota.
- Evidence: boards_4.png, escena 10: gancho y sillas idénticos en «en línea» y en «quitado».

### [match] Which description does not correspond to what is drawn?
- Answer: Escena 4, «recostadas»; escena 5, cabezas que bajan; escena 12, media nave. Ninguna se reconoce en el dibujo.
- Evidence: "En «producción» las siete cabezas bajan a la vez para mirar la fachada."

### [eye] At each cut, where was the eye and where does the new subject appear? Which cut confuses?
- Answer: Los cortes principales conservan el sitio: 5 a 6 cambia de lugar con una silla clara a la izquierda. El de 9 a 10 es el más brusco, de filas de luces a un micrófono oscuro, pero su tamaño lo resuelve.
- Evidence: boards_4.png, escena 10, cuadro 1: un micrófono negro con rejilla ocupa el centro sobre la pared vacía.

### [skeleton] Which scenes share the same composition and size, and is the repetition deliberate?
- Answer: 2, 3, 11, 13 y 14 comparten la fachada; 4 y 5, el tejado; 6 y 8, la habitación. Es deliberado, porque cada regreso trae un cambio.
- Evidence: "Misma habitación, a la inversa; el gancho hace el camino contrario."

### [carry] What element travels through the video, and what does its change tell?
- Answer: La ventana de la sala: llanto, punto de un dibujo, última luz y renglón de créditos. El gancho rojo cuenta lo que EA trae y se lleva.
- Evidence: boards_4.png, escena 12, cuadro 2: una sola ventana amarilla con una persona de pie en toda la fachada oscura.

### [rhythm] Where does the video accelerate and where does it rest? Take the longest scene: what new thing is seen every three seconds, and what would be lost by halving it?
- Answer: Acelera en la 4 y descansa en el silencio de la 5, en la 10 y al final. La 14, la más larga, pasa de nave a columnas, a un renglón y a quietud; a la mitad perdería el nombre que se queda.
- Evidence: boards_5.png, escena 14: tres columnas de trazos amarillos y después un único renglón en el centro.

### [noticed] Would someone who was not told the visual idea notice it? In which frame?
- Answer: Sí, al volver de las seis habitaciones a la nave, si las lámparas se ven encender. El tablero no enseña ese instante.
- Evidence: boards_5.png, escena 13: seis personas junto a lámparas apagadas y, en el cuadro siguiente, la nave entera iluminada.

### [opening] Would the first frame, still and without text, stop someone? Why?
- Answer: Sí: una ventana muy amarilla y alguien encapuchado en el suelo junto a una puerta abierta. La mano en el aire le quita claridad.
- Evidence: boards_1.png, escena 1, cuadro 1: silueta sentada con el brazo estirado hacia la raya clara de la puerta.

### [ending] How does the last frame answer the first, and does it have time?
- Answer: La persona escondida del principio se vuelve un renglón con nombre y apellido, solo en la noche. Tiene dos segundos de quietud.
- Evidence: "Cada luz era un nombre y un apellido; el renglón que se queda es el de la ventana de la sala."

### [readable] What text or detail will not be read on a phone in the time it is there?
- Answer: La persona de la sala casi no se ve en la fachada entera, aunque el alejamiento la sitúa. La firma de Wilson es pequeña, y la media nave queda en parte bajo el subtítulo.
- Evidence: boards_4.png, escena 10: «Andrew Wilson, EA, 2025» en letra pequeña bajo la cita, sobre el gancho apagado.

## Defects

<!-- One block per defect. A quote or image as evidence; the stage where it was born; what the viewer loses; the concrete change.
### What is wrong, in one line
- Where:
- Origin: research | story | script | look | storyboard | motion | build | sound
- Impact:
- Fix:
- Status: open     (later: fixed | rejected: why it was not a defect | unresolved, ships: why | unresolved, blocks: why)
-->

### Los siete no parecen acostados, ni siquiera personas
- Where: boards_2.png, escena 4: seis troncos en trapecio con dos ángulos por brazos, sin cabeza visible, y pies cruzados debajo
- Origin: look
- Impact: No se entiende que ya se acostumbraron al milagro; se ven camisetas colgadas o figuras con los brazos en alto, y dura 1,4 s.
- Fix: Dibujarlos de verdad tumbados: cuerpo horizontal de perfil sobre la cornisa, cabeza sobre las manos y una rodilla doblada. El que aplaude, también tumbado, con los brazos hacia arriba. Si no caben siete, dejar cuatro en cuadro.
- Status: open

### Los que esperan sentados parecen de pie
- Where: boards_1.png, escenas 2 y 3, y boards_2.png, escena 5: tronco recto y dos piernas verticales bajo la cornisa
- Origin: look
- Impact: Se pierde la burla central, que es esperar sentados; parecen personas asomadas o de pie delante del muro.
- Fix: Rehacer la pose: cadera sobre la cornisa, muslos vistos hacia delante con rodillas anchas, pantorrillas colgando y manos apoyadas en el borde; cabeza claramente echada atrás.
- Status: open

### La nieve es una tabla y las cabezas no bajan
- Where: boards_2.png, escena 5, cuadros 2 y 3: franja papel recta, de canto plano, que corta los cuerpos; en «apareció» las cabezas siguen ladeadas como antes
- Origin: storyboard
- Impact: Parece una mesa o un banco, no años de espera; y falta la reacción de mirar hacia abajo y no encontrar dibujo.
- Fix: Dar a la nieve montones irregulares, uno sobre cada regazo, con bordes que caigan por la cornisa y copos más grandes. En «producción» inclinar las siete cabezas hacia la fachada, con la barbilla sobre la nieve, y mantenerlas así en el silencio.
- Status: open

### El tablero no enseña el momento en que la gente enciende las lámparas
- Where: boards_5.png, escena 13: del cuadro con seis habitaciones a oscuras en «lo arreglaba gente» se pasa a la nave ya completa
- Origin: storyboard
- Impact: Es la revelación del video y no se puede comprobar que se vea la mano, la cadena y la luz; si pasa demasiado rápido, las luces vuelven a encenderse solas.
- Fix: Añadir un cuadro con las seis lámparas encendidas y los brazos en la cadena, y mantener esa imagen al menos medio segundo antes de alejarse en «sala».
- Status: open

### La nave de cinta parece una letra A con un palo
- Where: boards_4.png, escena 12: triángulo con travesaño, una línea central y un brazo largo hacia la izquierda, con la punta tapada por «En octubre»
- Origin: storyboard
- Impact: No se reconoce el próximo juego a medio hacer, así que al caer la cinta no se siente que se cancele nada.
- Fix: Repetir la silueta de la nave de la escena 3 con otra proa: contorno completo del lado izquierdo (proa, cabina, ala, motor) y el derecho cortado a medias. Subirla para que todo quede por encima de los subtítulos.
- Status: open

### La mano no toca la puerta que cierra
- Where: boards_1.png, escena 1, cuadro 1: la mano termina en mitad de la franja clara, separada de la hoja
- Origin: look
- Impact: En el primer segundo parece que pide ayuda o señala; se pierde que se esconde para llorar.
- Fix: Llevar la palma al canto de la hoja desde el primer cuadro y moverla pegada a él hasta que la raya desaparezca.
- Status: open

### Los arañazos parecen palos tirados en el suelo
- Where: boards_3.png, escena 8, cuadros 2 y 3: trazos claros, gruesos y cruzados sobre las tablas
- Origin: storyboard
- Impact: Se lee como restos de sillas rotas o paja, no como marcas que quedaron en el suelo.
- Fix: Hacerlos más finos y en pares paralelos, en la dirección del arrastre, en un tono apenas más claro que las tablas y cortados por las juntas.
- Status: open

### «1,5 millones» no dice de qué
- Where: boards_3.png, escena 9: rótulo «The Veilguard: 1,5 millones» sobre el patio de sillas
- Origin: storyboard
- Impact: Sin sonido se toma por copias vendidas o dinero; el dato de la investigación es de jugadores.
- Fix: Escribir «The Veilguard: 1,5 millones de jugadores», con «de jugadores» en la segunda línea.
- Status: open

### La gente del patio parece una fila de ojos
- Where: boards_3.png, escena 9: óvalos amarillos con una mancha oscura y un círculo gris en el centro
- Origin: look
- Impact: En el teléfono no se ve gente sentada, y el hueco de la mitad queda en fichas de colores.
- Fix: Agrandar hombros y cabeza hasta que tapen casi toda la silla, dejar ver el respaldo detrás y añadir rodillas o brazos; bajar la luz a una mancha más suave en el suelo, sin borde de anillo.
- Status: open
