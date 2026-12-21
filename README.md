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
Marcadores de beat del audio, motion paths, máscaras (track mattes), desenfoque de movimiento,
transiciones entre escenas, repetidores y time remap.
