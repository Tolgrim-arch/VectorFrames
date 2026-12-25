const test = require('node:test');
const assert = require('node:assert');
const B = require('../src/body.js');

const at = over => B.build(Object.assign(B.defaults(), over));

function edgeUse(quads) {
  const m = new Map();
  for (const q of quads) for (let i = 0; i < 4; i++) {
    const a = q[i], b = q[(i + 1) % 4];
    const k = a < b ? a + '_' + b : b + '_' + a;
    const e = m.get(k) || { n: 0, dir: 0 };
    e.n++; e.dir += a < b ? 1 : -1; m.set(k, e);
  }
  return m;
}
function volume(m) {
  let v = 0; const P = m.positions;
  for (const q of m.quads) for (const [a, b, c] of [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]) {
    const [ax, ay, az] = P[a], [bx, by, bz] = P[b], [cx, cy, cz] = P[c];
    v += ax * (by * cz - bz * cy) - ay * (bx * cz - bz * cx) + az * (bx * cy - by * cx);
  }
  return v / 6;
}

test('el cuerpo es una malla cerrada de caras cuadradas, orientada hacia fuera', () => {
  const m = at({});
  for (const q of m.quads) assert.strictEqual(new Set(q).size, 4);
  for (const [k, e] of edgeUse(m.quads)) {
    assert.strictEqual(e.n, 2, 'arista abierta ' + k);
    assert.strictEqual(e.dir, 0, 'orientación incoherente ' + k);
  }
  assert.ok(volume(m) > 0.02 && volume(m) < 0.12, 'volumen ' + volume(m));
  const simple = B.build({}, 0).quads.length;
  assert.ok(simple > 500 && simple < 2000, 'caras ' + simple);
  assert.strictEqual(B.build({}, 1).quads.length, simple * 4);
  assert.strictEqual(m.quads.length, simple * 16);
});

test('es simétrica y los pies tocan el suelo', () => {
  const m = at({});
  const key = p => p.map(v => (Math.round(v * 1e5) || 0)).join(',');
  const set = new Set(m.positions.map(key));
  for (const [x, y, z] of m.positions) assert.ok(set.has(key([-x, y, z])));
  assert.ok(Math.abs(Math.min(...m.positions.map(p => p[1]))) < 1e-9);
});

test('la altura pedida en cm es la altura real', () => {
  for (const altura of [155, 168, 185]) {
    const top = Math.max(...at({ altura }).positions.map(p => p[1]));
    assert.ok(Math.abs(top * 100 - altura) < 0.6, altura + ' -> ' + top * 100);
  }
});

test('cada deslizador cambia el modelo sin cambiar la topología', () => {
  const base = at({});
  for (const s of B.SLIDERS) {
    for (const v of [s.min, s.max]) {
      const m = at({ [s.id]: v });
      assert.deepStrictEqual(m.quads, base.quads);
      assert.ok(m.positions.every(p => p.every(Number.isFinite)));
      if (v === s.def) continue;
      const all = x => [...x.positions, ...x.planes.ojos.positions, ...x.planes.boca.positions];
      const a = all(m), b = all(base);
      assert.ok(a.some((p, i) => Math.hypot(p[0] - b[i][0], p[1] - b[i][1], p[2] - b[i][2]) > 0.001), s.id + ' no cambia nada');
    }
  }
});

test('los extremos y las combinaciones aleatorias siguen siendo sólidos válidos', () => {
  let seed = 7; const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647;
  for (let n = 0; n < 40; n++) {
    const p = B.defaults();
    for (const s of B.SLIDERS) p[s.id] = n === 0 ? s.min : n === 1 ? s.max : s.min + rnd() * (s.max - s.min);
    const m = B.build(p);
    assert.ok(volume(m) > 0.02);
  }
});

test('ojos y boca son planos con UV completas, delante de la cara', () => {
  for (const over of [{}, { cabeza: 1, narizProyeccion: 1, menton: 1 }, { cabeza: -1, mejillas: 1 }]) {
    const m = at(over);
    for (const pl of [m.planes.ojos, m.planes.boca]) {
      const us = pl.uvs.map(u => u[0]), vs = pl.uvs.map(u => u[1]);
      assert.deepStrictEqual([Math.min(...us), Math.max(...us), Math.min(...vs), Math.max(...vs)], [0, 1, 0, 1]);
      for (const p of pl.positions) {
        const z = B.surfaceZ(m, p[0], p[1]);
        assert.ok(z !== null && p[2] > z, 'plano hundido en la cara');
      }
    }
  }
});

test('el OBJ conserva las caras cuadradas y los tres objetos', () => {
  const obj = B.toOBJ(at({}));
  const faces = obj.split('\n').filter(l => l.startsWith('f '));
  assert.ok(faces.every(l => l.trim().split(' ').length === 5));
  for (const n of ['o cuerpo', 'o ojos', 'o boca']) assert.ok(obj.includes(n));
});

// Recorre la superficie en cortes horizontales: bajo el glúteo no puede haber muescas.
function backProfile(m, ys) {
  return ys.map(y => {
    let min = 0;
    for (const q of m.quads) for (let i = 0; i < 4; i++) {
      const a = m.positions[q[i]], b = m.positions[q[(i + 1) % 4]];
      if ((a[1] - y) * (b[1] - y) > 0 || a[1] === b[1] || Math.abs(a[0]) > 0.3) continue;
      const t = (y - a[1]) / (b[1] - a[1]);
      min = Math.min(min, a[2] + (b[2] - a[2]) * t);
    }
    return -min;
  });
}
test('el perfil de glúteo a muslo no tiene muescas', () => {
  const curvy = { cadera: 1, gluteos: 1, gluteosProyeccion: 1, muslos: 1 };
  for (const over of [{}, curvy, { muslos: 1, gluteos: -1, gluteosProyeccion: -1 }, { muslos: -1, gluteos: 1, gluteosProyeccion: 1 }]) {
    const m = at(over), h = Math.max(...m.positions.map(p => p[1]));
    const d = backProfile(m, Array.from({ length: 40 }, (_, i) => h * (0.62 - i * 0.0056)));
    const peak = d.indexOf(Math.max(...d));
    let notch = 0, low = d[peak];
    for (const v of d.slice(peak)) { low = Math.min(low, v); notch = Math.max(notch, v - low); }
    assert.ok(notch < 0.006, JSON.stringify(over) + ' muesca de ' + (notch * 1000).toFixed(1) + ' mm');
  }
});

test('base + blendshapes reproduce al personaje (error medio < 2 mm)', () => {
  const kits = [0.75, 0.2].map(pose => ({ pose, kit: B.morphKit(1, pose) }));
  let seed = 11; const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647;
  let worstMean = 0, worstMax = 0;
  for (let n = 0; n < 20; n++) {
    const p = B.defaults();
    for (const s of B.SLIDERS) p[s.id] = s.min + rnd() * (s.max - s.min);
    const { pose, kit } = kits[n % 2];
    p.poseBrazos = pose;
    const real = B.build(p, 1), w = kit.weights(p), scale = p.altura / kit.altura;
    let sum = 0, max = 0;
    real.positions.forEach((q, i) => {
      const got = [0, 1, 2].map(c => (kit.base.positions[i][c] + kit.targets.reduce((a, t, k) => a + w[k] * t.cuerpo[i][c], 0)) * scale);
      const e = Math.hypot(got[0] - q[0], got[1] - q[1], got[2] - q[2]);
      sum += e; max = Math.max(max, e);
    });
    worstMean = Math.max(worstMean, sum / real.positions.length); worstMax = Math.max(worstMax, max);
  }
  console.log(`blendshapes: peor error medio ${(worstMean * 1000).toFixed(1)} mm, máximo ${(worstMax * 1000).toFixed(1)} mm`);
  assert.ok(worstMean < 0.002);
});

test('los tres niveles de detalle son mallas cerradas', () => {
  for (const d of [0, 1, 2]) {
    const m = B.build({}, d);
    for (const [k, e] of edgeUse(m.quads)) { assert.strictEqual(e.n, 2, k); assert.strictEqual(e.dir, 0, k); }
    assert.ok(volume(m) > 0.02);
  }
});

// Ángulo entre caras vecinas: un pico o un pliegue se delata con un quiebre brusco.
function worstKink(m, inside) {
  const P = m.positions, normal = q => {
    const [a, b, c, d] = q.map(i => P[i]), u = c.map((v, k) => v - a[k]), w = d.map((v, k) => v - b[k]);
    const n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], l = Math.hypot(...n) || 1;
    return n.map(v => v / l);
  };
  const seen = new Map(); let worst = 0;
  m.quads.forEach(q => {
    if (!q.every(i => inside(P[i]))) return;
    const n = normal(q);
    for (let i = 0; i < 4; i++) {
      const k = [q[i], q[(i + 1) % 4]].sort((a, b) => a - b).join('_');
      if (seen.has(k)) worst = Math.max(worst, Math.acos(Math.min(1, n.reduce((s, v, c) => s + v * seen.get(k)[c], 0))) * 180 / Math.PI);
      else seen.set(k, n);
    }
  });
  return worst;
}
test('busto y glúteos son redondos: sin picos ni pliegues bruscos', () => {
  const big = { busto: 1, bustoProyeccion: 1, gluteos: 1, gluteosProyeccion: 1 };
  for (const over of [{}, big, { busto: -1, gluteos: -1 }]) {
    const m = at(over), h = Math.max(...m.positions.map(p => p[1]));
    const chest = worstKink(m, p => p[2] > 0.04 && Math.abs(p[0]) > 0.025 && Math.abs(p[0]) < 0.14 && p[1] > h * 0.70 && p[1] < h * 0.80);
    const back = worstKink(m, p => p[2] < -0.04 && Math.abs(p[0]) > 0.03 && Math.abs(p[0]) < 0.17 && p[1] > h * 0.53 && p[1] < h * 0.66);
    console.log(`quiebre máximo ${JSON.stringify(over)}: busto ${chest.toFixed(0)}°, glúteos ${back.toFixed(0)}°`);
    assert.ok(chest < 30 && back < 30);
  }
});
test('el pulgar tiene grosor de dedo', () => {
  const m = B.build({ poseBrazos: 0 }, 2), xm = Math.max(...m.positions.map(p => p[0]));
  const hand = m.positions.filter(p => p[0] > xm - 0.13), zm = Math.max(...hand.map(p => p[2]));
  const tip = hand.filter(p => p[2] > zm - 0.016), ys = tip.map(p => p[1]);
  const thick = Math.max(...ys) - Math.min(...ys);
  assert.ok(thick > 0.013, 'grosor ' + (thick * 1000).toFixed(1) + ' mm');
});

// Cortes horizontales del lado izquierdo: hueco entre piernas y ancho total.
function slice(m, y) {
  const xs = [];
  for (const q of m.quads) for (let i = 0; i < 4; i++) {
    const a = m.positions[q[i]], b = m.positions[q[(i + 1) % 4]];
    if ((a[1] - y) * (b[1] - y) > 0 || a[1] === b[1] || a[0] < 0 || b[0] < 0 || a[0] > 0.3) continue;
    xs.push(a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]));
  }
  return { gap: 2 * Math.min(...xs), width: 2 * Math.max(...xs) };
}
test('piernas de mujer: muslos casi juntos, cadera más ancha en el muslo alto y sin cruces', () => {
  const m = at({}), h = Math.max(...m.positions.map(p => p[1]));
  for (const f of [0.48, 0.43]) assert.ok(slice(m, h * f).gap < 0.025, 'muslos separados ' + slice(m, h * f).gap);
  assert.ok(slice(m, h * 0.31).gap < 0.05, 'rodillas separadas');
  assert.ok(slice(m, h * 0.52).width > slice(m, h * 0.69).width * 1.45, 'cadera frente a cintura');
  for (const over of [{ muslos: 1, pantorrillas: 1, rodillas: 1, separacionPiernas: -1, cadera: -1 }, {}]) {
    const c = at(over), H = Math.max(...c.positions.map(p => p[1]));
    for (let f = 0.04; f < 0.46; f += 0.02) assert.ok(slice(c, H * f).gap > 0, 'piernas cruzadas a ' + f.toFixed(2));
  }
  assert.ok(slice(at({ separacionPiernas: 1 }), h * 0.43).gap > 0.02, 'el deslizador debe separar');
});
