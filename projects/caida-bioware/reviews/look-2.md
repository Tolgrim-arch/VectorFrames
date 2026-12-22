# Review: look, round 2
<!-- review round=2 inputs=f5e63659f8d12bfa locks=526a3683e0cf3e74 started=2026-12-22T02:26:40 questions=idea,belongs,first-look,scale,drawing,colour,type,defaults,machine,useful -->

Reviewed: art.md, look.py and the images in projects/caida-bioware/review (open them)

<!-- Evidence, and the weakest part: name the image file and say in several words what is seen in it, or copy a literal phrase from the files, between quotes. -->
- Reviewer: independent
- Weakest part: look.png, frame «nave»: las siete figuras de la cornisa tienen el tronco vertical y dos piernas rectas y cortas; parecen gente de pie en pantalón corto, no sentada.

## Measured by the tool

- layout: text is inside the safe area, readable in size and contrast, and does not collide

## Questions

### [idea] Is the visual idea of art.md recognisable in the frames by someone who has not read it?
- Answer: Sí: la fachada forma una nave con ventanas habitadas, y la sala a oscuras enseña a la gente junto a las lámparas.
- Evidence: look.png, frame «nave»: ventanas amarillas con siluetas, plantas y monitores que juntas dibujan una nave simétrica.

### [belongs] What in these frames could only belong to this topic, and what would work for any other?
- Answer: Son propios la nave hecha de oficinas y las sillas en línea que invaden el juego de uno; la sala con puerta serviría para otro tema sobre estrés laboral.
- Evidence: "Una silla es un jugador: una sola silla es un juego para uno; muchas sillas atadas con un cable son un juego en línea."

### [first-look] In each frame, what is seen first and what second, and does that hold in the grey version?
- Answer: Puerta: raya clara y luego persona. Nave: dibujo y luego tejado. Sillas: racimo, silla sola y televisor. Sala: rendija y luego las demás personas. En gris se mantiene.
- Evidence: look.png, fila de versiones grises: la nave clara sobre el muro oscuro y la rendija blanca de la sala siguen siendo lo primero.

### [scale] How different are the frames in size, density and position of the weight? Where is the composition timid or evenly spread?
- Answer: Hay cuatro distancias distintas, de una habitación a una fachada entera. La más repartida es la sala a oscuras, seis casillas iguales, aunque la rendija le da un centro.
- Evidence: look.png: en «puerta» una ventana llena el cuadro y en «nave» cada ventana es un cuadrito; en «sala a oscuras» hay dos columnas de habitaciones.

### [drawing] Which shape is the worst drawn (silhouette, proportion, light), and what gives it away?
- Answer: Los siete del tejado: los muslos son dos bloques bajo la cadera y no avanzan hacia delante. También la capucha, con pico recto en la nuca.
- Evidence: look.png, frame «nave»: siete cuerpos azul grisáceo con piernas verticales que pisan la hilera de ventanas de arriba.

### [colour] What does each colour do, and which one could disappear without the story noticing?
- Answer: El amarillo es gente, el rojo es EA y el papel es información; ninguno sobra. El ocre del suelo solo acompaña a la lámpara.
- Evidence: "#C8452F orden: lo que llega de EA, que es el gancho y el cable"

### [type] Does the text have the right size, place and voice, and does the frame say something without it?
- Answer: Tamaño y lugar correctos, sobre el muro y sin tarjeta. Sin texto los cuadros siguen diciendo algo; «Dragon Age, 2017» sí hace falta para saber el juego.
- Evidence: look.png, frame «sillas»: «Dragon Age, 2017» en dos líneas grandes, arriba a la izquierda, sobre pared lisa junto al gancho rojo.

### [defaults] Which of the usual defaults appear, and is the reason written in art.md true when you look at the image?
- Answer: Aparece el fondo oscuro con acento cálido, pero la razón es cierta: cada luz es una persona y no hay brillos.
- Evidence: "es de noche porque hace falta que una luz signifique una persona"

### [machine] Which single thing gives away that nobody decided it (see `vf-art-direction/references/polish.md`), and what in the topic's world would replace it?
- Answer: El reparto uniforme de las sillas que flotan: nadie decidió cómo pesan. Lo sustituye un manojo real, colgado y apretado por su cable.
- Evidence: look.png, frame «sillas»: a la izquierda y a la derecha del racimo hay sillas en el aire que ni el cable ni otra silla sostienen.

### [useful] With these pieces, can the most difficult moment of the script be drawn, or is something missing?
- Answer: Casi todo: hay personas junto a la cadena, lámparas y la nave. Falta una postura sentada creíble para los del tejado.
- Evidence: look.png, frame «sala a oscuras»: seis personas, de pie y sentadas, con la mano junto a la cadena o el pie de su lámpara apagada.

## Defects

<!-- One block per defect. A quote or image as evidence; the stage where it was born; what the viewer loses; the concrete change.
### What is wrong, in one line
- Where:
- Origin: research | story | script | look | storyboard | motion | build | sound
- Impact:
- Fix:
- Status: open     (later: fixed | rejected: why it was not a defect | unresolved, ships: why | unresolved, blocks: why)
-->

### El racimo de sillas tapa el dragón y los dos se vuelven una mancha
- Where: look.png, frame «sillas», pantalla del televisor: sillas color papel sobre puntos color papel
- Origin: look
- Impact: No se sabe que en la pantalla hay un dragón, así que se pierde qué juego están invadiendo; en el teléfono solo queda un enredo blanco.
- Fix: Separar racimo y televisor: subir y compactar el racimo en el centro, por encima de la pantalla, y dejar el dragón entero a la vista con al menos 60 px de aire. Bajar el dragón a un papel apagado (hacia #5C7887) mientras las sillas pasen cerca.
- Status: fixed

### Los siete del tejado parecen de pie, y parecen niños
- Where: look.png, frame «nave», cornisa: troncos anchos con dos piernas cortas y rectas
- Origin: look
- Impact: No se entiende que esperan sentados; se pierde la burla de los que miran al cielo mientras otros trabajan.
- Fix: Redibujarlos sentados: cadera apoyada en la cornisa, muslos cortos hacia delante, rodillas marcadas y pantorrillas colgando sobre la fachada; cabeza un 25 % menor y echada atrás. Variar anchura, altura e inclinación, y juntar a dos.
- Status: open

### Nadie puede encender su lámpara: brazos caídos y la de la sala, lejos
- Where: look.png, frame «sala a oscuras»: seis personas rígidas; en la sala, la lámpara está en la pared opuesta a la persona
- Origin: look
- Impact: El final depende de ver que alguien tira de la cadena; con estas piezas las luces se encenderían solas, que es justo la magia que el video desmiente.
- Fix: Añadir una pose con el brazo levantado y la mano en la cadena, y poner la lámpara de la sala al alcance de la persona, pegada a la puerta, igual que en la escena 1. Mostrar esa pose en el styleframe.
- Status: fixed

### Cinco de las seis personas a oscuras no se ven y son copias
- Where: look.png, frame «sala a oscuras», y su miniatura: solo se distingue la rendija de la puerta
- Origin: look
- Impact: El espectador cree que hay una sola persona en el edificio, y la frase «lo arreglaba gente» se queda sin gente hasta que se encienden.
- Fix: Aclarar siluetas y lámparas apagadas un paso (cerca de #34495A sobre #0E1A22) y usar al menos tres poses distintas: sentada a la mesa, agachada, de pie con el brazo en alto. Quitar la nariz y la visera del perfil, porque art.md pide personas sin cara.
- Status: fixed

### El cable no ata las sillas y no termina en una clavija
- Where: look.png, frame «sillas»: la línea roja serpentea por delante y acaba suelta sobre una silla; varias sillas flotan sin tocar nada
- Origin: look
- Impact: Parecen sillas cayendo junto a una cinta, no un juego en línea impuesto; y en la escena siguiente la clavija llega sin explicación.
- Fix: Pasar el cable por los respaldos, con tramos por detrás y por delante, y juntar las sillas hasta que se toquen y cuelguen del gancho. Terminarlo en una clavija roja grande de cinco patas que cuelgue por debajo del racimo.
- Status: open

### La mano queda en el aire, en medio de la rendija
- Where: look.png, frame «puerta»: el brazo cruza la franja clara y se detiene antes del borde de la hoja
- Origin: look
- Impact: No se entiende que cierra la puerta para que no lo oigan; parece que señala o pide algo.
- Fix: Llevar la palma hasta el canto de la hoja, con los dedos doblados sobre él, y estrechar la rendija si el brazo no llega.
- Status: open

### La capucha parece un casco y la cabeza no se hunde
- Where: look.png, frame «puerta»: cabeza grande y redonda, con una esquina recta en la nuca y corte brusco en la espalda
- Origin: look
- Impact: La primera imagen debe leerse como alguien que llora, y se lee como una figura con casco.
- Fix: Hacer que la capucha caiga en pliegue continuo hasta los hombros, sin la esquina de la nuca, reducir la cabeza un 15 % e inclinarla hacia las rodillas con la espalda curvada.
- Status: open

### Suelo marrón fuera de la paleta y un cuarto de cuadro negro sin función
- Where: look.png, frame «sillas»: tablas marrón grisáceo y, debajo, una banda casi negra vacía
- Origin: look
- Impact: La habitación parece cortada por error y de otro video; el peso se queda arriba y el pie, muerto.
- Fix: Pintar las tablas en tono edificio (#1C2F3A y su aclarado) y ocupar la banda con el forjado y las ventanas apagadas del piso de abajo, en noche y edificio, para que se lea como corte del mismo edificio y siga siendo tranquila para los subtítulos.
- Status: fixed
