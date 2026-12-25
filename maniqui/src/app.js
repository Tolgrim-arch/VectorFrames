(function () {
  'use strict';
  const $ = id => document.getElementById(id);
  const el = (tag, attrs, ...kids) => {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) k === 'text' ? (e.textContent = v) : e.setAttribute(k, v);
    e.append(...kids);
    return e;
  };

  const PRESETS = {
    'Figura base': {},
    'Reloj de arena': { busto: 0.55, bustoProyeccion: 0.3, cintura: -0.45, cadera: 0.55, gluteos: 0.65, gluteosProyeccion: 0.45, muslos: 0.55, pantorrillas: 0.15, hombros: -0.2, pies: -0.2 },
    'Natural': { altura: 166, busto: -0.45, cintura: 0.15, cadera: 0.05, gluteos: -0.15, gluteosProyeccion: -0.1, muslos: 0.1, hombros: -0.1, vientre: 0.15, tacon: 0 },
    'Atlética': { altura: 172, hombros: 0.55, torax: 0.3, cintura: -0.1, vientre: -0.5, busto: -0.3, gluteos: 0.3, muslos: 0.35, pantorrillas: 0.45, brazos: 0.4, cuelloAncho: 0.2, mandibula: 0.3 },
    'Curvilínea': { altura: 165, busto: 0.6, cintura: -0.2, cadera: 0.65, gluteos: 0.75, gluteosProyeccion: 0.6, muslos: 0.6, mejillas: 0.35, brazos: 0.15 },
    'Esbelta': { altura: 175, piernas: 0.4, cuelloLargo: 0.4, cintura: -0.1, cadera: -0.45, busto: -0.45, muslos: -0.5, brazos: -0.4, gluteos: -0.35, menton: 0.2 },
    'Menuda': { altura: 156, hombros: -0.45, busto: -0.2, cadera: -0.1, manos: -0.4, pies: -0.5, cabeza: 0.15, narizProyeccion: -0.3, mejillas: 0.3 },
    'Pasarela': { altura: 183, piernas: 0.9, cuelloLargo: 0.6, hombros: 0.25, cintura: -0.5, muslos: -0.3, tacon: 1, narizPuente: 0.4, mandibula: 0.25 },
  };
  const TONOS = [['Arcilla', '#d8dadd'], ['Porcelana', '#f2d3c2'], ['Durazno', '#e3ae8f'], ['Canela', '#c58b66'], ['Caramelo', '#9c6644'], ['Ébano', '#5f3d2c']];

  /* ---------- imágenes por defecto de ojos y boca ---------- */
  function lienzo(w, h, draw) { const c = el('canvas', { width: w, height: h }); draw(c.getContext('2d')); return c; }
  const ojo = (g, x, iris, tipo) => {
    g.save(); g.translate(x, 96);
    g.lineCap = 'round'; g.strokeStyle = '#2a1a17';
    if (tipo === 'cerrado') {
      g.lineWidth = 11; g.beginPath(); g.arc(0, -30, 70, 0.22 * Math.PI, 0.78 * Math.PI); g.stroke();
    } else {
      const hy = tipo === 'rasgado' ? 30 : 46;
      const forma = () => { g.beginPath(); g.moveTo(-68, 6); g.quadraticCurveTo(0, -hy * 1.5, 68, -8); g.quadraticCurveTo(0, hy * 1.2, -68, 6); g.closePath(); };
      forma(); g.fillStyle = '#fbf7f2'; g.fill();
      g.save(); g.clip();
      g.fillStyle = iris; g.beginPath(); g.arc(0, -4, 31, 0, 7); g.fill();
      g.fillStyle = '#190f10'; g.beginPath(); g.arc(0, -4, 14, 0, 7); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.arc(11, -15, 8, 0, 7); g.fill();
      g.restore();
      g.lineWidth = 9; g.beginPath(); g.moveTo(-70, 6); g.quadraticCurveTo(0, -hy * 1.5, 70, -9); g.stroke();
    }
    g.lineWidth = 8; g.beginPath(); g.moveTo(-58, -58); g.quadraticCurveTo(0, -84, 62, -64); g.stroke();
    g.restore();
  };
  const ojos = (iris, tipo) => lienzo(512, 170, g => {
    ojo(g, 120, iris, tipo);
    g.translate(512, 0); g.scale(-1, 1); ojo(g, 120, iris, tipo);
  });
  const boca = tipo => lienzo(256, 128, g => {
    g.lineCap = 'round'; g.strokeStyle = '#7d2f38'; g.fillStyle = '#b9525c';
    if (tipo === 'abierta') {
      g.beginPath(); g.moveTo(30, 52); g.quadraticCurveTo(128, 20, 226, 52); g.quadraticCurveTo(128, 140, 30, 52); g.fill();
      g.fillStyle = '#4b151d'; g.beginPath(); g.moveTo(52, 58); g.quadraticCurveTo(128, 50, 204, 58); g.quadraticCurveTo(128, 106, 52, 58); g.fill();
    } else {
      const s = tipo === 'sonrisa' ? -16 : 0;
      g.beginPath(); g.moveTo(34, 62 + s); g.quadraticCurveTo(88, 22, 128, 46); g.quadraticCurveTo(168, 22, 222, 62 + s);
      g.quadraticCurveTo(128, 138, 34, 62 + s); g.fill();
      g.lineWidth = 6; g.beginPath(); g.moveTo(34, 62 + s); g.quadraticCurveTo(128, 80, 222, 62 + s); g.stroke();
    }
  });
  const ESTILOS = {
    ojos: [['Café', () => ojos('#6b4226', 'abierto')], ['Verdes', () => ojos('#3f7d5a', 'abierto')], ['Azules rasgados', () => ojos('#3f6fa8', 'rasgado')], ['Cerrados', () => ojos('', 'cerrado')]],
    boca: [['Neutra', () => boca('neutra')], ['Sonrisa', () => boca('sonrisa')], ['Abierta', () => boca('abierta')]],
  };

  /* ---------- estado ---------- */
  const CLAVE = 'creador-personajes-v1';
  const estado = { nombre: 'Personaje 1', params: Body.defaults(), tono: '#d8dadd', ojos: 0, boca: 0, lineas: false, liso: true, detalle: 2, grupo: 'Cuerpo', lista: [] };
  const historial = [];
  const guardarLocal = () => { try { localStorage.setItem(CLAVE, JSON.stringify(estado)); } catch (e) { /* sin almacenamiento o lleno */ } };
  function aplicar(datos) {
    if (!datos || typeof datos !== 'object') return false;
    const params = Body.defaults();
    for (const s of Body.SLIDERS) {
      const v = Number(datos.params && datos.params[s.id]);
      if (datos.params && s.id in datos.params && Number.isFinite(v)) params[s.id] = Math.min(s.max, Math.max(s.min, v));
    }
    estado.params = params;
    if (typeof datos.nombre === 'string') estado.nombre = datos.nombre.slice(0, 40);
    if (/^#[0-9a-f]{6}$/i.test(datos.tono)) estado.tono = datos.tono;
    for (const k of ['ojos', 'boca']) {
      const v = datos[k];
      if (Number.isInteger(v) && ESTILOS[k][v]) estado[k] = v;
      else if (typeof v === 'string' && v.startsWith('data:image/')) estado[k] = v;
    }
    return true;
  }
  const receta = () => ({ tipo: 'creador-personajes', version: 1, nombre: estado.nombre, tono: estado.tono, ojos: estado.ojos, boca: estado.boca, params: estado.params });
  const recordar = () => { historial.push(JSON.stringify(receta())); if (historial.length > 60) historial.shift(); };

  /* ---------- escena ---------- */
  const canvas = $('lienzo');
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.setClearColor(0x55565a);
  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xffffff, 0x5c5c66, 0.8));
  const sol = new THREE.DirectionalLight(0xffffff, 0.4); sol.position.set(1.5, 2.5, 3); scene.add(sol);
  const contra = new THREE.DirectionalLight(0xffffff, 0.18); contra.position.set(-2, 1, -2); scene.add(contra);
  const piso = new THREE.GridHelper(3, 15, 0x6d6e73, 0x626368); scene.add(piso);
  const camara = new THREE.PerspectiveCamera(24, 1, 0.05, 40);
  const controles = new THREE.OrbitControls(camara, canvas);
  controles.minDistance = 0.4; controles.maxDistance = 12;
  const matPiel = new THREE.MeshStandardMaterial({ roughness: 0.85, metalness: 0, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 });
  matPiel.name = 'piel';
  const matPlano = nombre => Object.assign(new THREE.MeshStandardMaterial({ roughness: 0.6, transparent: true, alphaTest: 0.05 }), { name: nombre });
  const mats = { ojos: matPlano('ojos'), boca: matPlano('boca') };

  function geometria(positions, quads, uvs) {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(positions.flat(), 3));
    if (uvs) g.setAttribute('uv', new THREE.Float32BufferAttribute(uvs.flat(), 2));
    g.setIndex(quads.flatMap(q => [q[0], q[1], q[2], q[0], q[2], q[3]]));
    g.computeVertexNormals();
    return g;
  }
  function mallas(m) {
    const grupo = new THREE.Group(); grupo.name = 'personaje';
    const cuerpo = new THREE.Mesh(geometria(m.positions, m.quads), matPiel); cuerpo.name = 'cuerpo';
    grupo.add(cuerpo);
    for (const n of ['ojos', 'boca']) {
      const pl = m.planes[n], mesh = new THREE.Mesh(geometria(pl.positions, pl.quads, pl.uvs), mats[n]);
      mesh.name = n; grupo.add(mesh);
    }
    return grupo;
  }

  let modelo = null, grupo = null, alambre = null, pendiente = false, arrastrando = false;
  function reconstruir() {
    // mientras se arrastra un deslizador se usa menos detalle para responder al instante
    modelo = Body.build(estado.params, arrastrando ? Math.min(1, estado.detalle) : estado.detalle);
    if (grupo) { grupo.children.forEach(c => c.geometry.dispose()); scene.remove(grupo); }
    if (alambre) { alambre.geometry.dispose(); scene.remove(alambre); }
    grupo = mallas(modelo); scene.add(grupo);
    const pts = [];
    for (const q of modelo.quads) for (let i = 0; i < 4; i++) {
      const a = q[i], b = q[(i + 1) % 4];
      if (a < b) pts.push(...modelo.positions[a], ...modelo.positions[b]);
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
    alambre = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: 0x1d1e22, transparent: true, opacity: 0.75 }));
    alambre.visible = estado.lineas; scene.add(alambre);
    pintar();
  }
  const pintar = () => { if (!pendiente) { pendiente = true; requestAnimationFrame(() => { pendiente = false; renderer.render(scene, camara); }); } };
  controles.addEventListener('change', pintar);
  let programado = false;
  function cambiar() { // varios movimientos del deslizador, una sola reconstrucción por cuadro
    if (programado) return;
    programado = true;
    requestAnimationFrame(() => { programado = false; reconstruir(); guardarLocal(); });
  }

  function textura(nombre) {
    const v = estado[nombre];
    const poner = img => {
      if (mats[nombre].map) mats[nombre].map.dispose();
      const t = new THREE.Texture(img); t.needsUpdate = true; t.anisotropy = 4;
      mats[nombre].map = t; mats[nombre].needsUpdate = true; pintar();
    };
    if (typeof v === 'number') return poner(ESTILOS[nombre][v][1]());
    const img = new Image();
    img.onload = () => poner(img);
    img.onerror = () => { estado[nombre] = 0; textura(nombre); avisar('No se pudo leer esa imagen. Prueba con un PNG o JPG.'); };
    img.src = v;
  }
  const colorPiel = () => { matPiel.color.set(estado.tono); pintar(); };
  const sombreado = () => { matPiel.flatShading = !estado.liso; matPiel.needsUpdate = true; pintar(); };

  function vista(nombre) {
    const h = estado.params.altura / 100;
    const cara = nombre === 'cara';
    const ang = { frente: 0, tres: 35, perfil: 90, espalda: 180, cara: 18 }[nombre] * Math.PI / 180;
    const obj = new THREE.Vector3(0, cara ? h - 0.13 : h * 0.5, 0);
    const alto = cara ? 0.42 : h * (camara.aspect < 1.2 ? 1.34 : 1.16), ancho = cara ? 0.34 : (nombre === 'perfil' ? 0.7 : h * 1.02);
    const tan = Math.tan(camara.fov * Math.PI / 360);
    const d = Math.max(alto / 2 / tan, ancho / 2 / tan / camara.aspect);
    controles.target.copy(obj);
    camara.position.set(obj.x + Math.sin(ang) * d, obj.y, obj.z + Math.cos(ang) * d);
    controles.update(); pintar();
  }
  function ajustar() {
    const r = $('visor').getBoundingClientRect();
    renderer.setSize(r.width, r.height, false);
    camara.aspect = r.width / r.height; camara.updateProjectionMatrix(); pintar();
  }

  /* ---------- panel ---------- */
  const avisar = t => { $('aviso').textContent = t; };
  const valorTexto = (s, v) => (s.unit ? `${Math.round(v)} ${s.unit}` : String(Math.round(v * 100)));
  function control(s) {
    const out = el('output', { for: 's_' + s.id, text: valorTexto(s, estado.params[s.id]) });
    const inp = el('input', { type: 'range', id: 's_' + s.id, min: s.min, max: s.max, step: s.unit ? 1 : 0.01, title: 'Doble clic para volver al valor inicial' });
    inp.value = estado.params[s.id];
    let antes = true;
    const poner = v => { estado.params[s.id] = v; out.textContent = valorTexto(s, v); cambiar(); };
    inp.addEventListener('input', () => { if (antes) { recordar(); antes = false; } arrastrando = true; poner(+inp.value); });
    inp.addEventListener('change', () => { antes = true; arrastrando = false; cambiar(); });
    inp.addEventListener('dblclick', () => { recordar(); inp.value = s.def; poner(s.def); });
    return el('div', { class: 'control' }, el('label', { for: 's_' + s.id }, el('span', { text: s.label }), out), inp);
  }
  function selectorImagen(nombre, titulo) {
    const caja = el('div', { class: 'muestras' });
    ESTILOS[nombre].forEach(([n, crear], i) => {
      const b = el('button', { title: n, 'aria-label': n, 'aria-pressed': String(estado[nombre] === i) }, crear());
      b.onclick = () => { recordar(); estado[nombre] = i; textura(nombre); guardarLocal(); panel(); };
      caja.append(b);
    });
    const archivo = el('input', { type: 'file', accept: 'image/*', id: 'img_' + nombre });
    archivo.onchange = () => {
      const f = archivo.files[0]; if (!f) return;
      const url = URL.createObjectURL(f), img = new Image();
      img.onload = () => { // se reduce a 1024 px para que quepa en la receta
        const k = Math.min(1, 1024 / Math.max(img.width, img.height));
        const c = lienzo(Math.round(img.width * k), Math.round(img.height * k), g => g.drawImage(img, 0, 0, Math.round(img.width * k), Math.round(img.height * k)));
        recordar(); estado[nombre] = c.toDataURL('image/png'); URL.revokeObjectURL(url); textura(nombre); guardarLocal(); panel();
        avisar('Imagen colocada en el plano de ' + nombre + '.');
      };
      img.onerror = () => avisar('No se pudo leer esa imagen. Prueba con un PNG o JPG.');
      img.src = url;
    };
    const propia = typeof estado[nombre] === 'string';
    return [el('h2', { text: titulo }), caja, el('div', { class: 'fila', style: 'margin-top:8px' },
      el('label', { class: 'boton', for: 'img_' + nombre, text: propia ? 'Cambiar mi imagen' : 'Subir mi imagen' }), archivo)];
  }
  function panel() {
    const grupos = [...new Set(Body.SLIDERS.map(s => s.group))].concat('Piel', 'Mi lista');
    if (!grupos.includes(estado.grupo)) estado.grupo = grupos[0];
    $('grupos').replaceChildren(...grupos.map(g => {
      const b = el('button', { role: 'tab', 'aria-selected': String(g === estado.grupo), text: g });
      b.onclick = () => { estado.grupo = g; panel(); guardarLocal(); if (g === 'Cara' || g === 'Ojos y boca') vista('cara'); };
      return b;
    }));
    const p = $('panel');
    p.replaceChildren(...Body.SLIDERS.filter(s => s.group === estado.grupo).map(control));
    if (estado.grupo === 'Ojos y boca') {
      p.append(...selectorImagen('ojos', 'Imagen de los ojos'), ...selectorImagen('boca', 'Imagen de la boca'),
        el('p', { class: 'ayuda', text: 'Usa un PNG con fondo transparente. Proporción ideal: ojos 3:1 (los dos en una sola imagen), boca 2:1.' }));
    }
    if (estado.grupo === 'Piel') {
      p.append(el('h2', { text: 'Color' }), el('div', { class: 'muestras' }, ...TONOS.map(([n, c]) => {
        const b = el('button', { class: 'tono', title: n, 'aria-label': n, 'aria-pressed': String(estado.tono === c), style: 'background:' + c });
        b.onclick = () => { recordar(); estado.tono = c; colorPiel(); guardarLocal(); panel(); };
        return b;
      })));
    }
    if (estado.grupo === 'Mi lista') {
      if (!estado.lista.length) p.append(el('p', { class: 'ayuda', text: 'Aún no hay personajes. Usa "Guardar en mi lista". La lista queda en este navegador; descarga cada personaje para conservarlo.' }));
      estado.lista.forEach((r, i) => {
        const abrir = el('button', { text: r.nombre });
        abrir.onclick = () => { recordar(); aplicar(r); todo(); avisar('Cargado: ' + estado.nombre); };
        const quitar = el('button', { text: 'Quitar', 'aria-label': 'Quitar ' + r.nombre });
        quitar.onclick = () => {
          if (quitar.dataset.seguro) { estado.lista.splice(i, 1); guardarLocal(); panel(); }
          else { quitar.dataset.seguro = '1'; quitar.textContent = 'Confirmar quitar'; }
        };
        p.append(el('div', { class: 'fila', style: 'margin-bottom:8px;justify-content:space-between' }, abrir, quitar));
      });
    }
  }
  function verReceta() {
    const t = el('textarea', { id: 'textoReceta', 'aria-label': 'Receta del personaje' });
    t.value = JSON.stringify(receta());
    const copiar = el('button', { text: 'Copiar' });
    copiar.onclick = () => navigator.clipboard.writeText(t.value).then(() => avisar('Receta copiada.'), () => { t.select(); avisar('Selecciona el texto y cópialo.'); });
    const cargar = el('button', { text: 'Cargar este texto' });
    cargar.onclick = () => {
      let d = null;
      try { d = JSON.parse(t.value); } catch (e) { d = null; }
      if (!d || d.tipo !== 'creador-personajes') return avisar('Ese texto no es una receta de este editor.');
      recordar(); aplicar(d); todo(); avisar('Receta cargada.');
    };
    $('panel').replaceChildren(el('h2', { text: 'Receta' }),
      el('p', { class: 'ayuda', text: 'Guarda este texto para recuperar el personaje, o pega otra receta y cárgala.' }), t,
      el('div', { class: 'fila' }, copiar, cargar));
  }
  function todo() {
    $('nombre').value = estado.nombre;
    reconstruir(); colorPiel(); textura('ojos'); textura('boca'); panel(); guardarLocal();
  }

  /* ---------- exportación ---------- */
  const CRC = Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
  function zip(archivos) { // sin compresión
    const enc = new TextEncoder(), partes = [], central = [];
    let pos = 0;
    for (const [nombre, datos] of archivos) {
      const d = typeof datos === 'string' ? enc.encode(datos) : new Uint8Array(datos), n = enc.encode(nombre);
      let c = 0xffffffff; for (const b of d) c = CRC[(c ^ b) & 255] ^ (c >>> 8);
      c = (c ^ 0xffffffff) >>> 0;
      const local = new DataView(new ArrayBuffer(30));
      local.setUint32(0, 0x04034b50, true); local.setUint16(4, 20, true); local.setUint16(6, 0x800, true); local.setUint16(12, 33, true);
      local.setUint32(14, c, true); local.setUint32(18, d.length, true); local.setUint32(22, d.length, true); local.setUint16(26, n.length, true);
      const cd = new DataView(new ArrayBuffer(46));
      cd.setUint32(0, 0x02014b50, true); cd.setUint16(4, 20, true); cd.setUint16(6, 20, true); cd.setUint16(8, 0x800, true); cd.setUint16(14, 33, true);
      cd.setUint32(16, c, true); cd.setUint32(20, d.length, true); cd.setUint32(24, d.length, true); cd.setUint16(28, n.length, true); cd.setUint32(42, pos, true);
      partes.push(local.buffer, n, d); central.push(cd.buffer, n);
      pos += 30 + n.length + d.length;
    }
    const largo = central.reduce((s, b) => s + b.byteLength, 0), fin = new DataView(new ArrayBuffer(22));
    fin.setUint32(0, 0x06054b50, true); fin.setUint16(8, archivos.length, true); fin.setUint16(10, archivos.length, true);
    fin.setUint32(12, largo, true); fin.setUint32(16, pos, true);
    return new Blob([...partes, ...central, fin.buffer], { type: 'application/zip' });
  }
  const glb = objeto => new Promise((ok, mal) => new THREE.GLTFExporter().parse(objeto, ok, mal, { binary: true }));
  const png = nombre => new Promise(ok => {
    const img = mats[nombre].map.image;
    const c = lienzo(img.width, img.height, g => g.drawImage(img, 0, 0));
    c.toBlob(b => b.arrayBuffer().then(ok), 'image/png');
  });
  const MTL = () => {
    const c = new THREE.Color(estado.tono);
    return `newmtl piel\nKd ${c.r.toFixed(4)} ${c.g.toFixed(4)} ${c.b.toFixed(4)}\nnewmtl ojos\nKd 1 1 1\nmap_Kd ojos.png\nmap_d ojos.png\nnewmtl boca\nKd 1 1 1\nmap_Kd boca.png\nmap_d boca.png\n`;
  };
  async function paquete() {
    const obj = Body.toOBJ(modelo, 'personaje.mtl').replace('o cuerpo\n', 'o cuerpo\nusemtl piel\n').replace('o ojos\n', 'o ojos\nusemtl ojos\n').replace('o boca\n', 'o boca\nusemtl boca\n');
    return zip([
      ['personaje.glb', await glb(mallas(modelo))], ['personaje.obj', obj], ['personaje.mtl', MTL()],
      ['ojos.png', await png('ojos')], ['boca.png', await png('boca')], ['receta.json', JSON.stringify(receta(), null, 2)],
    ]);
  }
  async function paqueteBase() {
    const kit = Body.morphKit(Math.min(1, estado.detalle), estado.params.poseBrazos), g = mallas(kit.base), pesos = kit.weights(estado.params);
    g.children.forEach(mesh => {
      const clave = mesh.name;
      mesh.geometry.morphTargetsRelative = true;
      mesh.geometry.morphAttributes.position = kit.targets.map(t => {
        const a = new THREE.Float32BufferAttribute(t[clave].flat(), 3); a.name = t.name; return a;
      });
      mesh.updateMorphTargets();
      mesh.morphTargetInfluences = pesos.slice();
    });
    g.scale.setScalar(estado.params.altura / kit.altura);
    const guia = `BASE AJUSTABLE\n\nbase_ajustable.glb tiene ${kit.targets.length} blendshapes (formas clave) por malla.\nCada deslizador tiene "<id>_mas" y "<id>_menos", con peso de 0 a 1.\nDeslizador de -1 a 1: si v > 0, mas = v; si v < 0, menos = -v.\n"tacon" va de 0 a 1 y su valor inicial es 0.7: tacon_mas = (v - 0.7) / 0.3, tacon_menos = (0.7 - v) / 0.7.\nLa altura es una escala uniforme de todo el personaje: cm / ${kit.altura}.\nLa pose de brazos va fija en la base (no es un blendshape); para animar hace falta un esqueleto.\nEl archivo ya viene con los pesos del personaje actual. receta.json guarda los valores.\n`;
    return zip([['base_ajustable.glb', await glb(g)], ['receta.json', JSON.stringify(receta(), null, 2)], ['ojos.png', await png('ojos')], ['boca.png', await png('boca')], ['LEEME.txt', guia]]);
  }
  const archivoSeguro = () => (estado.nombre.normalize('NFD').replace(/[^\w -]/g, '').trim().replace(/\s+/g, '-') || 'personaje').toLowerCase();
  let descargas = null;
  function conectarDescarga(id, crear, sufijo) {
    $(id).onclick = async () => {
      try {
        avisar('Preparando archivos…');
        const data = await crear();
        await descargas.save({ filename: archivoSeguro() + sufijo + '.zip', data });
        avisar('Descarga guardada.');
      } catch (e) {
        avisar(e && e.code === 'declined' ? 'Descarga cancelada.' : 'No se pudo descargar' + (e && e.message ? ': ' + e.message : '.'));
      }
    };
  }
  window.__exportar = { paquete, paqueteBase }; // usado por la prueba del navegador

  /* ---------- arranque ---------- */
  $('presets').append(...Object.entries(PRESETS).map(([n, v]) => {
    const b = el('button', { text: n });
    b.onclick = () => { recordar(); estado.params = Object.assign(Body.defaults(), v); todo(); avisar('Plantilla aplicada: ' + n); };
    return b;
  }));
  $('azar').onclick = () => {
    recordar();
    for (const s of Body.SLIDERS) { // campana centrada: casi siempre proporciones creíbles
      const r = (Math.random() + Math.random() + Math.random()) / 3;
      estado.params[s.id] = s.unit ? Math.round(s.min + r * (s.max - s.min)) : s.id === 'poseBrazos' ? estado.params.poseBrazos : s.id === 'tacon' ? Math.random() : Math.round((s.min + r * (s.max - s.min)) * 140) / 100;
    }
    estado.ojos = typeof estado.ojos === 'string' ? estado.ojos : Math.floor(Math.random() * 3);
    estado.boca = typeof estado.boca === 'string' ? estado.boca : Math.floor(Math.random() * 3);
    todo();
  };
  $('deshacer').onclick = () => {
    if (!historial.length) return avisar('No hay nada que deshacer.');
    aplicar(JSON.parse(historial.pop())); todo();
  };
  $('reiniciar').onclick = () => { recordar(); estado.params = Body.defaults(); todo(); avisar('Valores iniciales. Puedes deshacerlo.'); };
  $('guardar').onclick = () => {
    const r = JSON.parse(JSON.stringify(receta()));
    const i = estado.lista.findIndex(x => x.nombre === r.nombre);
    if (i < 0) estado.lista.push(r); else estado.lista[i] = r;
    estado.grupo = 'Mi lista'; guardarLocal(); panel(); avisar((i < 0 ? 'Guardado: ' : 'Actualizado: ') + r.nombre);
  };
  $('verReceta').onclick = verReceta;
  $('nombre').addEventListener('input', () => { estado.nombre = $('nombre').value; guardarLocal(); });
  for (const [id, fn] of [['lineas', () => { alambre.visible = estado.lineas; pintar(); }], ['liso', sombreado]]) {
    $(id).onclick = () => { estado[id] = !estado[id]; $(id).setAttribute('aria-pressed', String(estado[id])); fn(); guardarLocal(); };
  }
  $('detalle').onchange = () => { estado.detalle = +$('detalle').value; reconstruir(); guardarLocal(); };
  document.querySelectorAll('[data-vista]').forEach(b => { b.onclick = () => vista(b.dataset.vista); });

  function iniciar(datos) {
    let previo = datos && datos.estado;
    if (!previo) { try { previo = JSON.parse(localStorage.getItem(CLAVE)); } catch (e) { previo = null; } }
    if (previo) {
      aplicar(previo);
      for (const k of ['lineas', 'liso']) if (typeof previo[k] === 'boolean') estado[k] = previo[k];
      if ([0, 1, 2].includes(previo.detalle)) estado.detalle = previo.detalle;
      if (typeof previo.grupo === 'string') estado.grupo = previo.grupo;
      if (Array.isArray(previo.lista)) estado.lista = previo.lista.filter(r => r && typeof r.nombre === 'string');
    }
    for (const k of ['lineas', 'liso']) $(k).setAttribute('aria-pressed', String(estado[k]));
    $('detalle').value = estado.detalle;
    ajustar(); sombreado(); todo(); vista('tres');
    new ResizeObserver(ajustar).observe($('visor'));
  }
  const hot = window.claude && window.claude.hot;
  if (hot && hot.snapshot) hot.snapshot(() => ({ estado }));
  if (hot && hot.ready) hot.ready(iniciar); else iniciar((hot && hot.data) || {});

  function activarDescargas(d) {
    if (!d) return;
    descargas = d;
    $('descargar').hidden = false; $('descargarBase').hidden = false;
    conectarDescarga('descargar', paquete, '');
    conectarDescarga('descargarBase', paqueteBase, '-base-ajustable');
  }
  if (window.claude && window.claude.use) window.claude.use('downloads').then(activarDescargas);
  else activarDescargas({ // copia abierta fuera de claude.ai
    save: async ({ filename, data }) => {
      const a = el('a', { href: URL.createObjectURL(data), download: filename });
      a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 10000);
    },
  });
})();
