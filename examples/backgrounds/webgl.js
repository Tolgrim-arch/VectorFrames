// Technique B of the study: the same sheets in real 3D. Raw WebGL2, a shadow map and a last pass that wobbles the edges. window.draw(scene, girl, yaw, dx) paints one frame.
(() => {
  const gl = document.querySelector("canvas").getContext("webgl2", { antialias: true, stencil: true, preserveDrawingBuffer: true });
  const W = 1080, H = 1920, SM = 4096;
  const prog = (v, f) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const o = gl.createShader(t); gl.shaderSource(o, "#version 300 es\nprecision highp float;\n" + s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(o)); gl.attachShader(p, o); } ["pos", "col", "nor", "uv"].forEach((n, i) => gl.bindAttribLocation(p, i, n)); gl.linkProgram(p); return p; };
  const LIGHT = `uniform vec3 U,V,L; vec3 sun(vec3 p){ return vec3(dot(p,U)/11., (dot(p,V)-1.)/11., (dot(p,L)-4.)/16.); }`;
  const depthP = prog(`in vec3 pos; in vec2 uv; out vec2 q; ${LIGHT} void main(){ q=uv; gl_Position=vec4(sun(pos),1.); }`, `in vec2 q; uniform sampler2D girl; out vec4 o; void main(){ if(q.x>=0. && texture(girl,q).a<.5) discard; o=vec4(1.); }`);
  const mainP = prog(`in vec3 pos,col,nor; in vec2 uv; out vec3 P,C,N; out vec2 q; uniform vec3 eye; uniform vec2 cam; uniform float yaw; void main(){ P=pos;C=col;N=nor;q=uv; vec3 d=pos-eye; float c=cos(yaw),s=sin(yaw); vec3 r=vec3(d.x*c-d.z*s, d.y, d.x*s+d.z*c); float n=.3,f=60.; gl_Position=vec4(r.x*cam.x, r.y*cam.x*${(W / H).toFixed(5)}+cam.y*r.z, r.z*(f+n)/(f-n)-2.*f*n/(f-n), r.z); }`,
    `in vec3 P,C,N; in vec2 q; out vec4 o; ${LIGHT} uniform sampler2D map,girl; uniform vec3 blue,ember,peach,veil;
    float hit(vec3 s,vec2 d,vec2 tilt){ return texture(map,s.xy+d).r<s.z+dot(tilt,d)-.0003?1.:0.; }      // tilt: the depth of the surface itself at each sample, so that it never shades itself
    void main(){
      float k=-dot(N,L), hard=1., soft=1.;
      if(N==vec3(0.)){ o=vec4(C,1.); return; }
      if(k>.02){ vec3 s=sun(P+N*.006)*.5+.5; hard=0.; soft=0.; vec2 tilt=vec2(dot(N,U),dot(N,V))/k*22./32.;
        for(int i=0;i<4;i++) hard+=hit(s,(vec2(i&1,i>>1)-.5)/4096.,tilt)*.25;
        for(int i=0;i<40;i++){ float a=float(i)*2.39996, r=sqrt((float(i)+.5)/40.)*(N.y>.7?.0008:.0014); soft+=hit(s,vec2(cos(a),sin(a))*r,tilt)/40.; } }
      vec3 edge=mix(ember,mix(ember,blue,.62),smoothstep(.5,.68,soft)); edge=mix(edge,blue,smoothstep(.66,.86,soft));
      vec3 out_=mix(vec3(1.),peach,smoothstep(0.,.5,soft)); vec3 c=C*mix(out_,edge,hard); o=vec4(mix(c,veil,.18*hard),1.); }`);
  const postP = prog(`in vec3 pos; void main(){ gl_Position=vec4(pos.xy,0.,1.); }`, `uniform sampler2D img,sky; uniform float on; uniform vec2 slide; uniform vec3 turn; out vec4 o; // the same small crayon as Finish("crayon") of the vector painter: smooth noise in two octaves, no marks in any direction
    vec2 h(vec2 p){ uvec2 q=uvec2(ivec2(p)+70000); q=q*1664525u+1013904223u; q.x+=q.y*1664525u; q.y+=q.x*1664525u; q^=q>>16u; q.x+=q.y*1664525u; q.y+=q.x*1664525u; q^=q>>16u; float a=float(q.x&65535u)*9.5874e-5; return vec2(cos(a),sin(a)); }
    float g1(vec2 p){ vec2 i=floor(p),f=p-i,s=f*f*(3.-2.*f); return mix(mix(dot(h(i),f),dot(h(i+vec2(1,0)),f-vec2(1,0)),s.x),mix(dot(h(i+vec2(0,1)),f-vec2(0,1)),dot(h(i+1.),f-1.),s.x),s.y); }
    float n(vec2 p){ return (g1(p)+.5*g1(p*2.+37.))*.5; }
    vec3 speck(vec3 c,float v,float dark,float light){ return mix(mix(c,vec3(.1,.06,.16),max(0.,v)*dark),vec3(1.,.97,.88),max(0.,-v)*light); }
    void main(){ vec2 g=gl_FragCoord.xy, p=g-slide; vec2 d=vec2(n(p/4.3),n(p/4.3+300.))*3.74*on; vec2 u=(g+d)/vec2(${W}.,${H}.); vec4 a=texture(img,u); vec3 c=a.rgb+texture(sky,vec2((u.x*${W}.+turn.x)/turn.y,1.-u.y)).rgb*(1.-a.a); c=speck(c,n(p*vec2(.009,.013)+900.),.09*on,.12*on); c=speck(c,n(p/2.3+500.),.3*on,.33*on); o=vec4(c,1.); }`);
  const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);
  const sub = (a, b) => a.map((v, i) => v - b[i]), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = a => { const n = Math.hypot(...a) || 1; return a.map(v => v / n); };
  function ears(p, n) {                                                          // triangles of any simple polygon
    const ax = Math.abs(n[0]) > Math.abs(n[1]) ? (Math.abs(n[0]) > Math.abs(n[2]) ? [1, 2] : [0, 1]) : (Math.abs(n[1]) > Math.abs(n[2]) ? [0, 2] : [0, 1]), q = p.map(v => [v[ax[0]], v[ax[1]]]);
    const c = (a, b, d) => (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0]);
    let ar = 0; q.forEach((a, i) => { const b = q[(i + 1) % q.length]; ar += a[0] * b[1] - b[0] * a[1]; });
    const id = q.map((_, i) => i), out = []; if (ar < 0) id.reverse();
    for (let guard = 0; id.length > 3 && guard < 999; guard++) { let cut = false; for (let i = 0; i < id.length; i++) { const [a, b, d] = [id[(i + id.length - 1) % id.length], id[i], id[(i + 1) % id.length]]; if (c(q[a], q[b], q[d]) <= 0) continue; if (id.some(k => k !== a && k !== b && k !== d && c(q[a], q[b], q[k]) >= 0 && c(q[b], q[d], q[k]) >= 0 && c(q[d], q[a], q[k]) >= 0)) continue; out.push(a, b, d); id.splice(i, 1); cut = true; break; } if (!cut) break; }
    return id.length >= 3 ? [...out, id[0], id[1], id[2]] : out;
  }
  const tex = (f, i, t, w, h, filter) => { const x = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, x); gl.texStorage2D(gl.TEXTURE_2D, 1, i, w, h); for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, filter); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE); return x; };
  let ready;
  function load(S, img, back) {
    const v = [], runs = [], L = unit(S.sun), casts = [];
    const put = (p, col, n, uv, plane) => { const a = v.length / 11, t = ears(p, plane); for (const i of t) v.push(...p[i], ...col, ...n, ...(uv ? uv[i] : [-1, -1])); return [a, t.length]; };
    for (const s of S.sheets) {
      let n = [0, 0, 0]; const p = s.body[0][0]; p.forEach((a, i) => { const b = p[(i + 1) % p.length]; n[0] += (a[1] - b[1]) * (a[2] + b[2]); n[1] += (a[2] - b[2]) * (a[0] + b[0]); n[2] += (a[0] - b[0]) * (a[1] + b[1]); }); n = unit(n);
      if (dot(n, sub(S.eye, p[0])) < 0) n = n.map(x => -x);
      const uv = s.figure ? [[0, 1], [1, 1], [1, 0], [0, 0]] : null, N = s.takes || s.figure ? n : [0, 0, 0];
      const body = s.body.map(([q, c]) => put(q, rgb(c.length < 7 ? "#000000" : c), N, uv, n)), marks = s.marks.map(([q, c]) => put(q, rgb(c), N, null, n));
      runs.push({ body, marks, seen: s.seen, figure: s.figure }); if (s.casts) casts.push(...body);
    }
    const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(v), gl.STATIC_DRAW);
    const quad = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, quad); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), gl.STATIC_DRAW);
    const girl = tex(0, gl.RGBA8, 0, img.width, img.height, gl.LINEAR); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, img);
    const sky = tex(0, gl.RGBA8, 0, back.width, H, gl.LINEAR); ready = { wide: back.width }; gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, back);
    const map = tex(0, gl.DEPTH_COMPONENT32F, 0, SM, SM, gl.NEAREST), mf = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, mf); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, map, 0);
    const ms = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, ms);
    for (const [at, f] of [[gl.COLOR_ATTACHMENT0, gl.RGBA8], [gl.DEPTH_STENCIL_ATTACHMENT, gl.DEPTH24_STENCIL8]]) { const r = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, r); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, 4, f, W, H); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, at, gl.RENDERBUFFER, r); }
    const flat = tex(0, gl.RGBA8, 0, W, H, gl.LINEAR), ff = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, ff); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, flat, 0);
    const U = unit(cross([0, 1, 0], L)), V = cross(L, U);
    ready = { ...ready, S, b, quad, runs, casts, girl, map, mf, ms, flat, ff, L, U, V, sky };
  }
  const point = b => { gl.bindBuffer(gl.ARRAY_BUFFER, b); };
  window.load = load;
  // where a point of the place is on the screen, and the px per metre there
  window.at = (p, yaw = 0, dx = 0) => { const { S } = ready, c = Math.cos(S.yaw + yaw), s = Math.sin(S.yaw + yaw), x = p[0] - S.eye[0] - dx, y = p[1] - S.eye[1], z = p[2] - S.eye[2], d = x * s + z * c, m = S.cam[0] * W / 2 / d; return [W / 2 + m * (x * c - z * s), (1 - S.cam[1]) * H / 2 - m * y, m]; };
  window.draw = (yaw = 0, dx = 0) => {
    const wall = [-2.9, 2.6, 7], a0 = at(wall), a1 = at(wall, yaw, dx);          // the crayon travels with the front of the house: still on the screen, it would look like a dirty glass
    const { S, b, quad, runs, casts, girl, map, mf, ms, flat, ff, L, U, V, sky, wide } = ready;
    const attrs = () => { point(b); [[0, 3, 0], [1, 3, 12], [2, 3, 24], [3, 2, 36]].forEach(([i, n, o]) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, 44, o); }); };
    const set = (p, o) => { gl.useProgram(p); for (const [k, v] of Object.entries(o)) { const l = gl.getUniformLocation(p, k); if (Array.isArray(v)) gl["uniform" + v.length + "fv"](l, v); else if (Number.isInteger(v) && k !== "on") gl.uniform1i(l, v); else gl.uniform1f(l, v); } };
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, map); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, girl);
    gl.bindFramebuffer(gl.FRAMEBUFFER, mf); gl.viewport(0, 0, SM, SM); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.clear(gl.DEPTH_BUFFER_BIT); attrs(); set(depthP, { U, V, L, girl: 1 });
    for (const [a, n] of casts) gl.drawArrays(gl.TRIANGLES, a, n);
    gl.bindFramebuffer(gl.FRAMEBUFFER, ms); gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 0); gl.stencilMask(255); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT | gl.STENCIL_BUFFER_BIT); gl.depthFunc(gl.LEQUAL);
    set(mainP, { U, V, L, girl: 1, map: 0, eye: [S.eye[0] + dx, S.eye[1], S.eye[2]], cam: S.cam, yaw: S.yaw + yaw, blue: rgb(S.blue), ember: rgb(S.ember), peach: rgb(S.peach), veil: rgb(S.veil) });
    gl.enable(gl.STENCIL_TEST); gl.enable(gl.POLYGON_OFFSET_FILL); let id = 0;
    for (const r of runs) { if (!r.seen || r.figure) continue; if (++id > 254) { id = 1; gl.clear(gl.STENCIL_BUFFER_BIT); } gl.stencilFunc(gl.ALWAYS, id, 255); gl.stencilOp(gl.KEEP, gl.KEEP, gl.REPLACE); let k = 0;
      for (const [a, n] of r.body) { gl.polygonOffset(-k * 0.02, -k++ * 4); gl.drawArrays(gl.TRIANGLES, a, n); }
      gl.stencilFunc(gl.EQUAL, id, 255); gl.stencilOp(gl.KEEP, gl.KEEP, gl.KEEP); gl.disable(gl.DEPTH_TEST); for (const [a, n] of r.marks) gl.drawArrays(gl.TRIANGLES, a, n); gl.enable(gl.DEPTH_TEST); }
    gl.disable(gl.STENCIL_TEST); gl.disable(gl.POLYGON_OFFSET_FILL);
    gl.bindFramebuffer(gl.READ_FRAMEBUFFER, ms); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, ff); gl.blitFramebuffer(0, 0, W, H, 0, 0, W, H, gl.COLOR_BUFFER_BIT, gl.NEAREST);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.disable(gl.DEPTH_TEST); point(quad); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0); [1, 2, 3].forEach(i => gl.disableVertexAttribArray(i));
    gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, flat); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, sky); set(postP, { img: 2, sky: 3, on: 1, turn: [(wide - W) / 2 + Math.tan(yaw) * S.cam[0] * W / 2, wide, 0], slide: [a1[0] - a0[0], a0[1] - a1[1]] }); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.finish(); const px = new Uint8Array(4); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
  };
})();
