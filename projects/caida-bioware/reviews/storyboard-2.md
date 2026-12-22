# Review: storyboard, round 2
<!-- review round=2 inputs=82fc9c9191766499 locks=a3e150c045e25578 started=2026-12-22T02:30:49 questions=true,silent,adds,happens,match,eye,skeleton,carry,rhythm,noticed,opening,ending,readable -->

Reviewed: storyboard.md, video.py, look.py and the images in projects/caida-bioware/review (open them)

<!-- Evidence, and the weakest part: name the image file and say in several words what is seen in it, or copy a literal phrase from the files, between quotes. -->
- Reviewer: independent
- Weakest part: boards_3.png, escena 9, cuadro 1: las tres filas de personas todavía a oscuras se confunden con sus sillas; se reconocen al encenderse el suelo.

## Measured by the tool

- layout: text is inside the safe area, readable in size and contrast, and does not collide

## Questions

### [true] Which figure, date, name or quotation drawn on screen is not in research.md, or could be taken for a fact when it is only an illustration?
- Answer: Las cifras, las fechas y la cita dibujadas están en la investigación, y el dato de Veilguard ya dice su unidad.
- Evidence: boards_3.png, escena 9: rótulo «1,5 millones de jugadores» en la segunda línea, bajo «The Veilguard:».

### [silent] What does a viewer understand without sound, and at which scene do they get lost?
- Answer: Se sigue todo lo principal: encierro, espera, nave, nieve, sillas impuestas, luces que se van y un dibujo a medias que cae. Lo más difícil es el motivo de las sillas, que aclaran los rótulos.
- Evidence: boards_1.png, escena 2: siete personas sentadas en la cornisa bajo «BioWare 1995 – 2026», una mirando su reloj.

### [adds] Which scene only shows what the voice says, and what could it tell instead?
- Answer: La 9 es la más literal; añade las sillas preparadas para quien no vino. El resto cuenta algo que la voz calla.
- Evidence: boards_3.png, escena 9, cuadro 3: cuatro filas de sillas grises vacías sobre cuatro filas de baldosas amarillas con gente sentada.

### [happens] In which scene are all the moments almost the same image, although `Happens` says otherwise?
- Answer: La 4 cambia poco entre sus dos últimos cuadros, pero dura 1,4 s y antes se enciende todo el dragón.
- Evidence: boards_2.png, escena 4: fachada apagada en «Les había» y cuernos amarillos completos en «funcionado».

### [match] Which description does not correspond to what is drawn?
- Answer: Ninguna se contradice de forma grave. En la 9 el texto pide círculos de luz y se dibujan baldosas encendidas; cuentan lo mismo. La media nave ya corresponde.
- Evidence: boards_4.png, escena 12, cuadro 1: cinta clara con proa en punta, ala izquierda completa y lado derecho apenas empezado.

### [eye] At each cut, where was the eye and where does the new subject appear? Which cut confuses?
- Answer: El más brusco es de 9 a 10, de filas de luces a un objeto oscuro enorme; el tamaño lo resuelve. De 12 a 13 el ojo va de la fachada apagada a la única rendija clara.
- Evidence: boards_5.png, escena 13, cuadro 1: entre cuartos oscuros destaca la puerta entreabierta de color papel.

### [skeleton] Which scenes share the same composition and size, and is the repetition deliberate?
- Answer: Se repiten la fachada, el tejado y la habitación, siempre para enseñar un cambio.
- Evidence: boards_3.png, escena 8: la misma habitación y el mismo televisor de la escena 6, ahora con un dragón incompleto y el suelo rayado.

### [carry] What element travels through the video, and what does its change tell?
- Answer: La ventana de la sala pasa del llanto a la última luz y al renglón final; el gancho trae, se lleva y firma el cierre.
- Evidence: boards_4.png, escena 12, cuadro 3: gancho rojo y etiqueta de EA solos sobre una fachada sin luces.

### [rhythm] Where does the video accelerate and where does it rest? Take the longest scene: what new thing is seen every three seconds, and what would be lost by halving it?
- Answer: Acelera en la 4 y descansa tras «apareció» y tras «compartidos». La 14, la más larga, va de la nave a las columnas, a un renglón y a la quietud; a la mitad se perdería el nombre que se queda.
- Evidence: boards_2.png, escena 5, cuadro 3: todas las ventanas negras y solo las cabezas sobre la nieve durante el silencio.

### [noticed] Would someone who was not told the visual idea notice it? In which frame?
- Answer: Sí, en la 13: las seis personas encienden sus lámparas y se sostienen unos 0,7 s antes de alejarnos.
- Evidence: Fotogramas de 44.6 y 44.9 s de la escena 13, que sigue a boards_5.png: seis cuartos amarillos, cada persona con la mano en su lámpara.

### [opening] Would the first frame, still and without text, stop someone? Why?
- Answer: Sí: una habitación muy amarilla y alguien en el suelo que cierra una puerta con la mano ya en su canto.
- Evidence: boards_1.png, escena 1, cuadro 1: brazo estirado que cruza la raya clara y toca la hoja oscura.

### [ending] How does the last frame answer the first, and does it have time?
- Answer: Quien se escondía al principio termina como un renglón con nombre y apellido, con dos segundos de quietud.
- Evidence: boards_5.png, escena 14, último cuadro: dos trazos amarillos solos en el centro de la noche.

### [readable] What text or detail will not be read on a phone in the time it is there?
- Answer: La firma de la cita es pequeña, aunque dura toda la frase. La gente del patio es menuda, pero piernas y hombros se distinguen sobre el suelo encendido.
- Evidence: boards_4.png, escena 10, cuadro 2: «Andrew Wilson, EA, 2025» en letra menuda bajo la cita de tres líneas.

## Defects

### Los siete no parecen acostados, ni siquiera personas
- Where: boards_2.png, escena 4: seis troncos en trapecio con dos ángulos por brazos, sin cabeza visible, y pies cruzados debajo
- Origin: look
- Impact: No se entiende que ya se acostumbraron al milagro; se ven camisetas colgadas o figuras con los brazos en alto, y dura 1,4 s.
- Fix: Dibujarlos de verdad tumbados: cuerpo horizontal de perfil sobre la cornisa, cabeza sobre las manos y una rodilla doblada. El que aplaude, también tumbado, con los brazos hacia arriba. Si no caben siete, dejar cuatro en cuadro.
- Status: fixed

### Los que esperan sentados parecen de pie
- Where: boards_1.png, escenas 2 y 3, y boards_2.png, escena 5: tronco recto y dos piernas verticales bajo la cornisa
- Origin: look
- Impact: Se pierde la burla central, que es esperar sentados; parecen personas asomadas o de pie delante del muro.
- Fix: Rehacer la pose: cadera sobre la cornisa, muslos vistos hacia delante con rodillas anchas, pantorrillas colgando y manos apoyadas en el borde; cabeza claramente echada atrás.
- Status: fixed

### La nieve es una tabla y las cabezas no bajan
- Where: boards_2.png, escena 5, cuadros 2 y 3: franja papel recta, de canto plano, que corta los cuerpos; en «apareció» las cabezas siguen ladeadas como antes
- Origin: storyboard
- Impact: Parece una mesa o un banco, no años de espera; y falta la reacción de mirar hacia abajo y no encontrar dibujo.
- Fix: Dar a la nieve montones irregulares, uno sobre cada regazo, con bordes que caigan por la cornisa y copos más grandes. En «producción» inclinar las siete cabezas hacia la fachada, con la barbilla sobre la nieve, y mantenerlas así en el silencio.
- Status: fixed

### El tablero no enseña el momento en que la gente enciende las lámparas
- Where: boards_5.png, escena 13: del cuadro con seis habitaciones a oscuras en «lo arreglaba gente» se pasa a la nave ya completa
- Origin: storyboard
- Impact: Es la revelación del video y no se puede comprobar que se vea la mano, la cadena y la luz; si pasa demasiado rápido, las luces vuelven a encenderse solas.
- Fix: Añadir un cuadro con las seis lámparas encendidas y los brazos en la cadena, y mantener esa imagen al menos medio segundo antes de alejarse en «sala».
- Status: fixed

### La nave de cinta parece una letra A con un palo
- Where: boards_4.png, escena 12: triángulo con travesaño, una línea central y un brazo largo hacia la izquierda, con la punta tapada por «En octubre»
- Origin: storyboard
- Impact: No se reconoce el próximo juego a medio hacer, así que al caer la cinta no se siente que se cancele nada.
- Fix: Repetir la silueta de la nave de la escena 3 con otra proa: contorno completo del lado izquierdo (proa, cabina, ala, motor) y el derecho cortado a medias. Subirla para que todo quede por encima de los subtítulos.
- Status: fixed

### La mano no toca la puerta que cierra
- Where: boards_1.png, escena 1, cuadro 1: la mano termina en mitad de la franja clara, separada de la hoja
- Origin: look
- Impact: En el primer segundo parece que pide ayuda o señala; se pierde que se esconde para llorar.
- Fix: Llevar la palma al canto de la hoja desde el primer cuadro y moverla pegada a él hasta que la raya desaparezca.
- Status: fixed

### Los arañazos parecen palos tirados en el suelo
- Where: boards_3.png, escena 8, cuadros 2 y 3: trazos claros, gruesos y cruzados sobre las tablas
- Origin: storyboard
- Impact: Se lee como restos de sillas rotas o paja, no como marcas que quedaron en el suelo.
- Fix: Hacerlos más finos y en pares paralelos, en la dirección del arrastre, en un tono apenas más claro que las tablas y cortados por las juntas.
- Status: fixed

### «1,5 millones» no dice de qué
- Where: boards_3.png, escena 9: rótulo «The Veilguard: 1,5 millones» sobre el patio de sillas
- Origin: storyboard
- Impact: Sin sonido se toma por copias vendidas o dinero; el dato de la investigación es de jugadores.
- Fix: Escribir «The Veilguard: 1,5 millones de jugadores», con «de jugadores» en la segunda línea.
- Status: fixed

### La gente del patio parece una fila de ojos
- Where: boards_3.png, escena 9: óvalos amarillos con una mancha oscura y un círculo gris en el centro
- Origin: look
- Impact: En el teléfono no se ve gente sentada, y el hueco de la mitad queda en fichas de colores.
- Fix: Agrandar hombros y cabeza hasta que tapen casi toda la silla, dejar ver el respaldo detrás y añadir rodillas o brazos; bajar la luz a una mancha más suave en el suelo, sin borde de anillo.
- Status: fixed
