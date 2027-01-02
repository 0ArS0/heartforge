// The Forge as a machine: the hammer, what lifts it, the heart it beats, the metal that runs from it, the chains, the doors. Only for the page; loaded before ultimos_palco.js.
// Everything here lives in the hall's own px (the page scrolls the hall under him when he walks in place: S.scroll).
// He asks for things by the channels of his pose: para (1 = the hammer is halted, held up), porta (0 shut .. 1 open), cora (1 = the heart is on the anvil), forno / forno0..7 (lids open),
// solta (chains torn from the walls), mao (1 = the hammer's head goes with the bone B.martelo), treme (the hall shakes), apaga (every fire dies).
// Bones B.elo0 .. B.elo5, when there are any, hold the torn end of a wall chain.   Events: ['martelada', force, seconds until it lands]; pisa, baque, brado, nova... are felt by weight.
'use strict';
const Arena = {
  on: false, G: 700, MAX: 255,
  // ---------------------------------------------------------------------------------------------- what the page's own shaders need to know
  tema: {
    olho: 1.6, fogo: 1.25, fog: [0.022, 0.0225, 0.030], lua: [0, -0.6, -0.8], sol: 'vec3(.66,.74,.98)*.56', amb: 'vec3(.060,.063,.082)', tras: 'vec3(1.,.50,.22)*.42', brilho: [1.35, 0.30, 0.09], alcance: 1700, alto: 60, sombra: 340,
    pedra: [[0.20, 0.21, 0.24], [0.13, 0.13, 0.16], [0.30, 0.31, 0.34]], po: [0.30, 0.29, 0.31], faisca: [2.6, 1.15, 0.28], flocos: [1.5, 0.62, 0.20],
    chao: `vec2 c8=(floor(p/8.)+.5)*8.; float cv=canal(c8); if(cv<0.) discard; vec2 sl=vec2(p.x+24.*mod(floor(p.y/32.),2.),p.y), sq=floor(sl/vec2(48.,32.)); vec2 da=p-ONDE; float ra=length(da), aa=atan(da.x,da.y);
 b=mix(vec3(.052,.056,.070),vec3(.082,.087,.106),r)*(.74+.52*h(sq+3.))*(.90+.2*h(bl)); if(mod(sl.x,48.)<1.5||mod(p.y,32.)<1.5) b*=.42; float li=min(min(abs(ra-196.),abs(ra-208.)),abs(ra-520.)); if(li<2.5&&ns(bl*.7)>.22) b=mix(vec3(.10,.072,.040),vec3(.19,.140,.075),r); if(ra>212.&&ra<250.&&abs(sin(aa*16.))<.34) b*=1.35; if(ns(bl*.35+9.)>.66) b*=.72; if(cv<9.){ b=mix(vec3(.050,.034,.026),vec3(.092,.062,.044),r); if(mod(floor(p.x/8.)+floor(p.y/8.),4.)<1.) b*=1.7; }`,
    ceu: 'vec3(.006,.006,.008)', hora: 'vec3(.0)', disco: 'vec3(.0)', halo: 'vec3(.0)'
  },
  glsl() { // where the gutters are, and the light that comes off the metal: the same arithmetic as in catedral.py
    const A = this.A, v2 = q => 'vec2(' + q.map(k => k.toFixed(3)).join() + ')', F = A.fornos;
    return { canal: `const vec2 ONDE=${v2(A.an)}; const vec2 FORNO[8]=vec2[8](${F.map(v2).join()});
float canal(vec2 q){ vec2 d=q-ONDE; float r=length(d), m=abs(r-${A.anel.toFixed(1)})-${A.anelw.toFixed(1)}; for(int i=0;i<8;i++){ vec2 u=FORNO[i]-ONDE; float L=length(u); u/=L; float s=dot(d,u), e=abs(d.x*u.y-d.y*u.x); m=min(m,max(max(${(A.anel - 4).toFixed(1)}-s,s-L-26.),e-${A.canal.toFixed(1)})); ${A.pocas.map(p => `m=min(m,length(vec2(s-${A.anel.toFixed(1)}-${p.toFixed(3)}*(L-${A.anel.toFixed(1)}),e))-${A.poca.toFixed(1)});`).join(' ')} }
 ${A.labios.map(([x, s]) => `m=min(m,max(abs(d.x-(${x.toFixed(1)}))-${A.vala[1].toFixed(1)},max(${A.vala[0].toFixed(1)}-d.y*(${s.toFixed(1)}),d.y*(${s.toFixed(1)})-128.)));`).join(' ')} return m; }`,
      luz: `uniform vec4 uBr[8], uBi; uniform float uRolo; const vec2 FO[8]=vec2[8](${F.map(v2).join()}); const vec3 METAL=vec3(1.30,.50,.125);
vec3 luz(vec3 p, vec3 n){ p.z+=uRolo; vec3 f=uBi.xyz-p; float d=dot(f,f), s=uBi.w*(.22+.78*max(dot(n,normalize(f)),0.))*5200./(d+4200.)*(1.-smoothstep(3.0e5,6.5e5,d)); vec2 o=${v2(A.an)};
 for(int i=0;i<8;i++){ vec2 b=FO[i]-o; float L=length(b); vec2 u=b/L; float t=clamp((dot(p.xz-o,u)-${A.anel.toFixed(1)})/(L-${A.anel.toFixed(1)}),0.,1.); vec2 q=o+u*(${A.anel.toFixed(1)}+t*(L-${A.anel.toFixed(1)})); f=vec3(q.x,4.,q.y)-p; d=dot(f,f); if(d<90000.) s+=mix(uBr[i].x,uBr[i].y,t)*(.42+.58*max(dot(n,normalize(f)),0.))*430./(d+620.)*(1.-d/90000.);
  q=FO[i]-u*14.; f=vec3(q.x,40.,q.y)-p; d=dot(f,f); if(d<160000.) s+=uBr[i].z*(.15+.85*max(dot(n,normalize(f)),0.))*3400./(d+2600.)*(1.-d/160000.); }
 return METAL*s; }` };
  },

  // ---------------------------------------------------------------------------------------------- what there is
  load(A) {
    this.A = A; this.on = true; this.an = A.an;
    const raw = bytes(A.faces), inst = [], add = (peca, n) => { const first = inst.length; for (let i = 0; i < (n || 1); i++) inst.push(peca); return first; };
    this.id = { cabeca: add('cabeca'), roda: add('roda', 2), polia: add('polia', 2), peso: add('peso', 2), portaL: add('portaL'), portaR: add('portaR'), tampa: add('tampa', 8), coracao: add('coracao') };
    const W = (a, b, n, k, solta) => ({ a, b, n, k, solta }), t = s => [262 * s, 604, -260];      // where each wall chain hangs: both ends, how many links
    const L = []; for (const s of [1, -1]) { L.push(W(t(s), [690 * s, 418, -182], 18, 1.0, true), W([262 * s, 604, -296], [474 * s, 426, -588], 15, 1.0, true), W([306 * s, 424, -612], [450 * s, 424, -606], 7, 1.0, true)); }
    for (const s of [1, -1]) L.push(W([332 * s, 628, -260], null, 9), W([196 * s, 628, -262], null, 4));
    this.corr = L.map(c => ({ ...c, id: add('elo', c.n) })); this.PASSO = 29.4;
    this.subida = [0, 1].map(() => { const n = 25; return { n, id: add('elo', n) }; });      // the chain of each side: hammer, over the wheel, counterweight
    this.rasgo = [0, 1].map(() => ({ n: 7, id: add('elo', 7) }));                            // what is left hanging when the head is torn away
    this.n = inst.length; if (this.n > this.MAX) throw new Error('catedral: ' + this.n + ' peças');
    const buf = new Uint8Array(inst.reduce((a, p) => a + A.pecas[p].n * 14, 0)); let at = 0;
    this.fixo = inst.map((p, i) => { const q = A.pecas[p], s = raw.slice(q.de * 14, (q.de + q.n) * 14); for (let k = 0; k < q.n; k++) s[k * 14 + 6] = i; buf.set(s, at); at += s.length; const h = DATA.half; return { px: q.px / (DATA.escala || 1), t: [0, 1, 2].map(k => (k === 1 ? 0 : h * q.px) + q.o[k] - q.piv[k]) }; });
    const nc = A.pecas.cabeca.n * 14; this.cabeca = voxels(buf.slice(0, nc)); this.malha = voxels(buf.slice(nc)); this.ossos = new Float32Array(this.n * 12); this.tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, this.tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, 3, this.n, 0, gl.RGBA, gl.FLOAT, this.ossos);
    for (const q of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, q, gl.NEAREST);
    // ---- the gutters: one line of cells each, and a ring that feeds them
    const DX = this.DX = 8, [ax, az] = this.an; this.cal = A.fornos.map(([x, z]) => {
      const X = x - ax, Z = z - az, D = Math.hypot(X, Z), u = [X / D, Z / D], n = Math.floor((D + 20 - A.anel) / DX), c = { u, D, n, b: [], w: [], h: new Float64Array(n), q: new Float64Array(n + 1), v: new Float64Array(n + 1), off: new Float64Array(n), ang: Math.atan2(u[0], u[1]) };
      for (let i = 0; i < n; i++) { const s = A.anel + (i + 0.5) * DX, t = clamp((s - A.anel) / (D - A.anel), 0, 1); let w = A.canal, b = 10 + 20 * t; for (const p of A.pocas) { const e = Math.abs(s - A.anel - p * (D - A.anel)); if (e < A.poca) { w = Math.max(w, Math.sqrt(A.poca * A.poca - e * e)); b += 10 * ease(A.poca, A.poca - 12, e); } } c.w.push(2 * w); c.b.push(-b); } return c;
    });
    const M = this.M = 80; this.an0 = { h: new Float64Array(M), v: new Float64Array(M), off: new Float64Array(M), dx: 2 * Math.PI * A.anel / M };
    this.vala = A.labios.map(([x, s]) => ({ x, s, h: new Float64Array(10), cel: Math.round(((Math.atan2(x, s * Math.sqrt(A.anel * A.anel - x * x)) / (2 * Math.PI)) * M + M) % M) }));
    // every 8 px square that holds metal, and where it takes its level from
    this.cel = []; for (let i = -100; i < 100; i++) for (let j = -60; j < 90; j++) {
      const x = (i + 0.5) * 8, z = (j + 0.5) * 8, dx = x - ax, dz = z - az, r = Math.hypot(dx, dz); if (r > 860) continue; let best = null;
      const ve = this.vala.findIndex(q => Math.abs(dx - q.x) < A.vala[1] && dz * q.s > A.vala[0] && dz * q.s < A.anel - 14); if (ve >= 0) { this.cel.push({ x, z, vala: ve, s: (dz * this.vala[ve].s - A.vala[0]) / 8, e: dx - this.vala[ve].x, dir: [0, this.vala[ve].s] }); continue; }
      this.cal.forEach((c, k) => { const s = dx * c.u[0] + dz * c.u[1], e = dx * c.u[1] - dz * c.u[0], i = (s - A.anel) / DX - 0.5; if (s < A.anel - 4 || s > c.D + 24) return; const n = clamp(Math.round(i), 0, c.n - 1), pool = A.pocas.some(p => Math.hypot(s - A.anel - p * (c.D - A.anel), e) < A.poca); if (Math.abs(e) < A.canal || pool) if (!best || Math.abs(e) < Math.abs(best.e)) best = { x, z, k, s: clamp(i, 0, c.n - 1.001), e, w: c.w[n] / 2, dir: c.u }; });
      if (!best || r < A.anel + A.anelw) { if (Math.abs(r - A.anel) < A.anelw) best = { x, z, k: -1, s: ((Math.atan2(dx, dz) / (2 * Math.PI)) * M + M) % M, e: r - A.anel, w: A.anelw, dir: [dz / r, -dx / r] }; } if (best) this.cel.push(best);
    }
    // ---- boxes: the metal, the drops, what broke off him
    this.CUBOS = this.cel.length + 1500; this.pCubo = program(`layout(location=0) in vec3 aC; layout(location=1) in vec3 aH; layout(location=2) in vec4 aQ; layout(location=3) in vec4 aT; uniform mat4 uVP; uniform float uRolo; out vec3 vPos,vN,vRest; flat out vec4 vT,vQ;
vec3 gira(vec3 v, vec4 q){ return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v); }
void main(){ int f=gl_VertexID/6, k=gl_VertexID%6, ax=f/2; float s=(f&1)==0?1.:-1.; vec2 c=vec2((k==1||k==3||k==4)?1.:-1.,(k==2||k==4||k==5)?1.:-1.); vec3 p=vec3(0), n=vec3(0); p[ax]=s; n[ax]=s; p[(ax+1)%3]=c.x; p[(ax+2)%3]=c.y; vRest=p*aH; p*=aH; if(aT.x<0.){ p=gira(p,aQ); n=gira(n,aQ); } vPos=p+aC; vPos.z-=uRolo; vN=n; vT=aT; vQ=aQ; gl_Position=uVP*vec4(vPos,1); }`,
      `in vec3 vPos,vN,vRest; flat in vec4 vT,vQ; out vec4 o; uniform vec3 uHide; ${SH}${LIT}${FIELD}
void main(){ vec3 n=normalize(vN), c; if(vT.x>=0.&&vPos.y>6.){ vec2 to=normalize(uHide.xy-uEye.xz), dd=vPos.xz-uEye.xz; float al=dot(dd,to); if(al<uHide.z-40.&&abs(dd.x*to.y-dd.y*to.x)<60.+al*.36&&vT.w>=0.) discard; } if(vT.x<0.){ vec3 b=pow(max(vT.yzw,0.),vec3(2.2)), v=normalize(uEye-vPos), m; b*=.8+.5*h(floor(vRest.xy/2.)+floor(vRest.z/2.)*7.); float s=shadow(vPos,n); vec3 l=${this.tema.amb}*(.78+.34*n.y)+max(dot(n,uL),0.)*s*${this.tema.sol}; l+=luz(vPos,n)+heart(vPos,n); m=normalize(v+uL); c=b*l*1.7+(b*.7+.03)*pow(max(dot(n,m),0.),22.)*s*1.4; float q=-1.-vT.x; c+=vec3(1.5,.34,.04)*q*q*step(.45,h(floor(vRest.xz/1.5)+9.))*.8; o=vec4(tone(fogged(c,vPos,1500.)),1); return; }
 vec3 w=vec3(vPos.x,vPos.y,vPos.z+uRolo); float t=vT.x; if(vT.w>.5){ vec2 px=floor(w.xz/2.)*2.+1.; float s=dot(px,vQ.xy)-vQ.z, e=dot(px,vec2(vQ.y,-vQ.x)); float a=ns(vec2(s/17.,e/8.)), b2=ns(vec2(s/6.,e/4.)+31.); float skin=smoothstep(.42,.60,a*.72+b2*.28); t=mix(t,t*.30,skin*clamp(1.35-vQ.w*.016,.15,1.)); t*=.90+.2*h(px); if(n.y<.5) t*=.80; }
 c=mix(vec3(.020,.012,.012),vec3(.62,.045,.006),smoothstep(.10,.42,t)); c=mix(c,vec3(1.7,.34,.035),smoothstep(.38,.78,t)); c=mix(c,vec3(2.5,.86,.13),smoothstep(.78,1.25,t)); c+=vec3(.05,.05,.06)*(luz(vPos,n)+.3)*(1.-smoothstep(.1,.5,t)); o=vec4(tone(fogged(c,vPos,2200.)),1); }`);
    this.vCubo = (() => { const vao = gl.createVertexArray(), b = gl.createBuffer(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, this.CUBOS * 56, gl.DYNAMIC_DRAW); [[3, 0], [3, 12], [4, 24], [4, 40]].forEach(([n, o], i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, 56, o); gl.vertexAttribDivisor(i, 1); }); gl.bindVertexArray(null); return { vao, b, a: new Float32Array(this.CUBOS * 14) }; })();
    // it has been working for ages: let it run before anybody looks, and keep that
    this.zero(); this.mudo = true; for (let i = 0; i < 46 * 60; i++) this.step(1 / 60, null, {}, {}); for (let i = 0; i < 6000 && !(this.m.fase === 'sobe' && this.m.y > this.BAIXO + 40); i++) this.step(1 / 120, null, {}, {}); this.mudo = false; this.guarda = JSON.stringify(this.tudo());
  },
  get BAIXO() { return this.A.topo + 30; }, ALTO: 274, HC: 46,                                 // the underside of the head when it touches the heart; held up; half the head's height
  zero() {
    this.m = { y: this.ALTO, v: 0, q: this.ALTO, vq: 0, fase: 'espera', t: 0, g: this.G, treme: 0, forca: 1, mao: 0 }; this.co = { h: 1, v: 0, calor: 1, bate: 0 }; this.massa = 0; this.fx = new Array(8).fill(0); this.gotas = []; this.manchas = []; this.pecas = []; this.relogio = 0; this.ab = 0; this.luzBi = 1; this.ang = [0, 0]; this.cal.forEach(c => { c.h.fill(3); c.v.fill(0); }); this.an0.h.fill(4); this.an0.v.fill(0); this.vala.forEach(c => c.h.fill(2));
    for (const c of this.corr) { c.p = []; for (let i = 0; i <= c.n; i++) { const t = i / c.n; c.p.push(c.b ? V.add(V.mix(c.a, c.b, t), [0, -150 * t * (1 - t), 0]) : V.sub(c.a, [0, t * c.n * this.PASSO, 0])); } c.q = c.p.map(v => v.slice()); } for (const c of this.rasgo) c.p = null; this.porta = 0; this.tampas = new Array(8).fill(0);
  },
  tudo() { return { m: this.m, co: this.co, massa: this.massa, fx: this.fx, ang: this.ang, cal: this.cal.map(c => [...[c.h, c.v, c.off].map(a => Array.from(a))]), an0: [this.an0.h, this.an0.v, this.an0.off].map(a => Array.from(a)), vala: this.vala.map(c => Array.from(c.h)), corr: this.corr.map(c => [c.p, c.q]), relogio: this.relogio }; },
  reset(P) { // as it was when somebody came in
    const g = JSON.parse(this.guarda); this.m = g.m; this.co = g.co; this.massa = g.massa; this.fx = g.fx; this.ang = g.ang; this.relogio = g.relogio; this.gotas = []; this.manchas = []; this.pecas = []; this.ab = 0; this.cal.forEach((c, k) => { c.h.set(g.cal[k][0]); c.v.set(g.cal[k][1]); c.off.set(g.cal[k][2]); }); this.an0.h.set(g.an0[0]); this.an0.v.set(g.an0[1]); this.an0.off.set(g.an0[2]); this.vala.forEach((c, k) => c.h.set(g.vala[k])); this.corr.forEach((c, k) => { [c.p, c.q] = g.corr[k]; }); for (const c of this.rasgo) c.p = null;
    this.porta = P && P.porta || 0; this.tampas = this.tampas.map((_, k) => Math.max(P && P.forno || 0, P && P['forno' + k] || 0)); if (P && P.para > 0.5) Object.assign(this.m, { y: this.ALTO, q: this.ALTO, v: 0, vq: 0, fase: 'espera' });
  },

  // ---------------------------------------------------------------------------------------------- one instant
  step(h, S, B, P) {
    const g = (c, d) => P[c] === undefined ? d : P[c], r = this.r || (this.r = (a, b) => a + (b - a) * Math.random()); this.relogio += h; this.rolo = S ? S.scroll : 0; this.S = S;
    const para = g('para', 0) > 0.5, mao = g('mao', 0) > 0.5 && B.martelo, treme = clamp(g('treme', 0), 0, 1), apaga = this.apaga = clamp(g('apaga', 0), 0, 1), cora = this.cora = clamp(g('cora', 1), 0, 1);
    this.martelo(h, para || apaga > 0.5, mao ? B.martelo : null, cora); this.metal(h, apaga); this.balanca(h, g('solta', 0), treme, B); this.cai(h);
    if (treme > 0.01 && S) { S.shake = Math.max(S.shake, 2.6 * treme); if (Math.random() < 9 * h * treme) this.farelo(1); } this.ab *= Math.pow(0.05, h);
    // the doors are heavy: they come late, and grind
    const alvo = clamp(g('porta', 0), 0, 1), d = alvo - this.porta; this.porta += clamp(d, -h * 0.9, h * 0.9); if (S && Math.abs(d) > 0.0005 && Math.random() < 40 * h) for (const s of [1, -1]) { const a = this.porta * 100 * rad, e = r(20, 100), z = this.A.porta.z + Math.sin(a) * e; this.po([s * (100 - Math.cos(a) * e), 2, z], 0.09, 5); }
    for (let k = 0; k < 8; k++) { const quer = Math.max(g('forno', 0), g('forno' + k, 0), 0.30 * ease(2500, 9000, this.fx[k])) * (1 - apaga), e = quer - this.tampas[k]; this.tampas[k] += clamp(e, -h * 1.1, h * 2.4); if (S && this.tampas[k] > 0.35 && Math.random() < 7 * h * this.tampas[k]) { const [x, z] = this.A.fornos[k], u = this.cal[k].u; put({ p: [x - u[0] * 8 + r(-26, 26), r(20, 60), z - u[1] * 8 - this.rolo + r(-10, 10)], v: [-u[0] * r(20, 90), r(20, 70), -u[1] * r(20, 90)], g: -12, d: 0.985, s: r(0.9, 2.2), life: r(0.7, 1.6), a: 1, c: TM.faisca }); } }
  },
  ar: [[[-330, 940, 120], [-90, 0, -350], 120, 0.085], [[150, 940, -20], [350, 0, -430], 90, 0.065], [[-120, 940, 330], [60, 0, 120], 150, 0.045]],      // what little day comes down through the mountain: from, to, half width, how much
  po(p, a, n, v) { if (!this.S || this.mudo) return; for (let i = 0; i < (n || 6); i++) { const t = Math.random() * 6.28, s = (0.3 + Math.random()) * (v || 30); put({ p: [p[0] + this.r(-6, 6), p[1] + this.r(0, 5), p[2] + this.r(-6, 6) - this.rolo], v: [Math.cos(t) * s, this.r(2, 14), Math.sin(t) * s], g: 2, d: 0.95, s: this.r(7, 15), life: this.r(0.9, 2.2), a: a * 0.35, soft: true, c: TM.po }); } },
  farelo(k) { // the mountain lets go of a little of itself
    if (!this.S || this.mudo) return; const r = this.r; for (let j = 0; j < 2 * k; j++) { const x = r(-420, 420), z = r(-520, 120), y = r(330, 520); for (let i = 0; i < 5; i++) put({ p: [x + r(-6, 6), y + r(0, 30), z + r(-6, 6) - this.rolo], v: [r(-3, 3), r(-30, 0), r(-3, 3)], g: 330, d: 0.998, s: r(1, 3), life: r(1.1, 1.6), a: 1, c: any(TM.pedra) }); put({ p: [x, y, z - this.rolo], v: [0, -46, 0], g: 20, d: 0.99, s: 14, life: 2, a: 0.05, soft: true, c: TM.po }); }
  },

  // ---- the hammer. y = its underside; q = where the chain would hold it (the wheel, the gears and the counterweights are all at q); a chain only pulls
  martelo(h, para, osso, cora) {
    const m = this.m, c = this.co, A = this.A, SOLO = A.topo, H0 = cora > 0.5 ? 30 : 0, SOBE = 92; m.t += h; const taut = m.y - m.q < 0.02;
    if (osso) { m.mao = 1; m.q += (this.ALTO + 40 - m.q) * h; m.vq = 0; m.osso = osso; this.rasga(h); this.coracao(h, 1e9, 0, cora); return; }
    if (m.mao) { Object.assign(m, { mao: 0, y: this.ALTO, q: this.ALTO, v: 0, vq: 0, fase: 'espera', t: 0 }); for (const c of this.rasgo) c.p = null; }
    const contato = () => {
      const pen = SOLO + H0 - m.y; if (pen > 0) { const k = H0 ? 760 : 5200, a = k * pen - (H0 ? 30 : 60) * m.v; m.v += Math.max(0, a) * h; if (m.fase === 'cai') { m.fase = 'bate'; m.t = 0; this.impacto(Math.abs(m.v) / 500 * 1, cora); } if (m.y < SOLO + 4) { m.y = SOLO + 4; m.v = Math.max(0, m.v); } }
    };
    if (m.fase === 'sobe') { const quer = SOBE * ease(0, 0.45, m.t) * (1 - 0.86 * ease(this.ALTO - 16, this.ALTO, m.q)) * (1 + 0.16 * Math.sin(m.q * 21 / 60)); m.vq += (quer - m.vq) * Math.min(1, 9 * h); m.q += m.vq * h; m.v += -this.G * h; m.y += m.v * h; contato(); if (m.y <= m.q) { if (m.v < m.vq - 30) { this.tranco(0.5); } m.y = m.q; m.v = m.vq; } if (m.q >= this.ALTO - 0.4) { m.q = m.y = this.ALTO; m.v = m.vq = 0; m.fase = 'espera'; m.t = 0; this.tranco(0.35); } }
    else if (m.fase === 'espera') { m.y = m.q; m.v = m.vq = 0; if (m.t > 0.42 && !para) this.solta(1); }
    else { // let go: it falls with everything it drags; when it stops, the rest goes on for a moment and the chain hangs loose
      const livre = m.fase === 'cai'; if (livre && m.y <= m.q + 0.02) { m.v -= m.g * h; m.y += m.v * h; m.q = m.y; m.vq = m.v; } else { m.v -= this.G * h; m.y += m.v * h; m.vq += (m.vq < 0 ? 1900 : 420) * h; m.q += m.vq * h; if (m.q > m.y) { m.q = m.y; if (m.vq > 40) this.tranco(m.vq / 220); m.vq = Math.min(m.vq, m.v) * 0.2; } }
      contato(); if (m.fase === 'bate' && m.t > 0.85 && Math.abs(m.v) < 30) { m.fase = 'sobe'; m.t = 0; m.vq = 0; }
    }
    m.treme *= Math.pow(0.02, h); this.coracao(h, m.y - SOLO, m.v, cora);
  },
  solta(f, em) { const m = this.m; m.fase = 'cai'; m.t = 0; m.forca = f; m.y = m.q = Math.max(m.y, this.BAIXO + 20); m.v = m.vq = 0; const d = m.y - this.BAIXO; m.g = em ? 2 * d / (em * em) : this.G * Math.max(1, f); this.tranco(0.25); },
  tranco(a) { this.m.treme = Math.min(1.4, this.m.treme + a); },
  coracao(h, teto, v, cora) { // soft metal: pressed it spreads, freed it comes back, and shivers
    const c = this.co, top = teto / 30; c.bate += h * 0.9; const pulso = 0.05 * Math.pow(Math.max(0, Math.sin(c.bate * 6.28)), 6), quer = 1 + pulso; c.v += (quer - c.h) * 190 * h; c.v *= Math.exp(-5.5 * h); c.h += c.v * h; if (c.h > 1.22) { c.h = 1.22; c.v *= -0.3; } if (c.h > top) { c.h = Math.max(0.24, top); if (c.v > 0) c.v = Math.min(c.v, v / 30); } c.calor += (0.72 + 2 * pulso - c.calor) * h * 0.5; if (cora < 0.5) c.calor *= Math.pow(0.2, h);
  },
  impacto(f, cora) { // f ~ 1 when it falls from the top by itself
    const r = this.r, m = this.m, [ax, az] = this.an, y = this.A.topo; f *= 1; m.treme = 1; this.co.calor = 1.9; if (cora > 0.5) this.massa += 330000 * Math.min(1.8, f * (0.6 + 0.4 * m.forca)); this.abala(0.8 * f);
    if (this.mudo) return; const S = this.S, p = [ax, y + 14, az - this.rolo], n = cora > 0.5 ? Math.round(44 * f * m.forca) : 0;
    for (let i = 0; i < n; i++) { const a = r(0, 6.28), e = r(0.35, 1); this.gota([ax + Math.cos(a) * 24, y + r(4, 14), az + Math.sin(a) * 18], [Math.cos(a) * 330 * e * Math.sqrt(m.forca), r(60, 300) * (1.25 - e) * Math.sqrt(m.forca) + 30, Math.sin(a) * 330 * e * Math.sqrt(m.forca)], (0.9 + 2.2 * Math.pow(Math.random(), 2.2)) * (m.forca > 1.2 ? 1.25 : 1)); }
    for (let i = 0; i < 70 * f; i++) { const a = r(0, 6.28), s = r(90, 420); put({ p: V.add(p, [Math.cos(a) * 20, r(-4, 6), Math.sin(a) * 16]), v: [Math.cos(a) * s, r(10, 190), Math.sin(a) * s], g: 460, d: 0.988, s: r(0.8, 2.0), life: r(0.3, 0.9), a: 1, c: Math.random() < 0.3 ? [3.2, 1.7, 0.6] : TM.faisca }); }
    this.po([ax, 2, az], 0.2, 8, 120); S.shake = Math.max(S.shake, 1.7 * f * m.forca); S.flash = [p[0], p[1] + 20, p[2] + 40, Math.max(S.flash[3], 1.5 * f)]; if (typeof Som !== 'undefined') { Som.play('ferro', 0.35 * m.forca, 0.45); Som.play('baque', 0.30 * m.forca, 0.5); }
  },
  rasga(h) { // the two chains it hung from, now ending in nothing
    for (const [i, c] of this.rasgo.entries()) { const top = [(i ? -1 : 1) * 45, this.A.eixo - 6, this.an[1]]; if (!c.p) { c.p = Array.from({ length: c.n + 1 }, (_, k) => V.sub(top, [0, k * this.PASSO, 0])); c.q = c.p.map((v, k) => V.add(v, [(i ? -1 : 1) * 0.10 * k, 0, -0.16 * k])); } this.fio(c, h, top, null, 4); }
  },

  // ---- chains: beads that weigh, each at one link from the next
  fio(c, h, a, b, it) {
    const P = c.p, Q = c.q, n = P.length, k = this.PASSO * (c.b ? 1 : 1); for (let i = 0; i < n; i++) { const p = P[i], q = Q[i], d = p[1] < 5 ? 0.90 : 0.9965; Q[i] = p; P[i] = [p[0] + (p[0] - q[0]) * d, p[1] + (p[1] - q[1]) * d - 900 * h * h, p[2] + (p[2] - q[2]) * d]; }
    for (let j = 0; j < it; j++) { if (a) P[0] = a.slice(); if (b) P[n - 1] = b.slice(); for (let i = 0; i < n - 1; i++) { const u = P[i], v = P[i + 1], d = [v[0] - u[0], v[1] - u[1], v[2] - u[2]], l = Math.hypot(...d) || 1, e = (l - k) / l, fu = a && !i ? 0 : 1, fv = b && i === n - 2 ? 0 : 1; if (!fu && !fv) continue; const s = e / (fu + fv); for (let x = 0; x < 3; x++) { u[x] += d[x] * s * fu; v[x] -= d[x] * s * fv; } } for (let i = 0; i < n; i++) if (P[i][1] < 5) P[i][1] = 5; } if (a) P[0] = a.slice(); if (b) P[n - 1] = b.slice();
  },
  balanca(h, solta, treme, B) { // two small steps for every one of his: a chain that stretches looks like rubber
    for (const [i, c] of this.corr.entries()) { let b = c.b; if (c.solta && solta > (i % 3) * 0.3 + 0.05) { const o = B['elo' + i]; b = o ? o.t : null; if (!c.foi && !o) { c.foi = true; for (let k = c.n - 3; k <= c.n; k++) c.q[k] = V.add(c.q[k], [0, 1.2, 0]); } } else c.foi = false;
      if (treme > 0.01 || this.ab > 0.01) for (let k = 1; k < c.p.length; k++) if (Math.random() < 0.3) { const a = (treme * 0.16 + this.ab * 0.05); c.q[k][0] += this.r(-a, a); c.q[k][2] += this.r(-a, a); c.q[k][1] += this.r(-a, a); } const no = B['elo' + i] && b ? 14 : 8; for (let j = 0; j < 2; j++) this.fio(c, h / 2, c.a, b, no); }
  },
  abala(w) { this.ab = Math.min(3, this.ab + w); for (const c of this.corr || []) { const a = this.r(0, 6.28), s = 0.10 * w; for (let k = 1; k < c.p.length; k++) { const q = Math.sin(Math.PI * k / c.p.length * (c.b ? 1 : 0.5)) * s; c.q[k][0] += Math.cos(a) * q; c.q[k][2] += Math.sin(a) * q; c.q[k][1] += q * 0.8; } } for (const c of this.cal) for (let i = 1; i < c.n; i++) c.v[i] += this.r(-10, 10) * w; if (w > 0.7 && !this.mudo) this.farelo(Math.round(w)); },

  // ---- molten metal: water that is thick. Each gutter is a row of cells: depth, and the speed between one and the next
  metal(h, apaga) {
    const DX = this.DX, a = this.an0, M = this.M, G = 900, sai = Math.min(this.massa, (this.massa * 0.62 + 4000) * h) * 1; this.massa -= sai; this.jorro = (this.jorro || 0) + ((sai / h) - (this.jorro || 0)) * Math.min(1, 7 * h); const parte = sai / this.vala.length, WA = 2 * this.A.anelw;
    for (const c of this.vala) { // the ditch under each lip passes on what falls into it
      const n = c.h.length, v = 46; let in_ = parte; for (let i = 0; i < n; i++) { const out = Math.min(c.h[i] * 18 * 8, c.h[i] * 18 * v * h * (0.5 + 0.09 * c.h[i])); c.h[i] += (in_ - out) / (18 * 8); in_ = out; } a.h[c.cel] += in_ / (WA * a.dx); }
    const passo = (v, hL, hR, zL, zR, dx) => { const hf = zL + hL > zR + hR ? hL : hR; if (hf < 0.35) return 0; v += -G * ((zR + hR) - (zL + hL)) / dx * h; return clamp(v / (1 + (0.45 + 5.5 / (hf + 0.4) + 6 * apaga) * h), -170, 170); };
    for (let i = 0; i < M; i++) { const j = (i + 1) % M; a.v[i] = passo(a.v[i], a.h[i], a.h[j], 0, 0, a.dx); }
    const fl = new Float64Array(M); for (let i = 0; i < M; i++) { const u = a.v[i], j = (i + 1) % M; fl[i] = u > 0 ? Math.min(u * h * a.h[i], a.h[i] * a.dx * 0.25) : Math.max(u * h * a.h[j], -a.h[j] * a.dx * 0.25); } for (let i = 0; i < M; i++) { a.h[i] += (fl[(i + M - 1) % M] - fl[i]) / a.dx; a.off[i] += a.v[i] * h; }
    this.cal.forEach((c, k) => {
      const r = Math.round(((c.ang / (2 * Math.PI)) * M + M) % M) % M, n = c.n; c.v[0] = passo(c.v[0], a.h[r], c.h[0], -14, c.b[0], DX * 1.5); let q = c.v[0] * h * 2 * this.A.canal * (c.v[0] > 0 ? a.h[r] : c.h[0]); { const cap = (c.v[0] > 0 ? a.h[r] * WA * a.dx * 1.6 : c.h[0] * c.w[0] * DX) * 0.22; q = clamp(q, -cap, cap); } for (let d = -1; d < 2; d++) a.h[(r + d + M) % M] -= q / 3 / (WA * a.dx); c.q[0] = q;
      for (let i = 1; i < n; i++) { c.v[i] = passo(c.v[i], c.h[i - 1], c.h[i], c.b[i - 1], c.b[i], DX); const u = c.v[i], up = u > 0 ? i - 1 : i, lim = c.h[up] * c.w[up] * DX * 0.24; c.q[i] = clamp(u * h * Math.min(c.w[i - 1], c.w[i]) * c.h[up], -lim, lim); }
      c.v[n] = Math.min(150, Math.sqrt(G * Math.max(0, c.h[n - 1]))); c.q[n] = Math.min(c.h[n - 1] * c.w[n - 1] * DX * 0.24, c.v[n] * h * c.w[n - 1] * c.h[n - 1]); for (let i = 0; i < n; i++) { c.h[i] = Math.max(0, c.h[i] + (c.q[i] - c.q[i + 1]) / (c.w[i] * DX)); c.off[i] += 0.5 * (c.v[i] + c.v[i + 1]) * h; } this.fx[k] += (c.q[n] / h - this.fx[k]) * Math.min(1, 1.2 * h);
    });
    for (let i = 0; i < M; i++) if (a.h[i] < 0) a.h[i] = 0;
  },
  nivel(x, z) { // is there metal here (hall px)? -> the gutter's cell
    const A = this.A, dx = x - this.an[0], dz = z - this.an[1], r = Math.hypot(dx, dz); for (const c of this.cal) { const s = dx * c.u[0] + dz * c.u[1], e = Math.abs(dx * c.u[1] - dz * c.u[0]), i = Math.floor((s - A.anel) / this.DX); if (i >= 0 && i < c.n && e < c.w[i] / 2) return { c, i }; } if (Math.abs(r - A.anel) < A.anelw) return { c: this.an0, i: Math.floor((((Math.atan2(dx, dz) / (2 * Math.PI)) + 1) % 1) * this.M) }; return null;
  },

  // ---- what flies and falls
  gota(p, v, s) { if (this.gotas.length < 420) this.gotas.push({ p, v, s, t: 0.62 + 0.55 * Math.random() }); },
  cai(h) {
    const A = this.A, [ax, az] = this.an; for (const g of this.gotas) {
      g.v[1] -= 620 * h; for (let i = 0; i < 3; i++) g.p[i] += g.v[i] * h; g.t -= h * 0.16; const [x, y, z] = g.p, sobre = Math.abs(x - ax) < 96 && Math.abs(z - az) < 40;
      if (sobre && y < A.topo + g.s && g.v[1] < 0) { g.p[1] = A.topo + g.s; g.v[1] *= -0.25; g.v[0] *= 0.7; g.v[2] *= 0.7; if (Math.abs(g.v[1]) < 24) { g.fim = true; this.massa += 300; } continue; }
      if (y < g.s) { const c = this.nivel(x, z); if (c) { if (y < -6) { g.fim = true; c.c.h[c.i] += 3.2; c.c.v[c.i] -= 46; c.c.v[Math.min(c.c.v.length - 1, c.i + 1)] += 46; if (!this.mudo) for (let i = 0; i < 4; i++) put({ p: [x, 2, z - this.rolo], v: [this.r(-50, 50), this.r(50, 130), this.r(-50, 50)], g: 420, d: 0.99, s: this.r(0.9, 2), life: 0.5, a: 1, c: TM.faisca }); } } else { g.fim = true; this.mancha(x, z, g.s, g.t); if (g.s > 2.4) for (let i = 0; i < 2; i++) this.gotas.length < 400 && this.gotas.push({ p: [x, g.s, z], v: [g.v[0] * 0.3 + this.r(-50, 50), this.r(40, 100), g.v[2] * 0.3 + this.r(-50, 50)], s: g.s * 0.5, t: g.t }); } }
    } this.gotas = this.gotas.filter(g => !g.fim); for (const m of this.manchas) { m.age += h; m.t = m.t0 * Math.exp(-m.age * 0.42); } this.manchas = this.manchas.filter(m => m.age < 11);
    for (const b of this.pecas) if (b.viva) this.solido(b, h); this.pecas = this.pecas.filter(b => b.viva && b.age < b.dura);
  },
  mancha(x, z, s, t) { if (this.manchas.length > 320) this.manchas.shift(); this.manchas.push({ x: Math.round(x / 2) * 2, z: Math.round(z / 2) * 2, a: Math.max(1, Math.round(s * this.r(0.7, 1.5))), b: Math.max(1, Math.round(s * this.r(0.7, 1.5))), t0: Math.min(1.1, t), t, age: 0 }); },

  // ---- a broken piece: falls, bounces, turns over, lies there. d = { meia: [hx, hy, hz], cor: [r, g, b] 0..1 } (a bent plate), or { partes: [{ p, h, cor }] }
  peca(d, p, v, w) { const b = this.corpo({ meia: d.meia || [6, 1.6, 8], p, v, w, dura: d.dura }); const [x, y, z] = b.meia, c = d.cor || [0.32, 0.34, 0.40], k = f => c.map(q => q * f); b.brasa = d.brasa === undefined ? 0.8 : d.brasa; b.partes = d.partes || [{ p: [0, y * 0.45, 0], h: [x * 0.62, y * 0.55, z], cor: c }, { p: [x * 0.78, -y * 0.25, z * 0.04], h: [x * 0.24, y * 0.55, z * 0.90], cor: k(0.8) }, { p: [-x * 0.78, -y * 0.25, -z * 0.05], h: [x * 0.24, y * 0.55, z * 0.84], cor: k(0.7) }, { p: [0, y * 0.95, 0], h: [x * 0.64, y * 0.20, z * 0.12], cor: [0.55, 0.40, 0.18] }]; return b; },
  corpo(d) { // a rigid box; .m() is where it is, for a bone of his that came off (world px)
    const k = d.meia || [6, 3, 6], b = { meia: k, p: [d.p[0], d.p[1], d.p[2] + (this.rolo || 0)], v: (d.v || [0, 0, 0]).slice(), w: (d.w || [0, 0, 0]).map(q => q * rad), q: d.q || [0, 0, 0, 1], age: 0, dura: d.dura || 12, viva: true, partes: null, quieta: 0, m: () => { const [x, y, z, w] = b.q, r = [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]; return { r, t: [b.p[0], b.p[1], b.p[2] - this.rolo] }; } };
    b.inv = [k[1] * k[1] + k[2] * k[2], k[0] * k[0] + k[2] * k[2], k[0] * k[0] + k[1] * k[1]].map(q => 3 / Math.max(4, q)); if (this.pecas.length > 60) this.pecas.shift().viva = false; this.pecas.push(b); return b;
  },
  solido(b, h) {
    b.age += h; if (b.quieta > 0.35) return; b.v[1] -= 560 * h; const turn = d => { const [x, y, z, w] = b.q, [a, e, c] = [b.w[0] * d / 2, b.w[1] * d / 2, b.w[2] * d / 2], q = [x + a * w + e * z - c * y, y + e * w + c * x - a * z, z + c * w + a * y - e * x, w - a * x - e * y - c * z], l = Math.hypot(...q); b.q = q.map(k => k / l); }; for (let i = 0; i < 3; i++) b.p[i] += b.v[i] * h; turn(h);
    const { r } = b.m(), I = v => { const l = M.rv(M.rt(r), v); return M.rv(r, [l[0] * b.inv[0], l[1] * b.inv[1], l[2] * b.inv[2]]); }; let fundo = 0, toca = 0, forte = 0; for (let k = 0; k < 8; k++) {
      const o = M.rv(r, [(k & 1 ? 1 : -1) * b.meia[0], (k & 2 ? 1 : -1) * b.meia[1], (k & 4 ? 1 : -1) * b.meia[2]]), y = b.p[1] + o[1]; if (y > 0) continue; fundo = Math.max(fundo, -y); toca++; const u = V.add(b.v, V.cross(b.w, o)); if (u[1] > 0) continue;
      const push = n => { const c = V.cross(o, n); return 1 + V.dot(n, V.cross(I(c), o)); }, j = -(1 + (u[1] < -50 ? 0.34 : 0)) * u[1] / push([0, 1, 0]), s = Math.hypot(u[0], u[2]); let J = [0, j, 0]; if (s > 0.01) { const t = [u[0] / s, 0, u[2] / s], f = Math.min(0.55 * j, s / push(t)); J = [-t[0] * f, j, -t[2] * f]; } J = V.mul(J, 0.6); b.v = V.add(b.v, J); b.w = V.add(b.w, I(V.cross(o, J))); forte = Math.max(forte, -u[1]);
    } b.p[1] += fundo * 0.7; if (toca) { b.w = V.mul(b.w, Math.pow(0.08, h)); if (forte > 70 && this.S) { this.po([b.p[0], 1, b.p[2]], 0.18, 2, 24); if (typeof Som !== 'undefined') Som.play('ferro', clamp(forte / 900, 0.04, 0.3), 1.3); } } if (toca > 1 && V.len(b.v) < 9 && V.len(b.w) < 0.35) b.quieta += h; else b.quieta = 0;
  },

  // ---------------------------------------------------------------------------------------------- what he does is felt here
  PESO: { pisa: 1, baque: 1.1, desaba: 1.3, punho: 1.0, nova: 1.5, brado: 0.7, martelo: 1.4, casca: 0.6, abala: 1 },
  ev(kind, arg, x, p) {
    const k = typeof arg === 'number' ? arg : 1; if (kind === 'martelada') { if (!this.m.mao) this.solta(k, x || 0.55); return; }
    if (this.PESO[kind]) { this.abala(0.55 * this.PESO[kind] * k); if (p) this.espirra(p, k); } else if (kind === 'passo' && p && this.nivel(p[0], p[2] + this.rolo)) this.espirra(p, 0.5 * k);
  },
  espirra(p, k) { const z = p[2] + this.rolo, c = this.nivel(p[0], z); if (c && c.c.h[c.i] > 1) for (let i = 0; i < 10 * k; i++) this.gota([p[0] + this.r(-8, 8), 2, z + this.r(-8, 8)], [this.r(-120, 120), this.r(90, 240), this.r(-120, 120)], this.r(1.4, 2.8)); },

  // ---------------------------------------------------------------------------------------------- drawing
  poe() { // every piece in its place
    const o = this.ossos, A = this.A, m = this.m, id = this.id, [ax, az] = this.an, Z = -this.rolo, set = (i, r, t, k) => { const f = this.fixo[i], R = r.map((q, n) => q * (k ? k[n % 3] : 1)), T = M.rv(R, f.t); pack(o, i, { r: R.map(q => q * f.px), t: [T[0] + t[0], T[1] + t[1], T[2] + t[2] + Z] }); }, some = i => o.fill(0, i * 12, i * 12 + 12);
    const tr = m.treme, w = Math.sin(this.relogio * 61) * tr, top = m.y + 2 * this.HC;
    if (m.mao && m.osso) { const f = this.fixo[id.cabeca], T = M.rv(m.osso.r, f.t); pack(o, id.cabeca, { r: m.osso.r.map(q => q * f.px), t: V.add(T, m.osso.t) }); } else set(id.cabeca, M.rot(0.5 * w, 0, 0.35 * w), [ax + 0.5 * w, m.y + this.HC, az]);
    const giro = (this.ALTO - m.q) / A.polia, K = A.dente, fase = [Math.PI / 2 * K, 3 * Math.PI / 2 * K + Math.PI];      // the wheel turns what the chain runs, and no more; the teeth of one fall between the teeth of the other
    for (const [i, s] of [[0, 1], [1, -1]]) { const g = s * giro / rad; set(id.polia + i, M.rz(g), [105 * s, A.eixo, az]); const de = (s > 0 ? 3 * Math.PI / 2 * K : Math.PI / 2 * K + Math.PI) % (2 * Math.PI) / K / rad; set(id.roda + i, M.rz(g + de), [105 * s, A.eixo, az - 32]); const pw = this.pesoY(m.q); set(id.peso + i, M.ry(1.5 * w), [165 * s, pw, az]); this.corrente(i, s, set, some); }
    const a = ease(0, 1, this.porta) * 0.5 + this.porta * 0.5; for (const [k, s] of [['L', 1], ['R', -1]]) set(id['porta' + k], M.ry(s * 100 * a + 0.3 * w * (this.porta < 0.01 ? 0.3 : 0)), [A.porta.meia * s, 0, A.porta.z]);
    for (let k = 0; k < 8; k++) { const u = this.cal[k].u; set(id.tampa + k, M.ry(Math.atan2(-u[0], -u[1]) / rad), [A.fornos[k][0] - u[0] * 11, 2 + 74 * this.tampas[k], A.fornos[k][1] - u[1] * 11]); }
    if (this.cora < 0.5) some(id.coracao); else { const c = this.co, e = 1 / Math.sqrt(Math.max(0.2, c.h)); set(id.coracao, I3, [ax, A.topo, az], [e, c.h, e]); }
    const fio = (c, P) => { if (!P) { for (let i = 0; i < c.n; i++) some(c.id + i); return; } for (let i = 0; i < c.n; i++) { const d = V.sub(P[i], P[i + 1]), r = M.basis(d, i % 2 ? [0.08, 0.05, 1] : [1, 0.05, 0.08]); set(c.id + i, Math.abs(V.norm(d)[i % 2 ? 2 : 0]) > 0.97 ? M.basis(d, i % 2 ? [1, 0, 0] : [0, 0, 1]) : r, V.mix(P[i], P[i + 1], 0.5)); } };
    for (const c of this.corr) fio(c, c.p); for (const c of this.rasgo) fio(c, m.mao ? c.p : null);
  },
  pesoY(q) { return 190 + (this.ALTO - q) - 0; },
  corrente(i, s, set, some) { // one chain from the ring on the hammer, up, over the wheel, down to the counterweight
    const c = this.subida[i], m = this.m, A = this.A, az = this.an[1], R = A.polia, E = A.eixo, K = this.PASSO, mao = m.mao, y0 = m.y + 2 * this.HC + 15, folga = mao ? 0 : m.y - m.q, L1 = Math.max(1, E - y0), LA = Math.PI * R, yp = this.pesoY(m.q) + 58, L2 = E - yp, arco = Math.sqrt(Math.max(0, folga) * L1) * 0.62, T = this.relogio;
    // the links belong to the chain: they travel with it. The counterweight's end is link 0
    const total = L2 + LA + L1 + folga, p = l => { if (l < L2) return [165 * s, yp + l, az]; if (l < L2 + LA) { const a = (l - L2) / R; return [105 * s + s * R * Math.cos(a), E + R * Math.sin(a), az]; } const u = clamp((l - L2 - LA) / (L1 + folga), 0, 1), k = Math.sin(Math.PI * u); return [45 * s + k * (s * arco * Math.sin(2.2 * Math.PI * u + 0.4) + 2.4 * m.treme * Math.sin(T * 47 + 3 * u)), E - L1 * u, az + k * (arco * 0.8 + 2.0 * m.treme * Math.cos(T * 39))]; };
    for (let j = 0; j < c.n; j++) { const l = (j + 0.5) * K, lim = mao ? L2 + LA - 6 : total - 4; if (l > lim) { some(c.id + j); continue; } const a = p(Math.max(0, l - K / 2)), b = p(Math.min(total, l + K / 2)), d = V.sub(b, a), q = V.norm(V.len(d) > 0.1 ? d : [0, 1, 0]); set(c.id + j, M.basis(q, j % 2 ? [0, 0, 1] : [q[1], -q[0], 0]), V.mix(a, b, 0.5)); }
  },
  cubos() { // -> how many boxes there are to draw
    const a = this.vCubo.a; let n = 0; const A = this.A, put3 = (c, h, q, t) => { if (n >= this.CUBOS) return; a.set(c, n * 14); a.set(h, n * 14 + 3); a.set(q, n * 14 + 6); a.set(t, n * 14 + 10); n++; }, frio = 1 - 0.93 * (this.apaga || 0), T = this.relogio, mix = (L, i) => { const k = Math.floor(i), f = i - k; return L[k] + (L[Math.min(L.length - 1, k + 1)] - L[k]) * f; };
    for (const c of this.cel) {
      let b, h, v, off; if (c.vala !== undefined) { const V1 = this.vala[c.vala]; b = -12; h = mix(V1.h, clamp(c.s, 0, 8.99)); v = 40; off = T * 42; } else if (c.k < 0) { const q = this.an0, i = Math.floor(c.s) % this.M, j = (i + 1) % this.M, f = c.s - Math.floor(c.s); b = -14; h = q.h[i] + (q.h[j] - q.h[i]) * f; v = q.v[i]; off = q.off[i]; } else { const q = this.cal[c.k]; b = mix(q.b, c.s); h = mix(q.h, c.s); v = Math.abs(mix(q.v, c.s)); off = mix(q.off, c.s); } if (h < 0.5) continue;
      const bord = c.w ? Math.min(1, Math.abs(c.e) / c.w) : 0, onda = 0.9 * Math.sin(c.x * 0.19 + T * 2.3) * Math.sin(c.z * 0.17 - T * 1.9) * Math.min(1, h / 4), y = Math.round((b + h * (1.06 - 0.30 * bord * bord) + onda) * 1) / 1, base = Math.floor(b / 8) * 8 - 2; if (y <= base + 0.5) continue;
      const calor = clamp(0.52 + 0.055 * h + 0.0035 * v, 0, 1.15) * (1 - 0.16 * bord) * frio; put3([c.x, (y + base) / 2, c.z], [4, (y - base) / 2, 4], [c.dir[0], c.dir[1], off, v], [calor, 0, 0, 1]);
    }
    // four streams over the lips: what the anvil cannot hold
    const J = this.jorro || 0, g = Math.sqrt(clamp(J / 90000, 0, 1.6)) * 7.5; if (g > 0.7) for (const [k, c] of this.vala.entries()) { const z0 = this.an[1] + c.s * 30; for (let i = 0; i < 7; i++) put3([c.x + 0.6 * Math.sin(T * 5 + i), 58 + 0.35 * g, this.an[1] + c.s * (33 + i * 4)], [Math.min(8, g * 0.9), 0.4 * g, 2], [0, c.s, T * 70, 60], [1.02 * frio, 0, 0, 1]); for (let i = 0; i < 15; i++) { const y = 56 - i * 4.4, d = Math.sqrt(Math.max(0, 56 - y)) * 0.55, e = g * (1 - 0.022 * i) * (0.86 + 0.20 * Math.sin(T * 26 - i * 1.15 + k)); if (y < -6) break; put3([c.x + 0.7 * Math.sin(T * 9 + i * 0.7 + k), y, this.an[1] + c.s * (59 + d)], [Math.max(0.8, e * 0.62), 2.4, Math.max(0.7, e * 0.42)], [0, 1, 0, 0], [(1.16 - 0.018 * i) * frio, 0, 0, 0]); } }
    for (const q of this.gotas) put3(q.p, [q.s, q.s * clamp(1 + Math.abs(q.v[1]) / 500, 1, 1.7), q.s], [0, 0, 0, 0], [clamp(q.t, 0.2, 1.3), 0, 0, -1]); for (const q of this.manchas) put3([q.x, 0.4, q.z], [q.a, 0.5 * (1 - ease(8, 11, q.age)) + 0.01, q.b], [0, 0, 0, 0], [q.t * (1 - ease(7, 11, q.age)), 0, 0, 0]);
    for (const b of this.pecas) if (b.partes) { const r = b.m().r, baixa = 5 * ease(b.dura - 1.6, b.dura, b.age), q = b.brasa * Math.exp(-b.age * 0.9); for (const c of b.partes) { const t = V.add(b.p, M.rv(r, c.p)); put3([t[0], t[1] - baixa, t[2]], c.h, b.q, [-1 - q, ...c.cor]); } }
    return n;
  },
  luzes(u, eye) { // for whoever is about to draw: how hot each thing is
    if (!u.uBr && !u.uBi) return; const on = 1 - (this.apaga || 0), br = this.br, c = this.co; if (u.uBr) gl.uniform4fv(u.uBr, br); if (u.uBi) gl.uniform4f(u.uBi, this.an[0], this.A.topo + 26, this.an[1], on * (0.55 + 0.42 * c.calor * (this.cora > 0.5 ? 1 : 0.25) + 0.25 * Math.min(1, (this.jorro || 0) / 90000))); if (u.uRolo) gl.uniform1f(u.uRolo, this.rolo); if (u.uApaga) gl.uniform1f(u.uApaga, this.apaga || 0);
  },
  antes() { // once a frame
    if (!this.m) return; this.poe(); this.nc = this.cubos(); const on = 1 - (this.apaga || 0), br = this.br || (this.br = new Float32Array(32)); this.cal.forEach((c, k) => { const mean = (a, b) => { let s = 0; for (let i = a; i < b; i++) s += Math.min(1.6, c.h[i] / 7); return s / (b - a); }, n = c.n, pis = 0.94 + 0.06 * Math.sin(this.relogio * 7 + k * 2); br[k * 4] = on * mean(0, n >> 1) * 0.85 * pis; br[k * 4 + 1] = on * mean(n >> 1, n) * 0.85 * pis; br[k * 4 + 2] = on * (0.16 + 1.25 * this.tampas[k]) * pis; });
    gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, this.tex); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 3, this.n, gl.RGBA, gl.FLOAT, this.ossos); gl.bindVertexArray(null); gl.bindBuffer(gl.ARRAY_BUFFER, this.vCubo.b); gl.bufferSubData(gl.ARRAY_BUFFER, 0, this.vCubo.a.subarray(0, this.nc * 14)); gl.activeTexture(gl.TEXTURE0);
  },
  move(u, sombra) { // the pieces, with the page's own program already in use
    gl.uniform1i(u.uBones, 3); if (u.uSome) gl.uniform1f(u.uSome, 0); if (!sombra) { const on = 1 - (this.apaga || 0); gl.uniform1f(u.uEyeGlow, on * clamp(0.45 + 0.42 * this.co.calor, 0, 1.6)); gl.uniform1f(u.uFar, 1500); if (u.uCorte) gl.uniform1f(u.uCorte, 1); } const faz = q => { gl.bindVertexArray(q.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, q.n); }; faz(this.malha); if (u.uCorte && this.m.mao) gl.uniform1f(u.uCorte, 0); faz(this.cabeca); gl.uniform1i(u.uBones, 0); if (u.uCorte) gl.uniform1f(u.uCorte, 0);
  },
  feixes(bind, eye) { // daylight in dusty air
    const p = this.pAr || (this.pAr = program(`uniform vec3 uA,uB,uS; uniform mat4 uVP; out vec3 v; void main(){ float t=float(gl_VertexID>>1), s=float(gl_VertexID&1)*2.-1.; vec3 q=mix(uA,uB,t)+uS*s*(.55+.65*t); v=vec3(s,t,length(uB-uA)); gl_Position=uVP*vec4(q,1); }`, `uniform vec3 uCorAr; uniform float uT; in vec3 v; out vec4 o; ${FIELD} void main(){ float a=exp(-v.x*v.x*3.2)-.041; a*=.72+.28*ns(vec2(v.x*3.+uT*.05,v.y*5.-uT*.03)); a*=smoothstep(0.,.25,v.y)*(1.-smoothstep(.80,1.,v.y)*.75); o=vec4(uCorAr*max(a,0.),0); }`)), u = bind(p), q = gl.getUniformLocation(p.p, 'uT'); gl.uniform1f(q, this.relogio); gl.bindVertexArray(vaoQuad);
    for (const [a, b, w, k] of this.ar) { const A = [a[0], a[1], a[2] - this.rolo], C = [b[0], b[1], b[2] - this.rolo], s = V.mul(V.norm(V.cross(V.sub(C, A), V.sub(eye, V.mix(A, C, 0.6)))), w); gl.uniform3fv(u.uA, A); gl.uniform3fv(u.uB, C); gl.uniform3fv(u.uS, s); gl.uniform3fv(u.uCorAr, V.mul([0.62, 0.78, 1.05], k * (1 - 0.5 * (this.apaga || 0)))); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }
  },
  desenha(bind, eye) { if (!this.nc) return; const u = bind(this.pCubo); gl.uniform3f(u.uHide, S.at[0], S.at[2], Math.hypot(eye[0] - S.at[0], eye[2] - S.at[2])); gl.disable(gl.CULL_FACE); gl.bindVertexArray(this.vCubo.vao); gl.drawArraysInstanced(gl.TRIANGLES, 0, 36, this.nc); },
  brilhos(soft) { // the air around what is hot
    const on = 1 - (this.apaga || 0), c = this.co, Z = this.an[1] - this.rolo; if (on < 0.05) return; if (this.cora > 0.5) soft.push({ p: [this.an[0], this.A.topo + 18, Z], s: 64 + 26 * c.calor, c: [1.3, 0.45, 0.10], a: 0.13 * c.calor * on });
    this.A.fornos.forEach(([x, z], k) => { const u = this.cal[k].u; soft.push({ p: [x - u[0] * 22, 40, z - u[1] * 22 - this.rolo], s: 92, c: [1.2, 0.42, 0.10], a: on * (0.035 + 0.16 * this.tampas[k]) }); });
  }
};
