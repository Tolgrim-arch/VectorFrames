# Review: look, round 3
<!-- review round=3 inputs=62d627cbfcc1a13f locks=526a3683e0cf3e74 started=2026-12-22T02:30:32 questions=idea,belongs,first-look,scale,drawing,colour,type,defaults,machine,useful -->

Reviewed: art.md, look.py and the images in projects/caida-bioware/review (open them)

<!-- Evidence, and the weakest part: name the image file and say in several words what is seen in it, or copy a literal phrase from the files, between quotes. -->
- Reviewer: independent
- Weakest part: look.png, frame «sillas»: una silla clara del racimo cruza el cuerno izquierdo del dragón del televisor y enreda un poco esa esquina, aunque el dragón se reconoce.

## Measured by the tool

- layout: text is inside the safe area, readable in size and contrast, and does not collide

## Questions

### [idea] Is the visual idea of art.md recognisable in the frames by someone who has not read it?
- Answer: Sí: las ventanas encendidas forman la nave y los siete, ya sentados de perfil, la aplauden sin mirar abajo.
- Evidence: look.png, frame «nave»: siete figuras azuladas en la cornisa, con las piernas colgando sobre las ventanas oscuras de la primera fila.

### [belongs] What in these frames could only belong to this topic, and what would work for any other?
- Answer: Lo propio es el juego para uno invadido por sillas en línea y la nave hecha de oficinas. La habitación con puerta valdría para cualquier historia de estrés.
- Evidence: look.png, frame «sillas»: una silla sola frente al televisor con cara de dragón, y encima doce sillas colgadas de un gancho.

### [first-look] In each frame, what is seen first and what second, and does that hold in the grey version?
- Answer: Primero la ventana, la nave, el racimo y la rendija; después la persona, el tejado, el televisor y los demás cuartos. En gris el orden no cambia.
- Evidence: look.png, versión gris de «sala a oscuras»: la rendija blanca de la puerta destaca y las cinco siluetas grises quedan detrás.

### [scale] How different are the frames in size, density and position of the weight? Where is the composition timid or evenly spread?
- Answer: Varían bien: una habitación, la fachada entera, un interior y seis cuartos. El más repartido es el de los seis cuartos, a propósito.
- Evidence: "El tamaño alterna: una ventana sola llena la pantalla, luego el edificio entero"

### [drawing] Which shape is the worst drawn (silhouette, proportion, light), and what gives it away?
- Answer: El racimo: las patas y los respaldos se cruzan tanto que cuesta contar sillas, aunque se lee como un montón atado. La capucha ya es tela.
- Evidence: look.png, frame «sillas»: maraña de patas claras alrededor del cable rojo, con una silla encima de la esquina del televisor.

### [colour] What does each colour do, and which one could disappear without the story noticing?
- Answer: Cada color tiene su trabajo: el amarillo, gente; el rojo, EA; el papel, información. Ninguno sobra.
- Evidence: "#F4B942 lámpara: solo la luz que enciende una persona; ninguna otra cosa puede ser de este color"

### [type] Does the text have the right size, place and voice, and does the frame say something without it?
- Answer: El tamaño y el sitio son correctos, y las imágenes se sostienen sin él. La fuente del testimonio es discreta, pero se lee.
- Evidence: look.png, frame «puerta»: «Testimonio anónimo. Kotaku, 2019» en una línea clara sobre el muro liso, encima de la ventana.

### [defaults] Which of the usual defaults appear, and is the reason written in art.md true when you look at the image?
- Answer: El fondo oscuro con acento cálido sigue ahí y su motivo se cumple. No hay brillos ni logos.
- Evidence: "No hay resplandores ni bordes brillantes, y hay un solo color de luz."

### [machine] Which single thing gives away that nobody decided it (see `vf-art-direction/references/polish.md`), and what in the topic's world would replace it?
- Answer: Las ventanas vacías, rectángulos amarillos sin nadie, se repiten bastante; las siluetas, plantas y monitores que las rodean lo compensan.
- Evidence: look.png, frame «nave»: en la proa casi todas las ventanas son un cuadro amarillo liso con un travesaño, sin persona ni mueble.

### [useful] With these pieces, can the most difficult moment of the script be drawn, or is something missing?
- Answer: Sí. El momento difícil, la gente que enciende la nave, ya se puede dibujar con estas piezas.
- Evidence: look.png, frame «sala a oscuras»: en el cuarto de la rendija alguien de pie alarga la mano hacia la cadena de su lámpara.

## Defects

<!-- One block per defect. A quote or image as evidence; the stage where it was born; what the viewer loses; the concrete change.
### What is wrong, in one line
- Where:
- Origin: research | story | script | look | storyboard | motion | build | sound
- Impact:
- Fix:
- Status: open     (later: fixed | rejected: why it was not a defect | unresolved, ships: why | unresolved, blocks: why)
-->

### Los siete del tejado parecen de pie, y parecen niños
- Where: look.png, frame «nave», cornisa: troncos anchos con dos piernas cortas y rectas
- Origin: look
- Impact: No se entiende que esperan sentados; se pierde la burla de los que miran al cielo mientras otros trabajan.
- Fix: Redibujarlos sentados: cadera apoyada en la cornisa, muslos cortos hacia delante, rodillas marcadas y pantorrillas colgando sobre la fachada; cabeza un 25 % menor y echada atrás. Variar anchura, altura e inclinación, y juntar a dos.
- Status: fixed

### El cable no ata las sillas y no termina en una clavija
- Where: look.png, frame «sillas»: la línea roja serpentea por delante y acaba suelta sobre una silla; varias sillas flotan sin tocar nada
- Origin: look
- Impact: Parecen sillas cayendo junto a una cinta, no un juego en línea impuesto; y en la escena siguiente la clavija llega sin explicación.
- Fix: Pasar el cable por los respaldos, con tramos por detrás y por delante, y juntar las sillas hasta que se toquen y cuelguen del gancho. Terminarlo en una clavija roja grande de cinco patas que cuelgue por debajo del racimo.
- Status: fixed

### La mano queda en el aire, en medio de la rendija
- Where: look.png, frame «puerta»: el brazo cruza la franja clara y se detiene antes del borde de la hoja
- Origin: look
- Impact: No se entiende que cierra la puerta para que no lo oigan; parece que señala o pide algo.
- Fix: Llevar la palma hasta el canto de la hoja, con los dedos doblados sobre él, y estrechar la rendija si el brazo no llega.
- Status: fixed

### La capucha parece un casco y la cabeza no se hunde
- Where: look.png, frame «puerta»: cabeza grande y redonda, con una esquina recta en la nuca y corte brusco en la espalda
- Origin: look
- Impact: La primera imagen debe leerse como alguien que llora, y se lee como una figura con casco.
- Fix: Hacer que la capucha caiga en pliegue continuo hasta los hombros, sin la esquina de la nuca, reducir la cabeza un 15 % e inclinarla hacia las rodillas con la espalda curvada.
- Status: fixed

### La capucha se lee como melena larga y convierte al testigo anónimo en una mujer
- Where: look.png, frame «puerta», y boards_1.png, escena 1: flequillo recto, pelo hasta media espalda y nariz de perfil
- Origin: look
- Impact: El testimonio es anónimo y la imagen parece revelar que es una mujer; además se pierde la capucha, que es lo que distingue a esta persona de la que vuelve al final. art.md pide figuras «sin cara y sin género marcado».
- Fix: Terminar la capucha en los hombros, con un pico corto de tela atrás y un pliegue en el cuello; dejar la abertura como un borde curvo continuo alrededor de la cara, sin flequillo ni nariz. Un cordón corto en color papel ayuda a leer la prenda.
- Status: fixed
