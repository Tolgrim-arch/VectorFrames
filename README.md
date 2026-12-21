# VectorFrames

Motor determinista de **motion graphics vectoriales** para spots publicitarios y vídeos verticales
(TikTok, Instagram Reels, YouTube Shorts). Las escenas se escriben en Python con su propio sistema de
elementos vectoriales y se compilan a un proyecto **HyperFrames** que se renderiza a MP4.

![demo](examples/spot_demo.gif)

## Principios
- **Python es la única fuente de verdad.** Cada propiedad animada se evalúa en Python y se *hornea*
  por frame en el HTML. El runtime del navegador solo aplica valores, así que la vista previa en Python
  y el MP4 de HyperFrames coinciden por construcción. No usa GSAP ni CDN.
- **Núcleo solo con la stdlib** (`dependencies = []`), offline y determinista.
- Estilo por defecto **flat sin contornos**.

## Funciones inspiradas en After Effects
| AE | VectorFrames |
|---|---|
| Keyframes + Graph Editor | `keys((t, v, ease), ...)`, `cubic_bezier(x1, y1, x2, y2)`, presets `snappy`, `punch`, `smooth`, `anticipate`, `back_out`, `elastic_out`, `bounce_out` |
| `wiggle(freq, amp)` | `wiggle(freq, amp, seed=)` (ruido suave con semilla) |
| `loopOut("cycle" / "pingpong")` | `loop(..., mode="cycle" / "pingpong")` |
| Animador de texto (stagger) | `stagger(n, t0, step)` |
| Pop / overshoot | `pop_in(t0, dur=, ease="punch")` |
| Precomps / parenting | `Group(children=[...])` con transformaciones anidadas |
| Audio | `Composition(audio=Audio("musica.mp3"))` |

Las propiedades animables de cada elemento son `x`, `y`, `rotation`, `scale_x`, `scale_y` y `opacity`.
Los elementos (`Rect`, `Ellipse`, `Path`, `Text` y `Group`) se dibujan alrededor de su origen local, que es el pivote.

## Audio, transcripción y subtítulos con personalidad
```bash
# 1. Convertir audio (wav, mp3, m4a, aac, ogg, opus, flac); --normalize ajusta el volumen a -14 LUFS (redes sociales)
python -m vectorframes convert voz.wav voz.m4a --normalize
# 2. Timestamps palabra por palabra, alineados con el guion
python -m vectorframes transcribe voz.m4a --script guion.txt -o palabras.json --srt palabras.srt
```
- **Métodos:**
  - Con `faster-whisper` (o `vosk`) instalado, se usa reconocimiento de voz (`--backend faster-whisper`) y el resultado se ajusta al guion: ortografía exacta, y las palabras no reconocidas se interpolan.
  - Sin reconocedor, se usa el **alineador offline** (`--backend align`, solo stdlib). Divide la voz en frases usando silencios y puntuación del guion (`¿?`, `.`, `,`, `[pausa]`) y, dentro de cada frase, hace un Viterbi sobre clases fonéticas del español (vocal, sibilante, oclusiva, nasal/líquida).
  - **Funciona en cualquier entorno:** el alineador offline solo necesita Python y ffmpeg, sin red ni modelos. Whisper es una mejora opcional (`pip install ".[asr]"`). Para usarlo sin internet, pasa una carpeta de modelo local con `--model /ruta/faster-whisper-small`; si no está disponible, `--backend auto` vuelve al alineador offline automáticamente.
  - Precisión medida del alineador offline:
    - con la narración real del ejemplo PixelAI, comparado con Whisper `small`: error mediano de 60 ms en el inicio de cada palabra; el 74 % de las palabras queda a ≤100 ms y el 88 % a ≤200 ms;
    - con voz sintética (espeak-ng): error mediano de 40–70 ms.
- **Sentido según el guion** (`vectorframes.captions`):
  - detecta las palabras clave (marcas, números, finales de frase, `keywords=[...]`);
  - las agrupa en páginas de 1–3 palabras que cortan en las pausas;
  - muestra cada palabra clave sola como "hero word" (bloque de color, rebote, inclinación);
  - el resto sigue la voz en modo karaoke;
  - cada palabra aparece 60 ms antes de oírse.
  - Estilos: `bold_pop`, `clean` y `neon`.
- **Sincronizar visuales con la voz:** `find_phrase(palabras, "Con un solo comando")` devuelve el instante exacto, para colocar cortes y apariciones en la palabra que las nombra.
- **Capas globales:** `Composition.overlay(...)` para subtítulos o logos por encima de todas las escenas.

Ejemplo completo: `examples/pixelai/spot.py`, spot de 45 s con narración, 6 escenas y subtítulos `neon`.

## Efectos de sonido procedurales y diseño sonoro
- **Motor SFX** (`vectorframes.sfx`): versión en Python del núcleo DSP de SFX Studio.
  - Incluye osciladores PolyBLEP, ruido, FM, filtros, ADSR y curvas, LFO, saturación y bitcrush, chorus, delay, reverb procedural y el bus master.
  - Trae los **49 presets** del estudio: UI, transiciones, impactos, magia, recompensas, retro y multimedia.
  - Es determinista y verificado: los 49 presets coinciden muestra a muestra con el motor TypeScript original (diferencia < 2·10⁻⁵, el redondeo de float32).
  ```bash
  python -m vectorframes sfx list
  python -m vectorframes sfx render cinematic-hit --pitch -2 --seed 5 -o golpe.wav
  ```
- **Diseño sonoro** (`vectorframes.sound.SoundDesign`):
  - cada efecto se ata a una palabra (`find_phrase`) o a un corte;
  - `transition()`: el pico del whoosh cae justo en el corte;
  - `build_up()`: el riser termina justo en la revelación;
  - `ladder()`: recompensas que suben por la escala mayor (efecto "dopamina");
  - round-robin: los efectos repetidos nunca suenan idénticos;
  - paneo estéreo, fondo ambiental generado (`Ambience`) y ducking bajo la voz;
  - limitador y loudness final de -14 LUFS.
  - Ejemplo: `examples/pixelai/sonido.py`, con 37 efectos sincronizados con la narración, genera `mezcla.m4a`.

## Whisper sin conexión (portátil y agentes)
El modelo se guarda como archivo de la release `models-v1` de este repo, no dentro del código.
1. **Una sola vez, en GitHub:** pestaña *Actions* → *Publish models* → *Run workflow*. El workflow descarga
   el modelo oficial (versión fijada), comprueba sus huellas SHA-256 y crea la release.
2. **En cada máquina (portátil, servidor, agente):**
   ```bash
   pip install -e ".[asr,preview]"
   gh auth login                        # o exporta GITHUB_TOKEN (el repo es privado)
   python -m vectorframes models install   # descarga ~460 MB una vez y verifica las huellas
   python -m vectorframes models list
   ```
   A partir de ahí, `transcribe --backend faster-whisper` funciona sin internet. Por defecto el modelo se guarda
   en `~/.cache/vectorframes/models`; la variable `VECTORFRAMES_MODELS` cambia esa carpeta.

## Uso
```bash
pip install -e ".[preview,dev]"
python -m vectorframes preview examples/spot_demo.py -o build   # contact sheet PNG (Python)
python -m vectorframes build   examples/spot_demo.py -o build   # build/index.html (HyperFrames)
python -m vectorframes lint    examples/spot_demo.py -o build   # npx hyperframes lint
python -m vectorframes render  examples/spot_demo.py -o build   # build/video.mp4
```
El script tiene que definir una variable `composition` (`vectorframes.Composition`). `render` y `lint` necesitan Node ≥ 22;
la CLI ejecuta `npx hyperframes@0.10.58`.

## Verificación
- Tests: `pytest`, y `ruff check .` para el estilo.
- Ejemplo: `hyperframes lint` da 0 errores y 0 avisos. El render sale a 1080×1920, 30 fps y 6,0 s.
- Paridad: en 6 instantes, el error medio absoluto entre la vista previa en Python y el MP4 de HyperFrames
  está entre 0,009 y 0,011 (escala 0–1). La diferencia viene del antialiasing y de la compresión del vídeo.

## Pendiente (hoja de ruta)
Detección de beats musicales, motion paths, máscaras (track mattes), desenfoque de movimiento,
transiciones entre escenas, repetidores y time remap.
