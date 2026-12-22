# Review: look, round 1
<!-- review round=1 inputs=3064682ba3311e54 locks=526a3683e0cf3e74 started=2026-12-22T02:21:22 questions=idea,belongs,first-look,scale,drawing,colour,type,defaults,machine,useful -->

Reviewed: art.md, look.py and the images in projects/caida-bioware/review (open them)

<!-- Evidence, and the weakest part: name the image file and say in several words what is seen in it, or copy a literal phrase from the files, between quotes. -->
- Reviewer: independent
- Weakest part: look.png, frame «sillas»: el racimo de sillas claras cae encima del dragón de puntos del mismo color y ninguno de los dos se lee.

## Measured by the tool

- layout: text is inside the safe area, readable in size and contrast, and does not collide

## Questions

### [idea] Is the visual idea of art.md recognisable in the frames by someone who has not read it?
- Answer: Sí en la nave: se ve un edificio cuyas ventanas encendidas forman un dibujo, y en varias hay cabezas y hombros. Falla en el tejado: los siete no parecen gente que espera sentada.
- Evidence: look.png, frame «nave»: ventanas amarillas en forma de nave sobre la fachada oscura, con siluetas, plantas y monitores dentro; arriba, siete figuras azul grisáceo que parecen de pie.

### [belongs] What in these frames could only belong to this topic, and what would work for any other?
- Answer: Son propios la nave hecha de ventanas habitadas y el gancho que trae doce sillas al sitio de una. La persona encogida junto a la puerta y la lámpara serviría para cualquier video sobre ansiedad; solo la fuente escrita la sitúa.
- Evidence: look.png, frame «sillas»: gancho rojo de grúa con un racimo de sillas claras sobre un televisor, y una silla sola a la izquierda.

### [first-look] In each frame, what is seen first and what second, and does that hold in the grey version?
- Answer: Puerta: pared amarilla y persona, luego la raya de claridad. Nave: el dibujo, luego el tejado. Sillas: el racimo, y después nada claro, porque el dragón se pierde. Sala: la puerta y la persona; las otras cinco no se ven. En gris se mantiene, salvo que el gancho pierde su peso y el racimo se funde con el dragón.
- Evidence: look.png, fila gris de abajo: en «sillas» el racimo y los puntos de la pantalla son la misma mancha blanca; en «sala a oscuras» solo destaca la rendija clara de la puerta.

### [scale] How different are the frames in size, density and position of the weight? Where is the composition timid or evenly spread?
- Answer: Hay cuatro distancias distintas y el peso cambia de sitio. Lo tímido es la sala a oscuras, con seis cuartos iguales y uno que se lee pequeño, y el cuarto inferior de sillas, que es un bloque negro sin función.
- Evidence: look.png, frame «sillas»: banda casi negra vacía bajo el suelo de tablas, de lado a lado, cerca de un cuarto de la altura.

### [drawing] Which shape is the worst drawn (silhouette, proportion, light), and what gives it away?
- Answer: Las siete figuras del tejado son lo peor: cabeza grande, tronco ancho y dos piernas cortas y rectas que cuelgan por delante de la cornisa sin muslos ni rodillas. Las delata que parecen niños de pie o muñecos, no adultos sentados. Le sigue la capucha, que parece un casco.
- Evidence: look.png, frame «nave»: siete figuras casi iguales sobre la cornisa, con las manos claras en el pecho y piernas rectas como palos.

### [colour] What does each colour do, and which one could disappear without the story noticing?
- Answer: Amarillo es persona, rojo es EA y papel es información; los tres se sostienen. Pero papel hace a la vez de sillas y de dragón, y ahí se anulan. Sobra el marrón grisáceo del suelo de sillas, que no está en la paleta y no cuenta nada.
- Evidence: art.md dice del suelo: "la misma luz de lámpara cuando cae sobre la madera de una habitación encendida; nunca aparece sin ella"

### [type] Does the text have the right size, place and voice, and does the frame say something without it?
- Answer: «Dragon Age, 2017» tiene tamaño, lugar y voz de dato pintado en la pared. La fuente de la puerta es discreta, y en la miniatura de teléfono casi desaparece, lo que es aceptable en una fuente. Las cuatro imágenes cuentan algo sin texto.
- Evidence: look.png, frames «puerta» y «sillas»: «Testimonio anónimo. Kotaku, 2019» fino en el dintel, y «Dragon Age, 2017» grande arriba a la izquierda, junto al gancho.

### [defaults] Which of the usual defaults appear, and is the reason written in art.md true when you look at the image?
- Answer: Aparece el fondo azul noche con un acento cálido, pero el motivo escrito se cumple: el amarillo sale de habitaciones y no hay brillos. No hay logos, tarjetas ni directivos.
- Evidence: art.md: "es de noche porque hace falta que una luz signifique una persona"

### [machine] Which single thing gives away that nobody decided it (see `vf-art-direction/references/polish.md`), and what in the topic's world would replace it?
- Answer: La persona de pie copiada: el mismo perfil rígido, con los brazos pegados, repetido en los seis cuartos y solo volteado. En una oficina real cada uno alcanzaría su lámpara a su manera: agachado, sentado en la mesa, con un brazo en alto.
- Evidence: look.png, frame «sala a oscuras»: seis siluetas idénticas de perfil, erguidas y sin gesto, al lado de lámparas de pie también idénticas.

### [useful] With these pieces, can the most difficult moment of the script be drawn, or is something missing?
- Answer: Casi. El momento más difícil es cuando la gente enciende la nave desde dentro, y falta la acción: nadie toca una cadena y la lámpara de la sala está lejos de su persona. También falta la clavija, que la escena del enchufe necesita presentada antes.
- Evidence: look.png, frame «sala a oscuras»: la persona recortada en la puerta tiene los brazos caídos y su lámpara queda apagada en la pared opuesta, a la izquierda.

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
- Status: open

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
- Status: open

### Cinco de las seis personas a oscuras no se ven y son copias
- Where: look.png, frame «sala a oscuras», y su miniatura: solo se distingue la rendija de la puerta
- Origin: look
- Impact: El espectador cree que hay una sola persona en el edificio, y la frase «lo arreglaba gente» se queda sin gente hasta que se encienden.
- Fix: Aclarar siluetas y lámparas apagadas un paso (cerca de #34495A sobre #0E1A22) y usar al menos tres poses distintas: sentada a la mesa, agachada, de pie con el brazo en alto. Quitar la nariz y la visera del perfil, porque art.md pide personas sin cara.
- Status: open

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
- Status: open
