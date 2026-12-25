// The 3D painter of places.py: the sheets of a place in raw WebGL2, with the shadow of the sun, the lamps, and one last pass that is the small crayon of Finish("crayon").
// One hidden canvas paints for every place of the page and copies the result to the canvas of each element. All that changes with time is in its data-now, written by places.py.
window.VFPlaces = (() => {
  const SM = 4096, LM = 2048, SPREAD = 3.2, NEAR = 0.12, POSE = 640, places = {}, waiting = [];     // SPREAD: tangent of half the cone of a lamp
  let gl, P, own;
  const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);
  const sub = (a, b) => a.map((v, i) => v - b[i]), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = a => { const n = Math.hypot(...a) || 1; return a.map(v => v / n); };

  // ------------------------------------------------------------------ shaders
  const SUN = `uniform vec3 U,V,L,mid,wide; vec3 sun(vec3 p){ return (vec3(dot(p,U),dot(p,V),dot(p,L))-mid)/wide; }`;
  const LAMP = `const float T=${SPREAD.toFixed(2)}, n=${NEAR.toFixed(3)}; float deep(float z,float f){ return (f+n)/(f-n)-2.*f*n/((f-n)*z); }`;
  const EYE = `uniform vec3 eye; uniform vec4 cam; uniform float yaw; vec4 seen(vec3 p){ vec3 d=p-eye; float c=cos(yaw),s=sin(yaw); vec3 r=vec3(d.x*c-d.z*s, d.y, d.x*s+d.z*c); float a=.2,b=4000.; return vec4(r.x*cam.x+cam.z*r.z, r.y*cam.y+cam.w*r.z, r.z*(b+a)/(b-a)-2.*a*b/(b-a), r.z); }`;
  const LOOSE = `uniform mat3 spin; uniform vec3 pivot; vec3 let_(vec3 p){ return spin*(p-pivot)+pivot; }`;                           // a thing that has come off its place: see Place.loose
  const CUT = `in vec2 q; uniform sampler2D pose; out vec4 o; void main(){ if(q.x>=0. && texture(pose,q).r<.5) discard; o=vec4(1.); }`;
  const PLACE = `in vec3 pos,col,nor; in vec2 uv; out vec3 W,C,N; uniform vec3 slide; uniform float sway; uniform vec2 mirror; ${LOOSE} ${EYE} invariant gl_Position; void main(){ W=let_(pos)+slide; C=col; N=spin*nor; vec3 p=W+vec3(sway*W.y,0.,0.); if(mirror.x>0.) p.y=2.*mirror.y-p.y; gl_Position=seen(p); }`;
  // fast: nothing is discarded, so what is hidden is not lit; and beside the picture it says, for up to four distances (cuts), what is nearer (negative: the floor does not count)
  const LIT = fast => `in vec3 W,C,N; ${fast ? "layout(location=0) out vec4 o; layout(location=1) out vec4 m; uniform vec4 cuts; uniform int lies;" : "out vec4 o;"} ${SUN} ${LAMP} uniform sampler2D map; uniform sampler2D lm0,lm1,lm2,lm3,lm4,lm5; uniform vec3 key,blue,ember,peach,veil,air; uniform float veiled,aired,bias,soften,nearer; uniform vec2 mirror; uniform int lamps,whole; float A;
      uniform vec3 lat[6],lcol[6],lA[6],lB[6],lC[6]; uniform vec3 lpar[6]; // reach, power, throws
      float hit(vec3 s,vec2 d,vec2 tilt){ return texture(map,s.xy+d).r<s.z+dot(tilt,d)-bias?1.:0.; }      // tilt: the depth of the surface itself at each sample, so that it never shades itself
      float far(int i,vec2 u){ return i==0?texture(lm0,u).r:i==1?texture(lm1,u).r:i==2?texture(lm2,u).r:i==3?texture(lm3,u).r:i==4?texture(lm4,u).r:texture(lm5,u).r; }
      float lamp(int i){ vec3 v=W-lat[i]; float R=lpar[i].x, d=length(v); if(d>=R) return 0.; float side=-dot(v,N)/d; if(side<=0.) return 0.;
        float a=lpar[i].y*pow(1.-d*d/(R*R),1.6)*(.3+.7*side)*smoothstep(.10,.45,dot(v,lC[i])/d)*1.15;
        if(a>.002 && lpar[i].z>.5){ vec3 w=v+N*(.012+.012*d*(1.-side)); float z=dot(w,lC[i]), s=0.; vec2 u=vec2(dot(w,lA[i]),dot(w,lB[i]))/(z*T)*.5+.5; float me=deep(z-.012-.01*d,R)*.5+.5;
          int k=0; for(;k<24;k++){ if(k==8 && (s==0. || s==8.)) break; float j=float((k*7)%24), g=j*2.39996, r=sqrt((j+.5)/24.)*.0032; s+=far(i,u+vec2(cos(g),sin(g))*r)<me?0.:1.; } a*=s/float(k); }      // the first eight are spread over all of it: if they agree, the rest would say the same
        return min(a,1.); }
      void main(){
        ${fast ? "A=1.; float z=1./gl_FragCoord.w; bool low=W.y<.2 && lies==1; vec4 near=vec4(0.); for(int i=0;i<4;i++) near[i]=cuts[i]!=0. && z<abs(cuts[i]) && !(cuts[i]<0. && low)?1.:0.; m=near;" : `
        A=1.; if((nearer!=0. && 1./gl_FragCoord.w>=abs(nearer)) || (nearer<0. && W.y<.2 && (N.y>.9 || N==vec3(0.)))){ if(whole==0) discard; A=0.; }     // negative: the floor does not count. whole: under water everything is painted, and only its alpha says what is nearer
        if(mirror.x>0. && W.y<mirror.y) discard;`}
        if(N==vec3(0.)){ o=vec4(C,A); return; }
        float k=-dot(N,L), hard=1., soft=1.;
        if(k>.02){ vec3 s=sun(W+N*.006)*.5+.5; hard=0.; soft=0.; vec2 tilt=vec2(dot(N,U)*wide.x,dot(N,V)*wide.y)/k/wide.z;
          for(int i=0;i<4;i++) hard+=hit(s,(vec2(i&1,i>>1)-.5)/${SM}.,tilt)*.25;
          int i=0; for(;i<40;i++){ if(i==12 && (soft==0. || soft==12.)) break; float j=float((i*17)%40), a=j*2.39996, r=sqrt((j+.5)/40.)*(N.y>.7?.57:1.)*soften; soft+=hit(s,vec2(cos(a),sin(a))*r/wide.xy,tilt); } soft/=float(i); }
        vec3 edge=mix(ember,mix(ember,blue,.62),smoothstep(.5,.68,soft)); edge=mix(edge,blue,smoothstep(.66,.86,soft));
        vec3 on=mix(C*key*mix(vec3(1.),peach,smoothstep(0.,.5,soft)),air,aired), c=mix(on,mix(C*edge,veil,veiled),hard);
        for(int i=0;i<lamps;i++) c=mix(c,C*lcol[i],lamp(i));
        o=vec4(c,A); }`;
  const SHADERS = {
    sun: [`in vec3 pos; in vec2 uv; out vec2 q; uniform vec3 move; ${LOOSE} ${SUN} void main(){ q=uv; gl_Position=vec4(sun(let_(pos)+move),1.); }`, CUT],
    lamp: [`in vec3 pos; in vec2 uv; out vec2 q; uniform vec3 move,at,A,B,C; uniform float reach; ${LOOSE} ${LAMP} void main(){ q=uv; vec3 v=let_(pos)+move-at; float z=dot(v,C); gl_Position=vec4(dot(v,A)/T, dot(v,B)/T, deep(max(z,1e-4),reach)*z, z); }`, CUT],
    main: [PLACE, LIT(false)], fast: [PLACE, LIT(true)], depth: [PLACE, `void main(){}`],
    // the water of place_water.py: a grid that goes from the feet of the camera to the horizon, with the picture of what is under it, the mirror of what is over it, lines of light and foam where it touches
    water: [`in vec3 pos; out vec3 W; uniform float level,swell,time,fan; ${EYE} void main(){ float z=.25*pow(1600.,pos.y), x=pos.x*z*fan, c=cos(yaw), s=sin(yaw); W=vec3(eye.x+x*c+z*s,level,eye.z+z*c-x*s);
        W.y+=swell*smoothstep(40.,8.,z)*(.5*sin(1.7*W.x+.9*W.z+1.9*time)+.3*sin(-1.1*W.x+2.3*W.z+1.3*time+1.)+.2*sin(3.7*W.x-1.9*W.z+2.9*time+2.)); gl_Position=seen(W); }`,
      `in vec3 W; out vec4 o; ${SUN} uniform sampler2D map,img,deep,glass,sky; uniform vec3 eye,color,foam,key,blue,veil,air,haze; uniform vec2 size,flow; uniform vec4 turn; uniform float veiled,aired,bias,murky,time,nearer,rain,level; uniform int people; uniform vec4 feet[8];
      vec2 h(vec2 p){ uvec2 q=uvec2(ivec2(p)+70000); q=q*1664525u+1013904223u; q.x+=q.y*1664525u; q.y+=q.x*1664525u; q^=q>>16u; q.x+=q.y*1664525u; q.y+=q.x*1664525u; q^=q>>16u; return vec2(float(q.x&65535u),float(q.y&65535u))/65535.; }
      float n(vec2 p){ vec2 i=floor(p),f=p-i,s=f*f*(3.-2.*f); return mix(mix(h(i).x,h(i+vec2(1,0)).x,s.x),mix(h(i+vec2(0,1)).x,h(i+1.).x,s.x),s.y); }
      float line(vec2 p,float w){ float v=n(p)*.65+n(p*2.1+17.)*.35; return smoothstep(w,w*.45,abs(v-.5)); }
      float ring(float r,float at,float w){ return smoothstep(w,w*.4,abs(r-at)); }
      void main(){
        vec2 u=gl_FragCoord.xy/size; float zw=1./gl_FragCoord.w, a=.2, b=4000., cov=0.;      // cov: how much of this point is not behind something, with a soft edge
        for(int i=0;i<4;i++){ float d=texture(deep,u+(vec2(i&1,i>>1)-.5)*1.3/size).r*2.-1.; cov+=step(zw,2.*a*b/((b+a)-d*(b-a)))*.25; } if(cov==0.) discard;
        vec2 q=W.xz-flow*time; float t=time;
        vec2 wave=vec2(n(q*vec2(2.1,3.3)+t*.55)-n(q*vec2(2.4,2.9)-t*.5+40.), n(q*vec2(1.7,4.1)+t*.6+80.)-n(q*vec2(1.9,3.7)-t*.45+120.));
        float drops=0.; if(rain>0.) for(int k=0;k<3;k++){ vec2 g=W.xz*2.3+float(k)*7.7, c=floor(g); float s=t*1.25+h(c+float(k)*31.).x*9., f=fract(s); vec2 e=h(c+floor(s)*13.+float(k)*5.); if(e.x<rain) drops+=ring(length(g-c-.32-.36*vec2(e.y,fract(e.x*7.))),f*.3,.035)*(1.-f)*(1.-f); }
        float rings=0., foamy=0.; for(int i=0;i<people;i++){ float r=length((W.xz-feet[i].xy)*vec2(1.,1.25)), R=feet[i].z; foamy=max(foamy,ring(r+wave.x*.05,R,.022)); for(int k=0;k<3;k++){ float f=fract(t*.42+float(k)/3.); rings+=ring(r+wave.y*.05,R+f*1.1,.02+.02*f)*(1.-f)*.8; } }
        float z0=texture(deep,u).r*2.-1., zs=2.*a*b/((b+a)-z0*(b-a)); vec2 bend=wave*vec2(.012,.02)*min(1.,2.5/zw); float z1=texture(deep,u+bend).r*2.-1.; zs=z0>.9999?1e5:zs;
        vec3 under=texture(img,u+(z1<z0-.01?vec2(0.):bend)).rgb; float low=max(0.,(zs/zw-1.)*(eye.y-W.y)), see=exp(-low*5.5*murky);     // low: metres of water over what is seen there
        vec3 s=sun(W)*.5+.5; float dark=0.; for(int i=0;i<12;i++){ float g=float(i)*2.39996, r=sqrt((float(i)+.5)/12.)*.05; dark+=texture(map,s.xy+(vec2(cos(g),sin(g))*r+wave*.09)/wide.xy).r<s.z-bias*2.?1./12.:0.; }
        vec3 body=mix(mix(color*key,air,aired),mix(color*blue,veil,veiled),dark*.85);
        body=mix(body,body*.8,smoothstep(.42,.72,n(q*vec2(.55,1.3)+9.)));
        float up=normalize(eye-W).y, fres=mix(.68,.16,smoothstep(.04,.62,up));
        vec2 m=u+vec2(wave.x*.035,wave.y*.075)*min(1.,3.2/zw); vec4 g=texture(glass,m); float hz=turn.w; vec2 at=vec2((m.x*size.x+turn.x)/turn.y,1.-clamp(2.*hz-m.y,0.,1.)); vec3 over=g.rgb+texture(sky,at).rgb*(1.-g.a);
        vec3 c=mix(mix(body,under*mix(vec3(1.),color*1.25,.55),see),over,fres*(1.-.55*see));
        float far=smoothstep(26.,5.,zw), w=.028+.004*zw; vec3 shine=mix(mix(foam*key,air,aired*.6),over,.25);
        c=mix(c,shine,line(q*vec2(.75,2.3)+vec2(t*.05,t*.12),w)*smoothstep(.45,.62,n(q*vec2(.7,1.1)+50.))*.5*far*(1.-.5*dark));
        float edge=.018+.02*n(q*9.+t*.7)+.012*sin(t*1.8+W.x*3.); foamy=max(foamy,smoothstep(edge,edge*.55,low)*step(.0001,zs-zw)); float second=smoothstep(.014,.004,abs(low-.075-.03*n(q*5.-t*.5)))*.45;
        c=mix(c,shine,clamp(foamy*.85+second+rings*.55+drops*.7,0.,.92)*mix(1.,far,.6));
        c=mix(c,haze,smoothstep(18.,90.,zw)*.55);
        float al=1.; if(nearer!=0.){ float N=abs(nearer); al=zw<N?1.-(1.-fres)*exp(-max(0.,(N/zw-1.)*(eye.y-W.y))*5.5*murky):0.; if(foamy>.3&&zw<N) al=max(al,.9); }
        o=mix(texture(img,u),vec4(c,al),cov); }`],
    folk: [`in vec3 pos; in vec2 uv; out vec2 q; out float y; uniform vec3 move; uniform vec2 mirror; ${EYE} void main(){ q=uv; vec3 p=pos+move; y=p.y; p.y=2.*mirror.y-p.y; gl_Position=seen(p); }`, `in vec2 q; in float y; out vec4 o; uniform sampler2D pose; uniform vec2 mirror; uniform vec3 key; void main(){ vec4 c=texture(pose,q); if(c.a<.5||y<mirror.y) discard; o=vec4(c.rgb/c.a*key,1.); }`],
    halo: [`in vec3 pos; out vec2 q; uniform vec3 at; uniform float size; ${EYE} void main(){ q=pos.xy; vec4 p=seen(at), d=seen(at+(eye-at)*.07); gl_Position=vec4((p.xy+pos.xy*size*cam.xy)*d.w/p.w,d.zw); }`, `in vec2 q; out vec4 o; uniform vec3 tone; uniform float power; void main(){ float a=max(0.,1.-length(q)); o=vec4(tone*a*a*.55*power,0.); }`],
    // the same small crayon as Finish("crayon") of the vector painter: smooth noise in two octaves, no marks in any direction
    post: [`in vec3 pos; void main(){ gl_Position=vec4(pos.xy,0.,1.); }`, `uniform sampler2D img,sky,mask; uniform vec4 layer; uniform vec2 slide,size; uniform vec3 turn; uniform int whole; out vec4 o;
      vec2 h(vec2 p){ uvec2 q=uvec2(ivec2(p)+70000); q=q*1664525u+1013904223u; q.x+=q.y*1664525u; q.y+=q.x*1664525u; q^=q>>16u; q.x+=q.y*1664525u; q.y+=q.x*1664525u; q^=q>>16u; float a=float(q.x&65535u)*9.5874e-5; return vec2(cos(a),sin(a)); }
      float g1(vec2 p){ vec2 i=floor(p),f=p-i,s=f*f*(3.-2.*f); return mix(mix(dot(h(i),f),dot(h(i+vec2(1,0)),f-vec2(1,0)),s.x),mix(dot(h(i+vec2(0,1)),f-vec2(0,1)),dot(h(i+1.),f-1.),s.x),s.y); }
      float n(vec2 p){ return (g1(p)+.5*g1(p*2.+37.))*.5; }
      vec3 speck(vec3 c,float a,float v,float dark,float light){ return mix(mix(c,vec3(.1,.06,.16)*a,max(0.,v)*dark),vec3(1.,.97,.88)*a,max(0.,-v)*light); }
      void main(){ vec2 g=gl_FragCoord.xy, p=g-slide; vec2 d=vec2(n(p/4.3),n(p/4.3+300.))*3.74; vec2 u=(g+d)/size; vec4 a=texture(img,u); float k=a.a; vec3 c=a.rgb*(whole==1?k:1.); if(layer!=vec4(0.)){ k=dot(texture(mask,u),layer); c=a.a>0.?a.rgb/a.a*k:vec3(0.); } if(turn.z>0.){ c+=texture(sky,vec2((u.x*size.x+turn.x)/turn.y,1.-u.y)).rgb*(1.-a.a); k=1.; }
        c=speck(c,k,n(p*vec2(.009,.013)+900.),.09,.12); c=speck(c,k,n(p/2.3+500.),.3,.33); o=vec4(c,k); }`],
  };

  // ------------------------------------------------------------------ pieces of WebGL
  function program([v, f]) {
    const p = gl.createProgram();
    for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const o = gl.createShader(t); gl.shaderSource(o, "#version 300 es\nprecision highp float; precision highp int;\n" + s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw Error("places_gl.js: " + gl.getShaderInfoLog(o)); gl.attachShader(p, o); }
    ["pos", "col", "nor", "uv"].forEach((n, i) => gl.bindAttribLocation(p, i, n)); gl.linkProgram(p);
    const where = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const u = gl.getActiveUniform(p, i); where[u.name.replace("[0]", "")] = [gl.getUniformLocation(p, u.name), u.type, u.size]; }
    return { p, where };
  }
  function use(prog, values) {
    gl.useProgram(prog.p);
    for (const [k, v] of Object.entries(values)) { const w = prog.where[k]; if (!w) continue; const [l, t] = w;
      if (t === gl.FLOAT) gl.uniform1f(l, v); else if (t === gl.INT || t === gl.SAMPLER_2D) gl.uniform1i(l, v); else gl[{ [gl.FLOAT_VEC2]: "uniform2fv", [gl.FLOAT_VEC3]: "uniform3fv", [gl.FLOAT_VEC4]: "uniform4fv" }[t]](l, v.flat ? v.flat() : v); }
  }
  const STAY = [0, 0, 0, 0, 0, 0];
  function loosen(prog, pivot, p) {                                              // the turn of a thing around x, then y, then z, and its middle. The same as `spun` in places.py
    const [a, b, c, d, e, f] = [3, 4, 5].flatMap(i => [Math.cos(p[i] * Math.PI / 180), Math.sin(p[i] * Math.PI / 180)]);
    gl.uniformMatrix3fv(prog.where.spin[0], false, [e * c, f * c, -d, e * d * b - f * a, f * d * b + e * a, c * b, e * d * a + f * b, f * d * a - e * b, c * a]); if (prog.where.pivot) gl.uniform3fv(prog.where.pivot[0], pivot);
  }
  function texture(kind, w, h, filter) {
    const x = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, x); gl.texStorage2D(gl.TEXTURE_2D, 1, kind, w, h);
    for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, filter); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE);
    return x;
  }
  const buffer = v => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(v), gl.STATIC_DRAW); return b; };
  const depthMap = n => { const map = texture(gl.DEPTH_COMPONENT32F, n, n, gl.NEAREST), f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, map, 0); return { map, f, n }; };
  const bind = (unit, t) => { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t); };
  function start(W, H) {
    if (own) { if (own.width < W || own.height < H) throw Error("places_gl.js: every place of a page has the size of the video"); return; }
    own = document.createElement("canvas"); own.width = W; own.height = H;
    gl = own.getContext("webgl2", { antialias: false, alpha: true, premultipliedAlpha: true, preserveDrawingBuffer: true });
    if (!gl) throw Error("places_gl.js: this browser has no WebGL2");
    P = Object.fromEntries(Object.entries(SHADERS).map(([k, v]) => [k, program(v)]));
    P.quad = buffer([-1, -1, 0, 3, -1, 0, -1, 3, 0]); P.square = buffer([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, -1, 0, 1, 1, 0, -1, 1, 0]);
    P.ms = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, P.ms);
    for (const [at, f] of [[gl.COLOR_ATTACHMENT0, gl.RGBA8], [gl.COLOR_ATTACHMENT1, gl.RGBA8], [gl.DEPTH_STENCIL_ATTACHMENT, gl.DEPTH24_STENCIL8]]) { const r = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, r); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, 4, f, W, H); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, at, gl.RENDERBUFFER, r); }
    P.flat = texture(gl.RGBA8, W, H, gl.LINEAR); P.ff = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, P.ff); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, P.flat, 0); P.size = [W, H];
    P.mask = texture(gl.RGBA8, W, H, gl.LINEAR); P.mf = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, P.mf); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, P.mask, 0);
    P.white = texture(gl.R8, 1, 1, gl.NEAREST); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 1, 1, gl.RED, gl.UNSIGNED_BYTE, new Uint8Array([255]));
  }

  const layer = (w, h) => { const c = texture(gl.RGBA8, w, h, gl.LINEAR), d = texture(gl.DEPTH24_STENCIL8, w, h, gl.NEAREST), f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, c, 0); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_STENCIL_ATTACHMENT, gl.TEXTURE_2D, d, 0); return { c, d, f, key: "" }; };
  const pour = (from, to, w, h, bits) => { gl.bindFramebuffer(gl.READ_FRAMEBUFFER, from); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, to); gl.blitFramebuffer(0, 0, w, h, 0, 0, w, h, bits, gl.NEAREST); };
  function pool() {                                                              // what only a place with water needs: a picture of what is dry for each canvas (dry), a mirror of half its size with and without the figures, and the grid
    if (P.mirror) return;
    const [W, H] = P.size; P.dry = []; P.still = layer(W >> 1, H >> 1); P.mirror = layer(W >> 1, H >> 1);
    const r = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, r); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH24_STENCIL8, W, H); gl.bindFramebuffer(gl.FRAMEBUFFER, P.ff); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_STENCIL_ATTACHMENT, gl.RENDERBUFFER, r);
    const v = [], n = 40, m = 120, at = (i, j) => [i / n * 2 - 1, j / m, 0]; for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) v.push(...at(i, j), ...at(i + 1, j), ...at(i + 1, j + 1), ...at(i, j), ...at(i + 1, j + 1), ...at(i, j + 1));
    P.grid = buffer(v); P.cells = n * m * 6;
  }

  // ------------------------------------------------------------------ loading a place
  function ears(p, n) {                                                          // triangles of any simple polygon
    const ax = Math.abs(n[0]) > Math.abs(n[1]) ? (Math.abs(n[0]) > Math.abs(n[2]) ? [1, 2] : [0, 1]) : (Math.abs(n[1]) > Math.abs(n[2]) ? [0, 2] : [0, 1]), q = p.map(v => [v[ax[0]], v[ax[1]]]);
    const c = (a, b, d) => (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0]);
    let ar = 0; q.forEach((a, i) => { const b = q[(i + 1) % q.length]; ar += a[0] * b[1] - b[0] * a[1]; });
    const id = q.map((_, i) => i), out = []; if (ar < 0) id.reverse();
    for (let guard = 0; id.length > 3 && guard < 999; guard++) { let cut = false; for (let i = 0; i < id.length; i++) { const [a, b, d] = [id[(i + id.length - 1) % id.length], id[i], id[(i + 1) % id.length]]; if (c(q[a], q[b], q[d]) <= 0) continue; if (id.some(k => k !== a && k !== b && k !== d && c(q[a], q[b], q[k]) >= 0 && c(q[b], q[d], q[k]) >= 0 && c(q[d], q[a], q[k]) >= 0)) continue; out.push(a, b, d); id.splice(i, 1); cut = true; break; } if (!cut) break; }
    return id.length >= 3 ? [...out, id[0], id[1], id[2]] : out;
  }
  const newell = p => { const n = [0, 0, 0]; p.forEach((a, i) => { const b = p[(i + 1) % p.length]; n[0] += (a[1] - b[1]) * (a[2] + b[2]); n[1] += (a[2] - b[2]) * (a[0] + b[0]); n[2] += (a[0] - b[0]) * (a[1] + b[1]); }); return unit(n); };
  const picture = async (u, w, h) => { const i = new Image(); i.src = u; await i.decode(); const c = document.createElement("canvas"); c.width = w; c.height = h; c.getContext("2d").drawImage(i, 0, 0, w, h); return c; };
  async function load(S) {
    start(S.w, S.h); if (S.water) pool();
    const v = [], runs = [], casts = [];
    const put = (p, col, n, plane, uv) => { const a = v.length / 11; for (const i of ears(p, plane)) v.push(...p[i], ...col, ...n, ...(uv ? uv[i] : [-1, -1])); return [a, v.length / 11 - a]; };
    for (const s of S.sheets) {
      const p = s.b[0][0], n = newell(p), side = dot(n, sub(S.eye, p[0])) < 0 ? -1 : 1, up = s.n || n.map(x => x * side);
      const put1 = ([q, c, own]) => put(q, rgb(c), own ? [0, 0, 0] : up, n);
      const run = { body: s.b.map(put1), marks: s.m.map(put1), move: s.v, born: s.t, lies: s.p === undefined && Math.abs(n[1]) > .9 ? 1 : 0, piece: s.p }; if (!s.h) runs.push(run); if (s.c) casts.push(...run.body.map(b => [...b, s.p]));
    }
    const figures = [];
    for (const f of S.figures) {
      const h = f.tall * .6, t = f.tall, q = [[-h, -.05 * t, 0], [h, -.05 * t, 0], [h, 1.15 * t, 0], [-h, 1.15 * t, 0]], poses = [], painted = [];
      for (const u of f.poses) { const c = await picture(u, POSE, POSE), g = c.getContext("2d"); if (S.water) { const x = texture(gl.RGBA8, POSE, POSE, gl.LINEAR); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, c); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); painted.push(x); }
        g.globalCompositeOperation = "source-in"; g.fillStyle = "#fff"; g.fillRect(0, 0, POSE, POSE); g.globalCompositeOperation = "destination-over"; g.fillStyle = "#000"; g.fillRect(0, 0, POSE, POSE);
        const x = texture(gl.R8, POSE, POSE, gl.LINEAR); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RED, gl.UNSIGNED_BYTE, c); poses.push(x); }
      figures.push({ run: put(q, [0, 0, 0], [0, 0, 1], [0, 0, 1], [[0, 1], [1, 1], [1, 0], [0, 0]]), poses, painted, tall: t, casts: f.casts });
    }
    const wide = S.w + 2 * S.more, back = await picture(S.sky, wide, S.h), sky = texture(gl.RGBA8, wide, S.h, gl.LINEAR); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, back);
    for (const l of S.lamps) { l.B = unit(cross(Math.abs(l.aim[1]) < .9 ? [0, 1, 0] : [0, 0, 1], l.aim)); l.A = cross(l.B, l.aim); if (l.shadows) l.map = depthMap(LM); }
    return { S, runs, casts, figures, sky, wide, b: buffer(v), sun: depthMap(SM), shades: "" };
  }

  // ------------------------------------------------------------------ painting
  function project(S, c, p) { const a = S.yaw + c[3] * Math.PI / 180, x = p[0] - c[0], y = p[1] - S.eye[1] - c[1], z = p[2] - c[2], d = x * Math.sin(a) + z * Math.cos(a), m = S.f * c[4] / d; return [S.cx + m * (x * Math.cos(a) - z * Math.sin(a)), S.horizon - m * y]; }
  // one picture for a place and its layers, which are cut from it. Under water the layers are not a part of the picture: each one is painted (over)
  const wetness = (R, now) => R.S.water && now[now.length - 2] > .003 ? now[now.length - 2] : 0;
  function draw(R, now, over, canvases) {
    const count = 6 * R.S.loose.length, let_ = i => [R.S.loose[i], loose.slice(6 * i, 6 * i + 6)];
    const loose = count ? now.slice(-count - R.S.live, R.S.live ? -R.S.live : undefined) : []; if (count) now = [...now.slice(0, -count - R.S.live), ...(R.S.live ? now.slice(-R.S.live) : [])];
    const live = R.S.live ? now.slice(-R.S.live) : [0], level = i => live.length > 1 ? live[1 + i] : 1; if (R.S.live) now = now.slice(0, -R.S.live);      // how much everything leans, and the level of each lamp
    const { S, runs, casts, figures } = R, W = S.w, H = S.h, c = now.slice(0, 5), poses = figures.map((_, i) => now.slice(5 + 4 * i, 9 + 4 * i)), rest = now.slice(5 + 4 * figures.length), time = now[now.length - 1], wet = wetness(R, live), cuts = [...new Set(canvases.map(q => q.cut).filter(q => q))], both = on => gl.drawBuffers([gl.COLOR_ATTACHMENT0, on ? gl.COLOR_ATTACHMENT1 : gl.NONE]);
    const shade = poses.map(p => wet ? [p[0], Math.round(p[1] * 30) / 30, p[2], p[3]] : p), thrown = `${shade.filter((_, i) => figures[i].casts).join(" ")} ${loose}`;      // what floats goes up and down in every frame: its shadow follows it in steps of 3 cm
    const attrs = () => { gl.bindBuffer(gl.ARRAY_BUFFER, R.b); [[0, 3, 0], [1, 3, 12], [2, 3, 24], [3, 2, 36]].forEach(([i, n, o]) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, 44, o); }); };
    const plain = b => { gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0); [1, 2, 3].forEach(i => gl.disableVertexAttribArray(i)); };
    const light = { U: S.u, V: S.v, L: S.sun, mid: S.mid, wide: S.half };
    gl.disable(gl.SCISSOR_TEST); gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.depthFunc(gl.LEQUAL);
    if (R.shades !== `at ${thrown}`) {                                            // the maps of shadows, only when somebody moved
      const throwers = (prog, values) => { bind(1, P.white); use(prog, { ...values, pose: 1, move: [0, 0, 0] }); loosen(prog, STAY.slice(3), STAY); let on = -1;
        for (const [a, n, p = -1] of casts) { if (p !== on) { if (p < 0) { loosen(prog, STAY.slice(3), STAY); use(prog, { move: [0, 0, 0] }); } else { const [o, q] = let_(p); loosen(prog, o, q); use(prog, { move: q.slice(0, 3) }); } on = p; } gl.drawArrays(gl.TRIANGLES, a, n); }
        loosen(prog, STAY.slice(3), STAY);
        figures.forEach((f, i) => { if (!f.casts) return; bind(1, f.poses[poses[i][3]]); use(prog, { move: shade[i].slice(0, 3) }); gl.drawArrays(gl.TRIANGLES, ...f.run); }); };
      attrs(); const into = m => { gl.bindFramebuffer(gl.FRAMEBUFFER, m.f); gl.viewport(0, 0, m.n, m.n); gl.clear(gl.DEPTH_BUFFER_BIT); };
      into(R.sun); throwers(P.sun, light);
      for (const l of S.lamps) if (l.map) { into(l.map); throwers(P.lamp, { at: l.at, A: l.A, B: l.B, C: l.aim, reach: l.reach }); }
      R.shades = `at ${thrown}`;
    }
    const eye = { eye: [S.eye[0] + c[0], S.eye[1] + c[1], S.eye[2] + c[2]], yaw: S.yaw + c[3] * Math.PI / 180, cam: [2 * S.f * c[4] / W, 2 * S.f * c[4] / H, 2 * S.cx / W - 1, 1 - 2 * S.horizon / H] };
    const box = over ? [Math.max(0, rest[1] - 8), Math.max(0, H - rest[4] - 8), Math.max(1, rest[3] - rest[1] + 16), Math.max(1, rest[4] - rest[2] + 16)] : null;
    const all = gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT | gl.STENCIL_BUFFER_BIT, nth = canvases[0].nth, wide = box && [box[0] & -64, box[1] & -64, (box[2] + 191) & -64, (box[3] + 191) & -64];      // it is kept, so a little more than the box is painted: a thing that rocks stays inside
    // what does not change while only the water moves is painted once: everything dry, and the mirror without figures
    const same = wet ? `${R.id = R.id || (P.ids = (P.ids || 0) + 1)} ${c} ${live.slice(0, -2)} ${S.sheets.some(s => s.v) ? time : S.sheets.filter(s => s.t !== undefined && s.t <= time).length} ${thrown}` : "", dry = wet ? P.dry[nth] = P.dry[nth] || layer(W, H) : null, key = `${same} ${over ? [rest[0], wide] : ""} ${cuts}`;
    const fresh = !wet || dry.key !== key;
    gl.bindFramebuffer(gl.FRAMEBUFFER, P.ms); both(cuts.length); gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 0); gl.stencilMask(255); if (fresh) gl.clear(all);
    if (wide) { gl.enable(gl.SCISSOR_TEST); gl.scissor(...wide); }
    bind(0, R.sun.map); S.lamps.forEach((l, i) => { if (l.map) bind(2 + i, l.map.map); }); for (let i = S.lamps.length; i < 6; i++) bind(2 + i, P.white);
    const six = f => { const a = S.lamps.map(f).flat(); while (a.length < 18) a.push(0); return a; };
    attrs(); if (fresh) use(P.depth, { ...eye, mirror: [0, 0], sway: live[0] });
    const lit = wet ? P.main : P.fast; const paints = { ...light, ...eye, map: 0, lm0: 2, lm1: 3, lm2: 4, lm3: 5, lm4: 6, lm5: 7, key: rgb(S.key), blue: rgb(S.blue), ember: rgb(S.ember), peach: rgb(S.peach), veil: rgb(S.veil), veiled: S.veiled, air: rgb(S.air), aired: S.aired, bias: .0048 / S.half[2], soften: .0154, nearer: over ? rest[0] : 0, whole: wet && over ? 1 : 0, mirror: [0, 0], sway: live[0],
      lamps: S.lamps.length, lat: six(l => l.at), lcol: six(l => rgb(l.color)), lA: six(l => l.A), lB: six(l => l.B), lC: six(l => l.aim), lpar: six((l, i) => [l.reach, l.power * level(i), l.map ? 1 : 0]), cuts: [0, 1, 2, 3].map(i => cuts[i] || 0) };
    const sheets = (prog, bare) => {                                           // bare: only the depth, so that then only what is seen is lit
    if (bare) gl.colorMask(false, false, false, false);
    gl.enable(gl.STENCIL_TEST); gl.enable(gl.POLYGON_OFFSET_FILL); let id = 0;
    let slid = false; const slide = d => gl.uniform3fv(prog.where.slide[0], d);
    slide([0, 0, 0]); loosen(prog, STAY.slice(3), STAY); let on = -1;
    for (const r of runs) {                                                      // marks are paint: they go where their sheet has been painted, and never compete with it for depth
      if (r.born > time) continue;
      if (prog.where.lies) gl.uniform1i(prog.where.lies[0], r.lies);         // it is floor
      if (r.move) { const [x, y, z, loop] = r.move, v = Math.hypot(x, y, z), k = v ? (v * time) % loop / v : 0; slide([x * k, y * k, z * k]); slid = true; } else if (slid) { slide([0, 0, 0]); slid = false; }
      if ((r.piece ?? -1) !== on) { on = r.piece ?? -1; if (on < 0) { loosen(prog, STAY.slice(3), STAY); if (!r.move) slide([0, 0, 0]); } else { const [o, q] = let_(on); loosen(prog, o, q); slide(q.slice(0, 3)); } }
      if (++id > 254) { id = 1; gl.clear(gl.STENCIL_BUFFER_BIT); }
      gl.stencilFunc(gl.ALWAYS, id, 255); gl.stencilOp(gl.KEEP, gl.KEEP, gl.REPLACE); let k = 0;
      for (const [a, n] of r.body) { gl.polygonOffset(-k * 0.02, -k++ * 4); gl.drawArrays(gl.TRIANGLES, a, n); }
      if (bare) continue;
      gl.stencilFunc(gl.EQUAL, id, 255); gl.stencilOp(gl.KEEP, gl.KEEP, gl.KEEP); gl.disable(gl.DEPTH_TEST); for (const [a, n] of r.marks) gl.drawArrays(gl.TRIANGLES, a, n); gl.enable(gl.DEPTH_TEST);
    }
    gl.disable(gl.STENCIL_TEST); gl.disable(gl.POLYGON_OFFSET_FILL); if (bare) { gl.colorMask(true, true, true, true); gl.clear(gl.STENCIL_BUFFER_BIT); }
    };
    if (fresh) sheets(P.depth, true);
    use(lit, paints); if (fresh) sheets(lit);
    if (wet) {
      gl.disable(gl.SCISSOR_TEST); if (fresh) { pour(P.ms, dry.f, W, H, gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); dry.key = key; }
      const mirrored = `${same} ${wet}`, whole = `${mirrored} ${now.slice(0, 5 + 4 * figures.length)}`, [w, h] = [W >> 1, H >> 1];
      if (P.mirror.key !== whole) {                                              // the mirror: the place upside down under the level of the water. Its layers share it
        if (P.still.key !== mirrored) { gl.bindFramebuffer(gl.FRAMEBUFFER, P.still.f); gl.viewport(0, 0, w, h); gl.clear(all); use(P.main, { mirror: [1, wet], nearer: 0, whole: 0 }); sheets(P.main); P.still.key = mirrored; }
        pour(P.still.f, P.mirror.f, w, h, gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.bindFramebuffer(gl.FRAMEBUFFER, P.mirror.f); gl.viewport(0, 0, w, h);
        figures.forEach((f, i) => { if (!f.painted.length) return; bind(1, f.painted[poses[i][3]]); use(P.folk, { ...eye, pose: 1, move: poses[i].slice(0, 3), mirror: [1, wet], key: rgb(S.key) }); gl.drawArrays(gl.TRIANGLES, ...f.run); });
        P.mirror.key = whole;
      }
      pour(dry.f, P.ff, W, H, gl.COLOR_BUFFER_BIT); gl.bindFramebuffer(gl.FRAMEBUFFER, P.ff); gl.viewport(0, 0, W, H); gl.clear(gl.DEPTH_BUFFER_BIT); if (box) { gl.enable(gl.SCISSOR_TEST); gl.scissor(...box); } plain(P.grid);
      bind(8, dry.c); bind(9, R.sky); bind(10, dry.d); bind(11, P.mirror.c); bind(0, R.sun.map);
      const feet = poses.map((p, i) => [p[0], p[2], figures[i].tall * .15, 0]).filter((p, i) => poses[i][1] < wet && poses[i][1] + figures[i].tall > wet).slice(0, 8).flat(), people = feet.length / 4; while (feet.length < 32) feet.push(0);
      use(P.water, { ...light, ...eye, map: 0, img: 8, sky: 9, deep: 10, glass: 11, wide: S.half, color: rgb(S.water.color), foam: rgb(S.water.foam), key: rgb(S.key), blue: rgb(S.blue), veil: rgb(S.veil), air: rgb(S.air), haze: rgb(S.haze), veiled: S.veiled, aired: S.aired, bias: .0048 / S.half[2],
        size: [W, H], flow: S.water.flow, turn: [S.more + Math.tan(c[3] * Math.PI / 180) * S.f, R.wide, 0, 1 - S.horizon / H], murky: S.water.murky, time: live[live.length - 1], nearer: over ? rest[0] : 0, rain: S.water.rain, level: wet, swell: S.water.swell, fan: 1.3 * W / S.f, people, feet });
      gl.drawArrays(gl.TRIANGLES, 0, P.cells);
      if (!over) { pour(dry.f, P.ff, W, H, gl.DEPTH_BUFFER_BIT); gl.bindFramebuffer(gl.FRAMEBUFFER, P.ff); }      // for the halos
    }
    if (!over && S.lamps.some(l => l.halo)) {
      if (!wet) both(false); plain(P.square); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.depthMask(false);
      for (const [i, l] of S.lamps.entries()) if (l.halo) { use(P.halo, { ...eye, at: l.at, size: l.halo, tone: rgb(l.color), power: l.power * level(i) }); gl.drawArrays(gl.TRIANGLES, 0, 6); }
      gl.disable(gl.BLEND); gl.depthMask(true);
    }
    gl.disable(gl.SCISSOR_TEST);
    if (!wet) pour(P.ms, P.ff, W, H, gl.COLOR_BUFFER_BIT);
    if (cuts.length) { gl.bindFramebuffer(gl.READ_FRAMEBUFFER, P.ms); gl.readBuffer(gl.COLOR_ATTACHMENT1); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, P.mf); gl.blitFramebuffer(0, 0, W, H, 0, 0, W, H, gl.COLOR_BUFFER_BIT, gl.NEAREST); gl.readBuffer(gl.COLOR_ATTACHMENT0); }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.disable(gl.DEPTH_TEST);
    const a = project(S, [0, 0, 0, 0, 1], S.focus), b = project(S, c, S.focus);  // the crayon travels with the place: still on the screen, it would look like a dirty glass
    plain(P.quad); bind(8, P.flat); bind(9, R.sky); bind(10, P.mask);
    for (const { el, bare, cut, box } of canvases) {
      gl.clear(gl.COLOR_BUFFER_BIT);
      if (box) { gl.enable(gl.SCISSOR_TEST); gl.scissor(box[0] ? box[0] + 6 : 0, box[1] ? box[1] + 6 : 0, Math.max(1, box[2] - 12), Math.max(1, box[3] - 12)); }      // the crayon moves each point some px: at the edge it would take nothing
      use(P.post, { img: 8, sky: 9, mask: 10, layer: [0, 1, 2, 3].map(i => cut && cuts.indexOf(cut) === i ? 1 : 0), size: [W, H], slide: [b[0] - a[0], a[1] - b[1]], turn: [S.more + Math.tan(c[3] * Math.PI / 180) * S.f, R.wide, cut || over || bare ? 0 : 1], whole: wet && over ? 1 : 0 });
      gl.drawArrays(gl.TRIANGLES, 0, 3); gl.disable(gl.SCISSOR_TEST);
      const g = el.getContext("2d"); g.clearRect(0, 0, el.width, el.height); g.drawImage(own, 0, own.height - el.height, el.width, el.height, 0, 0, el.width, el.height); el.shown = el.dataset.now;
    }
  }
  function paint() {
    const same = new Map(), count = new Map();
    for (const el of document.querySelectorAll("canvas.vf-place")) {
      const R = places[el.dataset.place], scene = el.closest(".vf-scene"), nth = count.get(scene) || 0; count.set(scene, nth + 1);
      if (!R || !R.S || el.shown === el.dataset.now || (scene && scene.style.display === "none") || el.closest('g[opacity="0"]')) continue;      // what nobody sees is painted when it is seen: all of a long video at once is half a minute, and HyperFrames waits 45 s for a page
      const now = el.dataset.now.split(" ").map(Number), over = el.dataset.over === "1", bare = el.dataset.bare === "1", at = 5 + 4 * R.S.figures.length, H = R.S.h;
      const [cut, x0, y0, x1, y1] = over ? now.slice(at, at + 5) : [0], box = over ? [Math.max(0, x0 - 8), Math.max(0, H - y1 - 8), Math.max(1, x1 - x0 + 16), Math.max(1, y1 - y0 + 16)] : null;
      if (over && wetness(R, now)) { draw(R, now, true, [{ el, bare, cut: 0, box, nth }]); continue; }
      const place = over ? [...now.slice(0, at), ...now.slice(at + 5)] : now, key = `${el.dataset.place} ${place}`;
      if (!same.has(key)) same.set(key, { R, place, canvases: [] });
      same.get(key).canvases.push({ el, bare, cut, box, nth });
    }
    for (const { R, place, canvases } of same.values()) {
      const far = [...new Set(canvases.map(q => q.cut).filter(q => q))];
      for (let i = 0; i < Math.max(1, far.length); i += 4) draw(R, place, false, canvases.filter(q => q.cut ? far.slice(i, i + 4).includes(q.cut) : !i));
    }
  }
  const api = { paint, add(key, S) { places[key] = {}; waiting.push(load(S).then(R => { places[key] = R; })); api.ready = Promise.all(waiting).then(() => { paint(); document.documentElement.dataset.places = "ready"; }); (window.__hf = window.__hf || {}).buildReady = { ...(window.__hf.buildReady || {}), vfPlaces: api.ready }; } };
  return api;
})();
