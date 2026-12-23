# Creador de personajes (maniquí paramétrico)

Maniquí femenino adulto de malla cuadrada (simple o suavizada por subdivisión), con deslizadores al estilo Los Sims, para un juego de citas.

```bash
node build.js          # genera dist/index.html (abrir en el navegador)
node --test test/*.js  # pruebas de la malla
```

- `src/body.js`: geometría pura (sin dependencias). `Body.build(params)` devuelve cuerpo y planos de ojos y boca.
  `Body.morphKit()` devuelve la base neutra y las deformaciones (blendshapes).
- `src/app.js`, `src/app.html`: el editor.
- Los límites de los deslizadores mantienen proporciones de adulta. No ampliarlos hacia rasgos infantiles.

## Exportación

- **Personaje**: `personaje.glb`, `personaje.obj` (caras cuadradas), imágenes y `receta.json`.
- **Base ajustable**: `base_ajustable.glb` con blendshapes `<id>_mas` / `<id>_menos`, para mover los deslizadores en el juego.

## Pendiente

Sin esqueleto (rig), sin UV en el cuerpo, sin pelo ni ropa.
