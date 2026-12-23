// Maniquí femenino adulto paramétrico. Geometría pura, sin dependencias.
// Metros, Y arriba, +Z al frente, +X es la izquierda del personaje. Pose en T.
// Se construye media malla (x >= 0) y se refleja: la simetría es exacta.
(function (root) {
  'use strict';

  const S = (id, label, group, extra) => Object.assign({ id, label, group, min: -1, max: 1, def: 0 }, extra);
  // Los límites mantienen siempre proporciones de mujer adulta.
  const SLIDERS = [
    S('altura', 'Altura', 'Cuerpo', { min: 155, max: 185, def: 168, unit: 'cm' }),
    S('piernas', 'Largo de piernas', 'Cuerpo'),
    S('hombros', 'Ancho de hombros', 'Cuerpo'),
    S('cuelloLargo', 'Largo del cuello', 'Cuerpo'),
    S('cuelloAncho', 'Grosor del cuello', 'Cuerpo'),
    S('busto', 'Tamaño del busto', 'Torso'),
    S('bustoAltura', 'Altura del busto', 'Torso'),
    S('bustoSeparacion', 'Separación del busto', 'Torso'),
    S('torax', 'Caja torácica', 'Torso'),
    S('cintura', 'Cintura', 'Torso'),
    S('vientre', 'Vientre', 'Torso'),
    S('cadera', 'Ancho de cadera', 'Cadera y glúteos'),
    S('gluteos', 'Tamaño de glúteos', 'Cadera y glúteos'),
    S('gluteosProyeccion', 'Prominencia de nalgas', 'Cadera y glúteos'),
    S('gluteosAltura', 'Altura de glúteos', 'Cadera y glúteos'),
    S('muslos', 'Muslos', 'Piernas y pies'),
    S('pantorrillas', 'Pantorrillas', 'Piernas y pies'),
    S('pies', 'Tamaño de pies', 'Piernas y pies'),
    S('tacon', 'Pose de tacón', 'Piernas y pies', { min: 0, max: 1, def: 0.7 }),
    S('brazos', 'Grosor de brazos', 'Brazos y manos'),
    S('brazosLargo', 'Largo de brazos', 'Brazos y manos'),
    S('manos', 'Tamaño de manos', 'Brazos y manos'),
    S('cabeza', 'Tamaño de cabeza', 'Cara'),
    S('mandibula', 'Mandíbula', 'Cara'),
    S('menton', 'Mentón', 'Cara'),
    S('mejillas', 'Mejillas', 'Cara'),
    S('narizProyeccion', 'Punta de la nariz', 'Cara'),
    S('narizPuente', 'Puente de la nariz', 'Cara'),
    S('narizAncho', 'Ancho de la nariz', 'Cara'),
    S('narizAltura', 'Altura de la nariz', 'Cara'),
    S('ojosTamano', 'Tamaño de ojos', 'Ojos y boca'),
    S('ojosAltura', 'Altura de ojos', 'Ojos y boca'),
    S('bocaTamano', 'Tamaño de boca', 'Ojos y boca'),
    S('bocaAltura', 'Altura de boca', 'Ojos y boca'),
  ];
  const defaults = () => Object.fromEntries(SLIDERS.map(s => [s.id, s.def]));

  const RAD = Math.PI / 180;
  const lerp = (a, b, t) => a + (b - a) * t;
  const mix = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
  const gauss = (d, s) => Math.exp(-(d * d) / (s * s));

  function halfMesh(p) {
    const V = [], F = [], center = new Set();
    const v = (x, y, z, onCenter) => { V.push([x, y, z]); if (onCenter) center.add(V.length - 1); return V.length - 1; };
    const quad = (a, b, c, d) => F.push([a, b, c, d]);
    const strip = (a, b, closed, skip) => {
      const n = closed ? a.length : a.length - 1;
      for (let i = 0; i < n; i++) {
        if (skip && skip(i)) continue;
        const j = (i + 1) % a.length;
        quad(a[i], a[j], b[j], b[i]);
      }
    };
    // Tapa en rejilla de w x h caras para un anillo de 2(w+h) vértices (parche de Coons).
    const cap = (loop, w, h, bulge) => {
      const g = [];
      for (let j = 0; j <= h; j++) g.push(new Array(w + 1));
      let k = 0;
      for (let i = 0; i < w; i++) g[0][i] = loop[k++];
      for (let j = 0; j < h; j++) g[j][w] = loop[k++];
      for (let i = w; i > 0; i--) g[h][i] = loop[k++];
      for (let j = h; j > 0; j--) g[j][0] = loop[k++];
      for (let j = 1; j < h; j++) for (let i = 1; i < w; i++) {
        const s = i / w, t = j / h;
        const q = [0, 1, 2].map(c =>
          lerp(V[g[0][i]][c], V[g[h][i]][c], t) + lerp(V[g[j][0]][c], V[g[j][w]][c], s) -
          lerp(lerp(V[g[0][0]][c], V[g[0][w]][c], s), lerp(V[g[h][0]][c], V[g[h][w]][c], s), t) +
          bulge[c] * Math.sin(Math.PI * s) * Math.sin(Math.PI * t));
        g[j][i] = v(q[0], q[1], q[2]);
      }
      for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) quad(g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]);
    };

    /* ---------- torso ---------- */
    const legDY = p.piernas * 0.045;
    // [y, medio ancho, fondo delante, fondo detrás, centro z]
    const T = [
      [0.860, 0.161, 0.078, 0.104, -0.009],
      [0.905, 0.167, 0.082, 0.100, -0.008],
      [0.960, 0.163, 0.082, 0.096, -0.006],
      [1.015, 0.139, 0.076, 0.078, -0.004],
      [1.080, 0.105, 0.066, 0.061, 0.000],
      [1.135, 0.108, 0.070, 0.064, 0.000],
      [1.190, 0.122, 0.078, 0.070, -0.002],
      [1.235, 0.130, 0.083, 0.072, -0.004],
      [1.280, 0.136, 0.084, 0.072, -0.006],
      [1.330, 0.143, 0.078, 0.072, -0.010],
      [1.385, 0.148, 0.066, 0.068, -0.014],
      [1.430, 0.128, 0.050, 0.060, -0.018],
      [1.470, 0.051, 0.042, 0.050, -0.018],
    ];
    const hipW = [1, 1, 1, 0.75, 0.15], waistW = [0, 0, 0, 0.55, 1, 0.8, 0.3];
    const gY = 0.925 + p.gluteosAltura * 0.04;
    const bY = 1.245 + p.bustoAltura * 0.035;
    const bust = 0.047 + p.busto * 0.028;
    const torso = T.map((r, ri) => {
      let [y, w, front, back, cz] = r;
      w *= 1 + p.cadera * 0.17 * (hipW[ri] || 0);
      const wk = waistW[ri] || 0;
      w *= 1 + p.cintura * 0.22 * wk; front *= 1 + p.cintura * 0.14 * wk; back *= 1 + p.cintura * 0.14 * wk;
      const tk = [0, 0, 0, 0, 0, 0.5, 1, 1, 0.9, 0.7, 0.35][ri] || 0;
      w *= 1 + p.torax * 0.09 * tk; front *= 1 + p.torax * 0.08 * tk; back *= 1 + p.torax * 0.08 * tk;
      if (ri === 9) w *= 1 + p.hombros * 0.06;
      if (ri === 10 || ri === 11) w *= 1 + p.hombros * 0.15;
      if (ri === 12) w *= 1 + p.cuelloAncho * 0.16;
      const ring = [];
      for (let i = 0; i <= 8; i++) {
        const a = i * 22.5 * RAD, c = Math.cos(a);
        let x = Math.sin(a) * w;
        let z = cz + c * (c > 0 ? front : back);
        let yy = y + legDY;
        // busto: volumen centrado en las columnas 1-2, más lleno por debajo
        if (ri >= 5 && ri <= 10) {
          const cw = [0.06, 0.88, 1, 0.28, 0, 0, 0, 0, 0][i];
          const dy = y - bY, rw = gauss(dy, dy < 0 ? 0.048 + 0.008 * p.busto : 0.066);
          z += bust * cw * rw;
          if (i === 2 || i === 3) x += bust * 0.22 * rw;
          if (i === 1 || i === 2) { x += p.bustoSeparacion * 0.012 * rw; yy -= Math.max(0, p.busto) * 0.008 * rw * cw; }
        }
        // glúteos
        if (ri <= 4) {
          const cw = [0, 0, 0, 0, 0.12, 0.55, 1, 0.95, 0.28][i];
          const rw = gauss(y - gY, 0.072 + p.gluteos * 0.012);
          z -= (0.042 + p.gluteosProyeccion * 0.030 + p.gluteos * 0.012) * cw * rw;
          x *= 1 + p.gluteos * 0.07 * rw * (c < 0 ? 1 : 0);
        }
        // vientre
        if (ri >= 1 && ri <= 5) z += p.vientre * 0.032 * [1, 0.85, 0.45, 0, 0, 0, 0, 0, 0][i] * gauss(y - 1.02, 0.065);
        const mid = i === 0 || i === 8;
        ring.push(v(mid ? 0 : x, yy, z, mid));
      }
      return ring;
    });
    // hueco del brazo: columnas 3-5, filas 8-11 (contorno de 10 vértices)
    for (let ri = 0; ri < torso.length - 1; ri++)
      strip(torso[ri], torso[ri + 1], false, i => ri >= 8 && ri <= 10 && (i === 3 || i === 4));

    /* ---------- entrepierna y pierna ---------- */
    const bot = torso[0];
    const cr = [v(0, 0.842 + legDY, 0.035, true), v(0, 0.832 + legDY, -0.005, true), v(0, 0.842 + legDY, -0.052, true)];
    let prev = bot.concat([cr[2], cr[1], cr[0]]); // 12 vértices: 0 frente, 9-11 cara interna
    const footS = 1 + p.pies * 0.12, t = p.tacon;
    const thigh = 1 + p.muslos * 0.2, calf = 1 + p.pantorrillas * 0.2;
    const hx = 0.078 * (1 + p.cadera * 0.12) + Math.max(0, p.muslos) * 0.010;
    const ankleY = 0.072 + 0.062 * t;
    const legTop = 0.86 + legDY;
    const along = y => ankleY + (y - 0.085) * (legTop - ankleY) / (0.86 - 0.085);
    // [y de referencia, cx, cz, radio x, radio z, escala]
    const L = [
      [0.800, hx + 0.001, -0.006, 0.078, 0.084, thigh],
      [0.710, hx - 0.004, -0.004, 0.064, 0.070, thigh],
      [0.610, 0.070, -0.002, 0.050, 0.055, lerp(1, thigh, 0.7)],
      [0.530, 0.069, 0.000, 0.040, 0.043, lerp(1, thigh, 0.25)],
      [0.485, 0.069, 0.004, 0.037, 0.043, 1],
      [0.440, 0.069, 0.000, 0.035, 0.039, lerp(1, calf, 0.3)],
      [0.360, 0.071, -0.012, 0.043, 0.050, calf],
      [0.270, 0.071, -0.010, 0.034, 0.038, lerp(1, calf, 0.8)],
      [0.170, 0.071, -0.008, 0.024, 0.027, lerp(1, calf, 0.3)],
      [0.085, 0.071, -0.010, 0.022, 0.028, 1],
    ];
    const ring12 = (cx, cy, cz, rx, rz, alpha) => {
      const s = Math.sin(alpha), c = Math.cos(alpha), out = [];
      for (let k = 0; k < 12; k++) {
        const a = (k * 30 - (k === 0 ? 0 : 30)) * RAD;
        const th = k === 0 ? -30 * RAD : a;
        const u = Math.cos(th) * rz;
        out.push(v(cx + Math.sin(th) * rx, cy + u * s, cz + u * c));
      }
      return out;
    };
    for (const [y, cx, cz, rx, rz, k] of L) {
      const next = ring12(cx, along(y), cz, rx * k, rz * k, 0);
      // el glúteo continúa en la parte alta del muslo, sin escalón
      const under = (y === 0.800 ? 0.14 : 0) * (0.042 + p.gluteosProyeccion * 0.030 + p.gluteos * 0.012);
      [0, 0, 0, 0, 0, 0.35, 0.8, 1, 0.75, 0.3, 0, 0].forEach((w, i) => { V[next[i]][2] -= under * w; });
      strip(prev, next, true); prev = next;
    }
    // pie: interpola entre apoyo plano y tacón. [y, z, rx, rz, inclinación]
    const flat = [[0.040, -0.012, 0.028, 0.040, 40], [0.033, 0.040, 0.036, 0.033, 88], [0.019, 0.100, 0.042, 0.019, 90], [0.012, 0.150, 0.036, 0.012, 90]];
    const heel = [[0.108, -0.004, 0.024, 0.031, 25], [0.064, 0.030, 0.029, 0.026, 45], [0.022, 0.066, 0.038, 0.018, 62], [0.011, 0.118, 0.033, 0.011, 90]];
    for (let i = 0; i < 4; i++) {
      const [y, z, rx, rz, deg] = mix(flat[i], heel[i], t);
      // el pie escala alrededor del tobillo
      const next = ring12(0.071, ankleY + (y - ankleY) * footS, -0.010 + (z + 0.010) * footS, rx * footS, rz * footS, deg * RAD);
      strip(prev, next, true); prev = next;
    }
    cap(prev, 3, 3, [0, -0.003 * t, 0.006]);

    /* ---------- brazo y mano ---------- */
    const hole = [
      torso[8][3], torso[8][4], torso[8][5], torso[9][5], torso[10][5],
      torso[11][5], torso[11][4], torso[11][3], torso[10][3], torso[9][3],
    ];
    const sx = 0.150 * (1 + p.hombros * 0.15);
    const ay = 1.372 + legDY, az = -0.016;
    const reach = 1 + p.brazosLargo * 0.09;
    const arm = 1 + p.brazos * 0.22;
    const A = [ // [distancia desde el hombro, radio, caída y, escala]
      [0.022, 0.043, 0.004, lerp(1, arm, 0.6)],
      [0.065, 0.034, 0.002, arm],
      [0.150, 0.028, 0.000, arm],
      [0.245, 0.021, 0.000, lerp(1, arm, 0.5)],
      [0.272, 0.022, 0.000, lerp(1, arm, 0.4)],
      [0.300, 0.023, 0.000, lerp(1, arm, 0.5)],
      [0.375, 0.022, 0.000, lerp(1, arm, 0.8)],
      [0.495, 0.0135, 0.000, lerp(1, arm, 0.3)],
    ];
    prev = hole;
    for (const [d, r, dy, k] of A) {
      const next = [];
      for (let i = 0; i < 10; i++) {
        const a = (-54 - 36 * i) * RAD;
        next.push(v(sx + d * reach, ay + dy + Math.sin(a) * r * k, az + Math.cos(a) * r * k));
      }
      strip(prev, next, true); prev = next;
    }
    const hand = 1 + p.manos * 0.14;
    const wx = sx + 0.495 * reach;
    const H = (dx, y, z) => v(wx + dx * hand, ay + y * hand, az + z * hand);
    const zs = [0.026, 0.013, 0, -0.013, -0.026];
    const palm = (dx, wide, th, arch) => {
      const r = [];
      for (let i = 0; i < 5; i++) r.push(H(dx + arch[i], -th, zs[i] * wide));
      for (let i = 4; i >= 0; i--) r.push(H(dx + arch[i], th, zs[i] * wide));
      return r;
    };
    const mid = palm(0.035, 1.22, 0.0095, [0, 0, 0, 0, 0]);
    const knu = palm(0.078, 1.3, 0.008, [0, 0.003, 0.004, 0, -0.008]);
    strip(prev, mid, true, i => i === 9); // cara frontal libre: de ahí nace el pulgar
    strip(mid, knu, true);
    const digit = (base, dir, len, shrink) => {
      const c = [0, 1, 2].map(k => base.reduce((s, i) => s + V[i][k], 0) / 4);
      let last = base;
      for (const [f, s] of [[0.12, 0.78], [0.55, 0.66], [1, 0.45]]) {
        const next = base.map(i => v(...[0, 1, 2].map(k => c[k] + (V[i][k] - c[k]) * s * shrink + dir[k] * len * f * hand)));
        strip(last, next, true); last = next;
      }
      quad(last[0], last[1], last[2], last[3]);
    };
    const lens = [0.062, 0.072, 0.066, 0.050], fan = [0.09, 0.02, -0.05, -0.16];
    for (let i = 0; i < 4; i++) {
      const n = Math.hypot(1, fan[i]);
      digit([knu[i], knu[i + 1], knu[8 - i], knu[9 - i]], [1 / n, 0, fan[i] / n], lens[i], 1);
    }
    digit([prev[0], mid[0], mid[9], prev[9]], [0.7, -0.12, 0.7], 0.056, 0.7);

    /* ---------- cuello y cabeza ---------- */
    const neckBase = torso[12];
    const neckLen = 0.058 + p.cuelloLargo * 0.022;
    const nk = 1 + p.cuelloAncho * 0.16;
    const y0 = 1.468 + legDY;
    const angles = [0, 13, 34, 60, 88, 114, 138, 160, 180];
    let last = neckBase;
    for (const [f, w, fr, bk, cz] of [[0.28, 0.038, 0.036, 0.044, -0.015], [0.66, 0.034, 0.032, 0.039, -0.011], [1, 0.035, 0.033, 0.040, -0.008]]) {
      const ring = angles.map((deg, i) => {
        const a = lerp(i * 22.5, deg, f) * RAD, c = Math.cos(a), mid = i === 0 || i === 8;
        return v(mid ? 0 : Math.sin(a) * w * nk, y0 + neckLen * f, cz + c * (c > 0 ? fr : bk) * nk, mid);
      });
      strip(last, ring, false); last = ring;
    }
    // [altura sobre el mentón, medio ancho, delante, detrás]
    const HR = [
      [0.000, 0.022, 0.066, 0.030], // 0 mentón
      [0.020, 0.044, 0.068, 0.048], // 1 bajo la boca
      [0.040, 0.057, 0.069, 0.065], // 2 boca
      [0.057, 0.064, 0.070, 0.079], // 3 base de la nariz
      [0.070, 0.069, 0.070, 0.087], // 4 punta
      [0.089, 0.073, 0.068, 0.093], // 5 puente
      [0.108, 0.075, 0.066, 0.096], // 6 ojos
      [0.128, 0.076, 0.070, 0.096], // 7 cejas
      [0.156, 0.074, 0.067, 0.092], // 8 frente
      [0.182, 0.064, 0.054, 0.078], // 9
      [0.199, 0.045, 0.036, 0.056], // 10
    ];
    const hs = 1 + p.cabeza * 0.075;
    const hy = y0 + neckLen + 0.004;
    const hz = -0.008;
    const head = HR.map(([y, w, fr, bk], ri) => {
      w *= 1 + p.mandibula * 0.20 * ([0.6, 1, 0.9, 0.5][ri] || 0);
      w *= 1 + p.mejillas * 0.11 * ([0, 0, 0.5, 1, 1, 0.6][ri] || 0);
      const ny = ri >= 3 && ri <= 4 ? p.narizAltura * 0.006 : 0;
      return angles.map((deg, i) => {
        const a = deg * RAD, c = Math.cos(a), mid = i === 0 || i === 8;
        let x = Math.sin(a) * w, z = c * (c > 0 ? fr : bk), yy = y + ny;
        if (ri === 0 && i <= 2) { z += p.menton * 0.011; yy -= p.menton * 0.009; }
        if (ri === 1 && i <= 1) z += p.menton * 0.005;
        if (i === 2 && (ri === 3 || ri === 4)) z += p.mejillas * 0.006;
        if (i === 0) {
          if (ri === 4) z += 0.016 + p.narizProyeccion * 0.011;
          if (ri === 5) z += 0.009 + p.narizPuente * 0.007 + p.narizProyeccion * 0.003;
          if (ri === 6) z += 0.002 + p.narizPuente * 0.006;
          if (ri === 3) z += 0.003 + p.narizProyeccion * 0.003;
        }
        if (i === 1 && ri >= 3 && ri <= 6) {
          x *= 1 + p.narizAncho * 0.38 * [0.9, 1, 0.55, 0.3][ri - 3];
          if (ri === 4) z += 0.003 + p.narizProyeccion * 0.003;
          if (ri === 6) z -= 0.004; // cuenca del ojo
        }
        if (i === 2 && ri === 6) z -= 0.004;
        return v(mid ? 0 : x * hs, hy + yy * hs, hz + z * hs, mid);
      });
    });
    strip(last, head[0], false);
    for (let ri = 0; ri < head.length - 1; ri++) strip(head[ri], head[ri + 1], false);
    // coronilla: media rejilla 2 x 4
    const rim = head[head.length - 1];
    const g = [];
    for (let u = 0; u <= 2; u++) g.push(new Array(5));
    [[0, 0], [1, 0], [2, 0], [2, 1], [2, 2], [2, 3], [2, 4], [1, 4], [0, 4]].forEach(([u, w], i) => { g[u][w] = rim[i]; });
    const front = V[rim[0]][2], back = V[rim[8]][2], wide = V[rim[4]][0], ry = V[rim[0]][1];
    for (let u = 0; u < 2; u++) for (let w = 1; w < 4; w++) {
      const a = u / 2, b = 1 - w / 2;
      const x = a * Math.sqrt(1 - b * b / 2), zz = b * Math.sqrt(1 - a * a / 2);
      g[u][w] = v(u === 0 ? 0 : x * wide, ry + 0.017 * hs * Math.max(0, 1 - x * x - zz * zz), lerp(back, front, (zz + 1) / 2), u === 0);
    }
    for (let u = 0; u < 2; u++) for (let w = 0; w < 4; w++) quad(g[u][w], g[u + 1][w], g[u + 1][w + 1], g[u][w + 1]);

    return { V, F, center, face: { y: hy, z: hz, s: hs }, topY: ry + 0.017 * hs };
  }

  // Refleja la media malla y orienta todas las caras hacia fuera.
  function mirror(h) {
    const positions = h.V.map(p => p.slice());
    const other = h.V.map((p, i) => {
      if (h.center.has(i)) return i;
      positions.push([-p[0], p[1], p[2]]); return positions.length - 1;
    });
    const quads = h.F.map(f => f.slice()).concat(h.F.map(f => [f[3], f[2], f[1], f[0]].map(i => other[i])));
    return { positions, quads };
  }

  let orientation = null; // la topología no cambia: se calcula una vez
  function orient(m) {
    if (!orientation) {
      const edges = new Map();
      const key = (a, b) => (a < b ? a + '_' + b : b + '_' + a);
      m.quads.forEach((q, f) => q.forEach((a, i) => {
        const k = key(a, q[(i + 1) % 4]);
        if (!edges.has(k)) edges.set(k, []);
        edges.get(k).push(f);
      }));
      const flip = new Array(m.quads.length).fill(null);
      const dirOf = (f, a, b) => {
        const q = m.quads[f], i = q.indexOf(a);
        return (q[(i + 1) % 4] === b) !== flip[f];
      };
      flip[0] = false;
      const stack = [0];
      while (stack.length) {
        const f = stack.pop(), q = m.quads[f];
        for (let i = 0; i < 4; i++) {
          const a = q[i], b = q[(i + 1) % 4];
          for (const g of edges.get(key(a, b))) {
            if (g === f || flip[g] !== null) continue;
            flip[g] = false;
            if (dirOf(g, a, b) === dirOf(f, a, b)) flip[g] = true;
            stack.push(g);
          }
        }
      }
      let vol = 0;
      m.quads.forEach((q0, f) => {
        const q = flip[f] ? q0.slice().reverse() : q0;
        for (const [a, b, c] of [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]) {
          const A = m.positions[a], B = m.positions[b], C = m.positions[c];
          vol += A[0] * (B[1] * C[2] - B[2] * C[1]) - A[1] * (B[0] * C[2] - B[2] * C[0]) + A[2] * (B[0] * C[1] - B[1] * C[0]);
        }
      });
      orientation = vol < 0 ? flip.map(x => !x) : flip;
    }
    m.quads = m.quads.map((q, f) => (orientation[f] ? q.slice().reverse() : q));
    return m;
  }

  // z de la superficie más adelantada en (x, y), o null. Rayo paralelo a Z.
  function surfaceZ(m, x, y, faces) {
    let best = null;
    const P = m.positions;
    for (const q of faces || m.quads) {
      for (let t = 0; t < 2; t++) {
        const A = P[q[0]], B = P[q[t + 1]], C = P[q[t + 2]];
        const d = (B[1] - C[1]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[1] - C[1]);
        if (Math.abs(d) < 1e-12) continue;
        const u = ((B[1] - C[1]) * (x - C[0]) + (C[0] - B[0]) * (y - C[1])) / d;
        const v = ((C[1] - A[1]) * (x - C[0]) + (A[0] - C[0]) * (y - C[1])) / d;
        if (u < -1e-9 || v < -1e-9 || u + v > 1 + 1e-9) continue;
        const z = u * A[2] + v * B[2] + (1 - u - v) * C[2];
        if (best === null || z > best) best = z;
      }
    }
    return best;
  }

  // Plano curvado que se amolda a la cara.
  function facePlane(m, faces, cy, w, h, nx, ny) {
    const positions = [], uvs = [], quads = [];
    for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) {
      const u = i / nx, v = j / ny, x = (u - 0.5) * w, y = cy + (v - 0.5) * h;
      // máximo en una pequeña vecindad: ninguna arista de la cara atraviesa el plano
      let z = null;
      for (const dx of [-0.5, 0, 0.5]) for (const dy of [-0.5, 0, 0.5]) {
        const s = surfaceZ(m, x + dx * w / nx, y + dy * h / ny, faces);
        if (s !== null && (z === null || s > z)) z = s;
      }
      positions.push([x, y, (z === null ? 0 : z) + 0.0018]);
      uvs.push([u, v]);
    }
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
      const a = j * (nx + 1) + i;
      quads.push([a, a + 1, a + nx + 2, a + nx + 1]);
    }
    return { positions, uvs, quads };
  }

  function build(params) {
    const p = Object.assign(defaults(), params);
    for (const s of SLIDERS) p[s.id] = Math.min(s.max, Math.max(s.min, +p[s.id]));
    const h = halfMesh(p);
    const m = orient(mirror(h));
    const f = h.face;
    const headFaces = m.quads.filter(q => q.every(i => m.positions[i][1] >= f.y - 1e-6));
    const eyeS = (1 + p.ojosTamano * 0.2) * f.s, mouthS = (1 + p.bocaTamano * 0.25) * f.s;
    m.planes = {
      ojos: facePlane(m, headFaces, f.y + (0.107 + p.ojosAltura * 0.008) * f.s, 0.114 * eyeS, 0.038 * eyeS, 24, 8),
      boca: facePlane(m, headFaces, f.y + (0.038 + p.bocaAltura * 0.007) * f.s, 0.052 * mouthS, 0.026 * mouthS, 12, 6),
    };
    // suelo en y = 0 y altura exacta en cm
    const minY = Math.min(...m.positions.map(q => q[1]));
    const k = (p.altura / 100) / (h.topY - minY);
    for (const list of [m.positions, m.planes.ojos.positions, m.planes.boca.positions])
      for (const q of list) { q[0] *= k; q[1] = (q[1] - minY) * k; q[2] *= k; }
    return m;
  }

  // Para el juego: un cuerpo neutro y una deformación por extremo de cada deslizador.
  // La altura no es una deformación: es una escala uniforme (altura / kit.altura).
  function morphKit() {
    const def = defaults(), base = build(def);
    const delta = (a, b) => a.map((q, i) => [q[0] - b[i][0], q[1] - b[i][1], q[2] - b[i][2]]);
    const targets = [];
    for (const s of SLIDERS) {
      if (s.id === 'altura') continue;
      for (const [end, suffix] of [[s.max, 'mas'], [s.min, 'menos']]) {
        if (end === s.def) continue;
        const m = build({ [s.id]: end });
        targets.push({
          name: s.id + '_' + suffix, id: s.id, end, def: s.def,
          cuerpo: delta(m.positions, base.positions),
          ojos: delta(m.planes.ojos.positions, base.planes.ojos.positions),
          boca: delta(m.planes.boca.positions, base.planes.boca.positions),
        });
      }
    }
    const weights = p => targets.map(t => Math.max(0, Math.min(1, (p[t.id] - t.def) / (t.end - t.def))));
    return { base, targets, weights, altura: def.altura };
  }

  function toOBJ(m, mtl) {
    const out = ['# Maniquí paramétrico', mtl ? 'mtllib ' + mtl : ''];
    const n = v => +v.toFixed(6);
    let vo = 1, to = 1;
    out.push('o cuerpo');
    for (const p of m.positions) out.push(`v ${n(p[0])} ${n(p[1])} ${n(p[2])}`);
    for (const q of m.quads) out.push('f ' + q.map(i => i + vo).join(' '));
    vo += m.positions.length;
    for (const name of ['ojos', 'boca']) {
      const pl = m.planes[name];
      out.push('o ' + name);
      for (const p of pl.positions) out.push(`v ${n(p[0])} ${n(p[1])} ${n(p[2])}`);
      for (const t of pl.uvs) out.push(`vt ${n(t[0])} ${n(t[1])}`);
      for (const q of pl.quads) out.push('f ' + q.map(i => `${i + vo}/${i + to}`).join(' '));
      vo += pl.positions.length; to += pl.uvs.length;
    }
    return out.filter(Boolean).join('\n') + '\n';
  }

  const api = { SLIDERS, defaults, build, toOBJ, surfaceZ, morphKit };
  if (typeof module !== 'undefined') module.exports = api; else root.Body = api;
})(this);
