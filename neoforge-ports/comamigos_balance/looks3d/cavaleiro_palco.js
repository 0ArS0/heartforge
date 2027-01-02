// The stage: draws the knight, the plain and the tower, and plays the clips. Only for looking; nothing of this goes to the game.
'use strict';
const DATA = JSON.parse(document.getElementById('dados').textContent);
Rig.load(DATA); Cloth.build();
const cv = document.getElementById('tela'), gl = cv.getContext('webgl2', { antialias: true, alpha: false });
if (!gl) document.getElementById('texto').textContent = 'Este navegador não abriu o desenho em 3D (WebGL 2). Tente no Chrome ou no Edge.';
const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
const LIGHT = V.norm([-0.50, 0.74, 0.52]), FOG = [0.040, 0.052, 0.086];
const COMMON = `#version 300 es
precision highp float; precision highp int; precision highp sampler2DShadow;
`;
function program(vs, fs) {
  const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const o = gl.createShader(t); gl.shaderSource(o, COMMON + s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); gl.attachShader(p, o); }
  gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
  const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name.replace('[0]', ''); u[n] = gl.getUniformLocation(p, n); } return { p, u };
}
const VOX = `layout(location=0) in uvec4 aP; layout(location=1) in uvec2 aC; layout(location=2) in uvec4 aB; layout(location=3) in vec4 aW;
uniform mat4 uVP; uniform sampler2D uBones, uPal; uniform ivec4 uCav; uniform vec4 uStatic; uniform float uScale;
out vec3 vPos, vN, vRest; flat out vec4 vC; 
void main(){ int d=int(aP.w), ax=d/2; float s=(d&1)==0?1.:0.; vec3 c=vec3(0); c[ax]=s; c[(ax+1)%3]=float(gl_VertexID&1); c[(ax+2)%3]=float(gl_VertexID>>1); vec3 n=vec3(0); n[ax]=s*2.-1.;
 vec3 p=vec3(aP.xyz)+c; int ci=int(aC.x)+int(aC.y)*256; vC=texelFetch(uPal,ivec2(ci,0),0); vC.a*=255.;
 if(uScale>1.){ vPos=p*uScale+uStatic.xyz; vN=n; vRest=vec3(aP.xyz); }
 else { p-=vec3(48,0,48); vRest=vec3(aP.xyz); int b0=int(aB.x); if(uCav.x>0&&!(b0<uCav.x||b0==uCav.y||b0==uCav.y+1||(b0>=uCav.z&&b0<uCav.w))) vRest.y=900.; vec4 r0=vec4(0),r1=vec4(0),r2=vec4(0); for(int k=0;k<4;k++){ float w=aW[k]; if(w<=0.) continue; int b=int(aB[k]); r0+=w*texelFetch(uBones,ivec2(0,b),0); r1+=w*texelFetch(uBones,ivec2(1,b),0); r2+=w*texelFetch(uBones,ivec2(2,b),0);} 
  vec4 q=vec4(p,1); vPos=vec3(dot(r0,q),dot(r1,q),dot(r2,q)); vN=normalize(vec3(dot(r0.xyz,n),dot(r1.xyz,n),dot(r2.xyz,n))); }
 gl_Position=uVP*vec4(vPos,1); }`;
const SOME = `uniform float uSome; float h31(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
float gone(vec3 r){ return uSome<=0.?1.: h31(floor(r/2.))*.34+r.y/112.*.9+.02-uSome*1.35; }`;
const SH = `uniform sampler2DShadow uSh; uniform mat4 uSM; float shadow(vec3 p, vec3 n){ vec4 q=uSM*vec4(p+n*1.1,1); vec3 c=q.xyz*.5+.5; if(any(lessThan(c,vec3(0)))||any(greaterThan(c,vec3(1)))) return 1.; float s=0.; for(int i=-1;i<2;i++) for(int j=-1;j<2;j++) s+=texture(uSh,vec3(c.xy+vec2(i,j)*.75/2048.,c.z-.0009)); return s/9.; }`;
const LIT = `uniform vec3 uEye,uL,uFog; uniform vec4 uFlash; vec3 fogged(vec3 c, vec3 p, float far){ float d=length(p-uEye); float w=(1.-exp(-d/far))*(.35+.65*exp(-max(p.y,0.)/420.)); return mix(c,uFog,w); } vec3 tone(vec3 c){ c*=1.25; c=c*(1.+c/5.)/(1.+c); return pow(clamp(c*1.06,0.,1.),vec3(1./2.2)); }`;
const pVox = program(VOX, `in vec3 vPos,vN,vRest; flat in vec4 vC; out vec4 o; uniform float uEyeGlow,uFar,uScale; ${SOME}${SH}${LIT}
void main(){ vec3 n=normalize(vN); vec3 b=pow(vC.rgb,vec3(2.2)); float g=uScale>1.?1.:gone(vRest); if(g<0.) discard;
 if(vC.a>1.5){ vec3 c=uScale>1.?vec3(2.6,1.05,.26)*(.5+b.g):mix(vec3(.02,.012,.01),vec3(2.9,1.15,.28)*(.55+b.g),min(uEyeGlow,1.))*max(1.,uEyeGlow); o=vec4(tone(uScale>1.?fogged(c,vPos,9000.):c),1); return; }
 vec3 v=normalize(uEye-vPos); float nl=max(dot(n,uL),0.), s=uScale>1.?1.:shadow(vPos,n); vec3 l=vec3(.050,.060,.094)*(.75+.35*n.y); l+=nl*s*vec3(.62,.72,.98)*.78; vec3 w=normalize(vec3(.12,.42,-.90)); l+=max(dot(n,w),0.)*vec3(1.,.46,.16)*.34; l+=max(dot(n,normalize(vec3(.55,.25,.80))),0.)*vec3(.95,.72,.52)*.17;
 vec3 c=b*l*(uScale>1.?1.15:2.0); if(vC.a>.5){ vec3 h=normalize(v+uL); c+=(b*.7+.05)*pow(max(dot(n,h),0.),26.)*s*vec3(.9,1.,1.25)*1.9; h=normalize(v+w); c+=(b*.7+.05)*pow(max(dot(n,h),0.),18.)*vec3(1.,.5,.2)*1.2; }
 vec3 f=uFlash.xyz-vPos; c+=b*max(dot(n,normalize(f)),0.)*uFlash.w*vec3(1.,.62,.28)*900./(dot(f,f)+300.);
 if(uSome>0.&&uScale<=1.) c+=vec3(3.2,1.,.18)*smoothstep(.10,0.,g); o=vec4(tone(fogged(c,vPos,uScale>1.?5200.:uFar)),1); }`);
const pShadow = program(VOX, `in vec3 vPos,vN,vRest; flat in vec4 vC; ${SOME} void main(){ if(gone(vRest)<0.) discard; }`);
const pGround = program(`layout(location=0) in vec2 a; uniform mat4 uVP; out vec3 vPos; uniform vec3 uAt; void main(){ vPos=vec3(a.x*5200.+uAt.x,0,a.y*5200.+uAt.z); gl_Position=uVP*vec4(vPos,1); }`, `in vec3 vPos; out vec4 o; uniform float uScroll; ${SH}${LIT}
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float ns(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
void main(){ vec2 p=vPos.xz+vec2(0,uScroll); vec2 px=floor(p), bl=floor(p/16.); float far=length(vPos-uEye), lod=smoothstep(500.,1500.,far); float r=mix(h(px),.5,lod), patchy=ns(bl*.13)+.35*(h(bl)-.5);
 vec3 grass=mix(vec3(.050,.066,.034),vec3(.092,.114,.056),r), dirt=mix(vec3(.082,.058,.040),vec3(.150,.112,.080),r), stone=mix(vec3(.105,.108,.112),vec3(.205,.208,.212),r);
 vec3 b=mix(grass,dirt,step(.60,patchy)); float way=abs(bl.x+.5+sin(bl.y*.16)*1.2)+1.4*(h(bl+7.)-.5); if(way<3.4){ b=mix(dirt,stone,step(.34,h(bl+3.))); vec2 m=mod(px,16.); float j=step(m.x,.5)+step(m.y,.5)+step(abs(m.y-8.),.5)+step(abs(m.x-(h(bl)>.5?5.:11.)),.5); if(h(bl+3.)>.34&&lod<.9) b*=j>0.?.52:1.; }
 float s=shadow(vPos,vec3(0,1,0)); vec3 l=vec3(.050,.060,.094)*1.1+max(uL.y,0.)*s*vec3(.62,.72,.98)*.78; vec3 c=b*l*1.55; vec3 f=uFlash.xyz-vPos; c+=b*uFlash.w*vec3(1.,.62,.28)*900.*max(f.y,2.)/(length(f)*(dot(f,f)+300.)); o=vec4(tone(fogged(c,vPos,1500.)),1); }`);
const pSky = program(`layout(location=0) in vec2 a; uniform mat4 uInv; out vec3 vD; void main(){ vec4 p=uInv*vec4(a,1,1), q=uInv*vec4(a,-1,1); vD=p.xyz/p.w-q.xyz/q.w; gl_Position=vec4(a,.99999,1); }`, `in vec3 vD; out vec4 o; ${LIT}
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
void main(){ vec3 d=normalize(vD); float up=max(d.y,0.); vec3 c=mix(vec3(.006,.009,.022),uFog*1.25,exp(-up*3.6)); vec2 g=vec2(atan(d.x,d.z)*210.,asin(clamp(d.y,-1.,1.))*210.); float s=h(floor(g)); c+=smoothstep(.9965,1.,s)*min(up*5.,1.)*vec3(.5,.55,.7);
 float m=max(abs(dot(d,normalize(cross(uL,vec3(0,1,0))))),abs(dot(d,normalize(cross(uL,cross(uL,vec3(0,1,0))))))); if(dot(d,uL)>0.){ c+=vec3(.10,.13,.20)*exp(-m*9.); if(m<.045) c=vec3(.95,1.02,1.15)*(.8+.3*h(floor(d.xy*90.))); }
 float a=atan(d.x,d.z); for(int k=0;k<2;k++){ float q=floor(a*46.+.5)/46., fk=float(k), t=(k==0?.115:.062)*(.62+.25*sin(q*3.+fk*2.)+.18*sin(q*8.+fk)+.08*sin(q*19.+3.*fk)); if(d.y<floor(t*110.)/110.) c=k==0?uFog*.92:uFog*.66; } o=vec4(tone(c),1); }`);
const pDot = program(`layout(location=0) in vec4 a; layout(location=1) in vec4 c; uniform mat4 uVP; uniform float uH; out vec4 vC; void main(){ gl_Position=uVP*vec4(a.xyz,1); gl_PointSize=max(1.5,a.w*uH/gl_Position.w); vC=c; }`, `in vec4 vC; out vec4 o; uniform float uRound; void main(){ float k=1.; if(uRound>0.){ float r=length(gl_PointCoord*2.-1.); k=pow(max(0.,1.-r),2.2); } o=vec4(vC.rgb*vC.a*k,uRound>0.?0.:vC.a*k); if(vC.r<.0) o=vec4(0,0,0,0); }`);
const pTrail = program(`layout(location=0) in vec4 a; layout(location=1) in float e; uniform mat4 uVP; out vec2 v; void main(){ gl_Position=uVP*vec4(a.xyz,1); v=vec2(a.w,e); }`, `in vec2 v; out vec4 o; void main(){ float k=v.x*v.x*pow(v.y,1.6); o=vec4(vec3(.62,.74,1.)*k*.55+vec3(1.,.7,.4)*k*k*.30,0); }`);

const quad = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, quad); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
const vaoQuad = gl.createVertexArray(); gl.bindVertexArray(vaoQuad); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
function voxels(raw) {
  const vao = gl.createVertexArray(), b = gl.createBuffer(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, raw, gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.vertexAttribIPointer(0, 4, gl.UNSIGNED_BYTE, 14, 0); gl.enableVertexAttribArray(1); gl.vertexAttribIPointer(1, 2, gl.UNSIGNED_BYTE, 14, 4);
  gl.enableVertexAttribArray(2); gl.vertexAttribIPointer(2, 4, gl.UNSIGNED_BYTE, 14, 6); gl.enableVertexAttribArray(3); gl.vertexAttribPointer(3, 4, gl.UNSIGNED_BYTE, true, 14, 10);
  for (let i = 0; i < 4; i++) gl.vertexAttribDivisor(i, 1); return { vao, n: raw.length / 14 };
}
const hero = voxels(bytes(DATA.hero)), tower = voxels(bytes(DATA.tower));
const pal = bytes(DATA.palette), texPal = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, texPal); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, pal.length / 4, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, pal); for (const q of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, q, gl.NEAREST);
const bones = new Float32Array(Rig.count * 12), texBones = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, texBones); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, 3, Rig.count, 0, gl.RGBA, gl.FLOAT, bones); for (const q of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, q, gl.NEAREST);
const texSh = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, texSh); gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH_COMPONENT24, 2048, 2048, 0, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, null);
gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
for (const q of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, q, gl.CLAMP_TO_EDGE);
const fbo = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fbo); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, texSh, 0); gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
const dyn = (n, f) => { const vao = gl.createVertexArray(), b = gl.createBuffer(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, n * 4, gl.DYNAMIC_DRAW); f(); return { vao, b, a: new Float32Array(n) }; };
const dots = dyn(8 * 1600, () => { gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 32, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 32, 16); });
const strip = dyn(5 * 400, () => { gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 20, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 1, gl.FLOAT, false, 20, 16); });
gl.bindVertexArray(null);

// ---- 4x4, column major
const X = {
  mul(a, b) { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; },
  persp(f, a, n, z) { const t = 1 / Math.tan(f * rad / 2), o = new Float32Array(16); o[0] = t / a; o[5] = t; o[10] = (z + n) / (n - z); o[11] = -1; o[14] = 2 * z * n / (n - z); return o; },
  ortho(r, n, z) { const o = new Float32Array(16); o[0] = 1 / r; o[5] = 1 / r; o[10] = -2 / (z - n); o[14] = -(z + n) / (z - n); o[15] = 1; return o; },
  look(e, c) { const f = V.norm(V.sub(c, e)), s = V.norm(V.cross(f, [0, 1, 0])), u = V.cross(s, f); return new Float32Array([s[0], u[0], -f[0], 0, s[1], u[1], -f[1], 0, s[2], u[2], -f[2], 0, -V.dot(s, e), -V.dot(u, e), V.dot(f, e), 1]); },
  inv(m) { const o = new Float32Array(16), a = Array.from(m), e = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]; for (let i = 0; i < 4; i++) { let p = i; for (let j = i + 1; j < 4; j++) if (Math.abs(a[j * 4 + i]) > Math.abs(a[p * 4 + i])) p = j; for (let c = 0; c < 4; c++) { [a[i * 4 + c], a[p * 4 + c]] = [a[p * 4 + c], a[i * 4 + c]];[e[i * 4 + c], e[p * 4 + c]] = [e[p * 4 + c], e[i * 4 + c]]; } const d = a[i * 4 + i]; for (let c = 0; c < 4; c++) { a[i * 4 + c] /= d; e[i * 4 + c] /= d; } for (let j = 0; j < 4; j++) if (j !== i) { const q = a[j * 4 + i]; for (let c = 0; c < 4; c++) { a[j * 4 + c] -= q * a[i * 4 + c]; e[j * 4 + c] -= q * e[i * 4 + c]; } } } o.set(e); return o; }
};

// ------------------------------------------------------------------------------------------------ playing
const S = { nome: 'vigilia', t: 0, speed: 1, play: true, was: null, w: 1, B: null, P: null, origin: [0, 0], stop: 0, shake: 0, seed: 0, parts: [], trail: [], flash: [0, 0, 0, 0], scroll: 0, foe: null, demo: null, yaw: 38, pitch: 10, dist: 150, at: [0, 34, 0], drag: [0, 0, 1], foot: {}, clock: 0, boneco: true };
const rnd = (a, b) => a + (b - a) * Math.random();
function dust(p, n, v, up, size, col) { for (let i = 0; i < n && S.parts.length < 900; i++) { const a = rnd(0, 6.28), s = rnd(0.25, 1) * v; S.parts.push({ p: [p[0] + rnd(-2, 2), Math.max(0.6, p[1]), p[2] + rnd(-2, 2)], v: [Math.cos(a) * s, rnd(0.2, 1) * up, Math.sin(a) * s], g: 150, d: 0.955, s: size * rnd(0.6, 1.3), life: rnd(0.35, 0.95), age: 0, c: col || [0.30, 0.25, 0.20], a: 0.5 }); } }
function sparks(p, n, v, dir) { for (let i = 0; i < n && S.parts.length < 1100; i++) { const a = rnd(0, 6.28), s = rnd(0.3, 1) * v; S.parts.push({ p: p.slice(), v: [Math.cos(a) * s + (dir ? dir[0] * v : 0), rnd(0.1, 1.1) * v, Math.sin(a) * s + (dir ? dir[2] * v : 0)], g: 560, d: 0.99, s: rnd(0.5, 1.2), life: rnd(0.2, 0.6), age: 0, c: [2.4, rnd(0.8, 1.4), 0.3], a: 1, hot: true }); } }
const PES = Rig.pe ? ['pL', 'pR'] : ['FL', 'FR', 'HL', 'HR'], sola = (B, q) => q[0] === 'p' ? M.at(B['ft' + q[1]], [Rig.piv['ft' + q[1]][0], 14.5, Rig.piv['ft' + q[1]][2] + 4]) : M.at(B['f' + q], [Rig.piv['f' + q][0], 0, Rig.piv['f' + q][2] + 1]);
const blade = (B, h, a) => M.at(B.arma, [0, 46 + h, a]);
function flame(p, n, wide, up) { for (let i = 0; i < n && S.parts.length < 1500; i++) S.parts.push({ p: [p[0] + rnd(-wide, wide), Math.max(0.6, p[1] + rnd(-1, 2)), p[2] + rnd(-wide, wide)], v: [rnd(-8, 8), rnd(0.4, 1) * up, rnd(-14, 2)], g: -20, d: 0.975, s: rnd(0.9, 2.6), life: rnd(0.25, 0.7), age: 0, c: [2.3, rnd(0.55, 1.15), 0.18], a: 1, hot: true }); }
function happen(e, B) {
  if (e[1] === 'acende') { for (let i = 0; i < 150; i++) { const p = blade(B, rnd(-30, 56), 4); S.parts.push({ p: [p[0] + rnd(-5, 5), p[1] + rnd(60, 330), p[2] + rnd(-5, 5)], v: [0, -rnd(240, 420), 0], g: 0, d: 1, s: rnd(1, 2.8), life: rnd(0.3, 1.0), age: 0, c: [2.4, rnd(0.6, 1.2), 0.2], a: 1, hot: true }); } const q = blade(B, 30, 4); S.flash = [q[0], q[1], q[2], 2.6]; S.shake = 3.2; S.stop = 0.06; return; }   // the fire of the tower comes down to the iron
  if (e[1] === 'roda') { const p = CLIPS[S.nome].fase === 1 ? [B.root.t[0], 0, B.root.t[2] + 18] : blade(B, 31, 12); S.rodas.push({ x: p[0], z: p[2], r: 8, v: 165, far: 130 * e[2] + 30 }); for (let i = 0; i < 7; i++) { const a = rnd(0, 6.28), r = rnd(10, 60) * e[2]; S.fogo.push({ x: p[0] + Math.cos(a) * r, z: p[2] + Math.sin(a) * r, age: -0.1 - r / 165, life: rnd(1.2, 2.4) }); } return; }
  if (e[1] === 'brasa') { const o = [B.root.t[0], B.root.t[2]]; for (const g of e[2] ? [-30, -10, 10, 30] : [-44, -22, 0, 22, 44]) S.rodas.push({ x: o[0], z: o[1], r: 62, v: 230, far: 330, dir: (g - 6) * rad }); S.shake = Math.max(S.shake, 1.6); return; }
  const [, kind, arg, stop] = e, at = k => sola(B, k);
  if (kind === 'pe' || kind === 'joelho') { const p = stop || 1; dust(at(arg), 16 * p, 70 * p, 40 * p, 2.5); S.shake = Math.max(S.shake, 2.0 * p); }
  if (kind === 'casco') { dust(at(arg), 7, 34, 20, 2.0); S.shake = Math.max(S.shake, 0.5); }
  if (kind === 'raspa') dust(at(arg), 6, 26, 26, 1.7);
  if (kind === 'freia') { for (const k of ['FL', 'FR', 'HL']) dust(V.add(at(k), [0, 0, 4]), 7, 60, 44, 2.6); S.shake = Math.max(S.shake, 1.1); }
  if (kind === 'tremor') { const p = stop; for (const k of arg[0] === 'F' ? ['FL', 'FR'] : ['HL', 'HR']) dust(at(k), 26 * p, 115 * p, 50 * p, 2.9); S.shake = Math.max(S.shake, 4.2 * p); }
  if (kind === 'lamina') { const p = blade(B, 31, 12); p[1] = 1; dust(p, 46, 130, 110, 3.2); sparks(p, 46, 150); S.shake = 6.5 * arg; S.flash = [p[0], 9, p[2], 1.5]; }
  if (kind === 'solta') { const p = blade(B, 31, 12); p[1] = 1; dust(p, 14, 40, 50, 2.3); }
  if (kind === 'finca') { const p = M.at(B.arma, [0, 4, 0]); p[1] = 1; dust(p, 16, 46, 36, 2.2); sparks(p, 8, 70); S.shake = Math.max(S.shake, 1.4); }
  if (kind === 'golpe') {
    const c = CLIPS[S.nome]; let p = S.nome === 'desmonta' ? M.at(B.body, [0, 32, 14]) : M.at(B.chest, [0, 50, 4]);
    if (c.alvo) { if (!S.foe || !S.boneco) return; p = [S.foe.at[0], 22, S.foe.at[1]]; const d = V.norm([c.alvo[0], 0, c.alvo[1] * (S.nome === 'investida' ? 0.02 : 1)]), f = S.nome === 'investida' ? [-0.25, 0, 1] : d; S.foe.v = [f[0] * 190 * arg, 150 * arg, f[2] * 190 * arg]; S.foe.hit = true; }
    sparks(p, 30 * arg, 170); S.flash = [p[0], p[1] + 4, p[2] + (c.alvo ? 0 : 14), 2.0 * arg]; S.stop = stop; S.shake = Math.max(S.shake, 3.4 * arg);
  }
}
function start(nome, soft) {
  const c = CLIPS[nome]; if (soft && S.P) { S.was = { ...S.P }; S.w = 0; const z = S.P.z || 0; S.origin = [S.origin[0], S.origin[1] + z]; S.was.z = 0; } else { S.was = null; S.w = 1; S.origin = [0, 0]; S.scroll = 0; S.at = [0, 34, 0]; }
  S.nome = nome; S.t = 0; S.trail = []; S.rodas = []; S.fogo = []; S.stop = 0; S.fresh = !soft; S.foe = c.alvo ? { at: [S.origin[0] + c.alvo[0], S.origin[1] + c.alvo[1]], y: 0, v: [0, 0, 0], r: 0, hit: false } : null;
  if (S.auto !== false) { S.goal = c.cam; if (!soft) { [S.yaw, S.pitch, S.dist] = c.cam; S.drag = [0, 0, 1]; } } label();
}
function posed(t) { let P = pose(S.nome, t); if (S.was && S.w < 1) P = crossfade(S.was, P, ease(0, 1, S.w)); P.x = (P.x || 0) + S.origin[0]; P.z = (P.z || 0) + S.origin[1]; return P; }
function tick(h) { // one step of 1/120 s of his time
  const c = CLIPS[S.nome], t0 = S.t; S.t += h; S.clock += h; if (S.w < 1) S.w = Math.min(1, S.w + h / 0.28);
  let wrapped = false; if (S.t >= c.dur) { if (c.loop) { S.t -= c.dur; wrapped = true; } else S.t = c.dur; }
  const P = posed(S.t), B = Rig.solve(P), v = c.chao || 0; S.scroll += v * h;
  if (S.fresh || !S.B) { Cloth.reset(B); S.fresh = false; }
  Cloth.step(B, h, [24, 0, -46 - 1.75 * v]); S.P = { ...P, x: P.x - S.origin[0], z: P.z - S.origin[1] }; S.B = B;
  Som.falas(c, S.nome, t0, S.t, wrapped);
  for (const e of c.ev) if ((e[0] > t0 && e[0] <= S.t) || (wrapped && e[0] > t0)) { Som.ev(e, S.nome); happen(e, B); }
  for (const k of PES) { const p = sola(B, k), up = p[1] > 1.2; if (S.foot[k] && !up && (v > 0 || S.nome === 'investida' || Rig.pe)) Som.ev([0, Rig.pe ? 'bota' : 'casco', k, v > (Rig.pe ? 60 : 100) || S.nome === 'investida' ? 1.3 : 1], S.nome); if (S.foot[k] && !up && (v > 50 || S.nome === 'investida')) { dust(p, 6, 30, 42, 2.1); S.shake = Math.max(S.shake, 0.7); } S.foot[k] = up; }
  const tip = blade(B, 41, 11), inn = blade(B, 20, 3); if (c.risca && Math.random() < 0.30) { const q = blade(B, 52, 0); if (q[1] < 7) sparks([q[0], 1, q[2]], 2, 60, [0, 0, -1.6]); }
  const on = c.rastro && S.t > c.rastro[0] && S.t < c.rastro[1]; if (on) S.trail.push({ a: inn, b: tip, age: 0 }); for (const q of S.trail) q.age += h; while (S.trail.length && S.trail[0].age > 0.17) S.trail.shift();
  if (c.fase && (c.fase === 2 || S.t > 1.3) && S.nome) for (let i = 0; i < 2; i++) flame(blade(B, rnd(4, 56), rnd(-3, 12)), 1, 1.0, 40);
  for (const w of S.rodas) { w.r += w.v * h; for (let i = 0; i < (w.dir === undefined ? 6 : 2); i++) { if (w.dir === undefined) { const a = rnd(0, 6.28); flame([w.x + Math.cos(a) * w.r, 1, w.z + Math.sin(a) * w.r], 1, 2, 80); } else { const u = rnd(-1, 1), r = w.r - 9 * u * u, s = Math.sin(w.dir), k = Math.cos(w.dir); flame([w.x + s * r + k * u * 12, 2, w.z + k * r - s * u * 12], 1, 0.8, 120 * (1.15 - u * u)); } } } S.rodas = S.rodas.filter(w => w.r < w.far);
  for (const q of S.fogo) { q.age += h; if (q.age > 0 && Math.random() < 0.2) flame([q.x, 1, q.z], 1, 4, 40); } S.fogo = S.fogo.filter(q => q.age < q.life);
  for (const q of S.parts) { q.age += h; q.v[1] -= q.g * h; const d = Math.pow(q.d, h * 120); for (let i = 0; i < 3; i++) { q.v[i] *= d; q.p[i] += q.v[i] * h; } q.p[2] -= v * h; if (q.p[1] < 0.5) { q.p[1] = 0.5; q.v[1] *= -0.3; } } S.parts = S.parts.filter(q => q.age < q.life);
  if (c.c.some && P.some > 0.01 && P.some < 0.97 && S.parts.length < 1000) for (let i = 0; i < 2; i++) { const y = P.some * 78 + rnd(-8, 8); S.parts.push({ p: [S.origin[0] + rnd(-11, 11), y * 0.72, S.origin[1] + rnd(-26, 30)], v: [rnd(-8, 16), rnd(14, 46), rnd(-26, 4)], g: -14, d: 0.992, s: rnd(0.5, 1.3), life: rnd(0.8, 2.2), age: 0, c: [2.2, rnd(0.6, 1.1), 0.2], a: 1, hot: true }); }
  if (S.foe && S.foe.hit) { const f = S.foe; f.v[1] -= 560 * h; f.at[0] += f.v[0] * h; f.at[1] += f.v[2] * h; f.y += f.v[1] * h; f.r = Math.min(88, f.r + 260 * h); if (f.y < 0) { f.y = 0; if (f.v[1] < -60) dust([f.at[0], 1, f.at[1]], 10, 40, 24, 2.2); f.v[1] = 0; f.v[0] *= 0.93; f.v[2] *= 0.93; } }
  S.shake *= Math.pow(0.0016, h * 1.6); S.flash[3] *= Math.pow(0.00002, h);
}
const DEMO = Rig.pe ? ['vigilia', 'desafio', 'talho', 'escudo', 'reves', 'pontada', 'machado', 'varrida', 'quebra', 'juramento', 'rastro', 'salto', 'tempestade', 'queda'] : ['vigilia', 'desafio', 'investida', 'ceifada', 'mordida', 'patada', 'ombrada', 'estocada', 'parelha', 'escudada', 'esmagar', 'coice', 'quebra', 'juramento', 'salto', 'rastro', 'luas', 'queda', 'desmonta'];
function advance(dt) {
  if (!S.play) return; let left = dt * S.speed; if (S.stop > 0) { const u = Math.min(S.stop, left); S.stop -= u; left -= u; for (const q of S.parts) q.age += u * 0.2; }
  const h = 1 / 120; S.acc = (S.acc || 0) + left; let n = 0; while (S.acc >= h && n < 14) { S.acc -= h; tick(h); n++; if (S.stop > 0) { S.acc = 0; break; } } if (n === 14) S.acc = 0;
  const c = CLIPS[S.nome], over = c.loop ? S.demo !== null && S.t > 3.6 : S.t >= c.dur;
  if (over) { S.rest = (S.rest || 0) + dt * S.speed; if (S.demo !== null) { if (c.loop || S.rest > 0.12) { S.rest = 0; S.demo = (S.demo + 1) % DEMO.length; start(DEMO[S.demo], S.demo !== 0); } } else if (S.rest > 0.9) { S.rest = 0; start(S.nome); } } else S.rest = 0;
}

// ------------------------------------------------------------------------------------------------ drawing
function draw(dt) {
  const k = Math.min(2, window.devicePixelRatio || 1), W = Math.round(cv.clientWidth * k), H = Math.round(cv.clientHeight * k); if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
  if (!S.B) tick(1 / 120); const B = S.B, P = S.P; B.alvo = S.foe && S.boneco ? { r: M.rmul(M.ry(Math.atan2(-S.foe.at[0] + B.root.t[0], -S.foe.at[1] + (S.nome === 'investida' ? -900 : B.root.t[2])) / rad), M.rx(-S.foe.r)), t: [S.foe.at[0], S.foe.y + Math.sin(S.foe.r * rad) * 2, S.foe.at[1]] } : { r: [0, 0, 0, 0, 0, 0, 0, 0, 0], t: [0, -50, 0] };
  Cloth.bones(B, bones); gl.bindTexture(gl.TEXTURE_2D, texBones); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 3, Rig.count, gl.RGBA, gl.FLOAT, bones);
  const f = 1 - Math.exp(-dt * 5), go = S.goal; if (go) { S.yaw += (((go[0] - S.yaw + 540) % 360) - 180) * f * 0.6; S.pitch += (go[1] - S.pitch) * f * 0.6; S.dist += (go[2] - S.dist) * f * 0.6; }
  const want = [B.root.t[0], 33 + 0.35 * (P.y || 0) + 8 * ease(0, 40, P.rear || 0) - 5 * ease(0, 14, -(P.by || 0)), B.root.t[2] + 2]; S.at = V.mix(S.at, want, S.snap ? 1 : 1 - Math.exp(-dt * 7));
  const narrow = Math.max(1, 1.25 * cv.height / cv.width), ya = (S.yaw + S.drag[0]) * rad, pi = clamp(S.pitch + S.drag[1], -2, 80) * rad, D = S.dist * S.drag[2] * narrow, sk = S.shake, T = S.clock * 60; const at = V.add(S.at, [sk * 0.34 * Math.sin(T * 1.9), sk * 0.42 * Math.sin(T * 2.7 + 1), sk * 0.2 * Math.sin(T * 2.2)]);
  const eye = V.add(at, [Math.sin(ya) * Math.cos(pi) * D, Math.sin(pi) * D, Math.cos(ya) * Math.cos(pi) * D]); eye[1] = Math.max(2.5, eye[1]);
  const VP = X.mul(X.persp(44, cv.width / cv.height, 4, 7000), X.look(eye, at)), SM = X.mul(X.ortho(150, 10, 900), X.look(V.add(S.at, V.mul(LIGHT, 420)), S.at));
  const bind = p => { gl.useProgram(p.p); const u = p.u; u.uCav && gl.uniform4i(u.uCav, ...(S.nome === 'desmonta' ? [Rig.ix.seat, Rig.ix.lantern, Rig.softs[1].first, Rig.softs.find(s => s.name === 'plume').first] : [0, 0, 0, 0])); u.uVP && gl.uniformMatrix4fv(u.uVP, false, VP); u.uSM && gl.uniformMatrix4fv(u.uSM, false, SM); u.uEye && gl.uniform3fv(u.uEye, eye); u.uL && gl.uniform3fv(u.uL, LIGHT); u.uFog && gl.uniform3fv(u.uFog, FOG); u.uFlash && gl.uniform4fv(u.uFlash, S.flash); u.uBones && gl.uniform1i(u.uBones, 0); u.uPal && gl.uniform1i(u.uPal, 1); u.uSh && gl.uniform1i(u.uSh, 2); u.uSome && gl.uniform1f(u.uSome, P.some || 0); u.uScale && gl.uniform1f(u.uScale, 1); u.uFar && gl.uniform1f(u.uFar, 2600); return u; };
  gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, null); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, texPal); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, texBones);
  gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.depthMask(true); gl.bindFramebuffer(gl.FRAMEBUFFER, fbo); gl.viewport(0, 0, 2048, 2048); gl.clear(gl.DEPTH_BUFFER_BIT); let u = bind(pShadow); gl.uniformMatrix4fv(u.uVP, false, SM); gl.bindVertexArray(hero.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, hero.n); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  gl.viewport(0, 0, cv.width, cv.height); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, texSh); gl.activeTexture(gl.TEXTURE0);
  gl.depthMask(false); u = bind(pSky); gl.uniformMatrix4fv(u.uInv, false, X.inv(VP)); gl.bindVertexArray(vaoQuad); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.depthMask(true);
  u = bind(pGround); gl.uniform3fv(u.uAt, [S.at[0], 0, S.at[2]]); gl.uniform1f(u.uScroll, S.scroll % 16000); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  const tw = [-36 * 16 - 60, -19, B.root.t[2] * 0.96 - 62 * 16 - 1150]; u = bind(pVox); gl.uniform1f(u.uEyeGlow, P.eye === undefined ? 1 : Math.max(0, P.eye)); gl.bindVertexArray(hero.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, hero.n);
  gl.uniform1f(u.uScale, 16); gl.uniform4f(u.uStatic, tw[0], tw[1], tw[2] - 36 * 16 + 36 * 16, 0); gl.bindVertexArray(tower.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, tower.n);
  // what glows and what flies
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); const put = (list, round) => { let n = 0; for (const q of list) { if (n >= 1600) break; dots.a.set([...q.p, q.s, ...q.c, q.a], n++ * 8); } if (!n) return; const v = bind(pDot); gl.uniform1f(v.uH, cv.height / Math.tan(22 * rad) / 2); gl.uniform1f(v.uRound, round); gl.bindVertexArray(dots.vao); gl.bindBuffer(gl.ARRAY_BUFFER, dots.b); gl.bufferSubData(gl.ARRAY_BUFFER, 0, dots.a.subarray(0, n * 8)); gl.drawArrays(gl.POINTS, 0, n); };
  put(S.parts.map(q => ({ p: q.p, s: q.s * (q.hot ? 1 : 1 + q.age), c: q.hot ? q.c : V.mul(q.c, 0.8), a: q.a * (1 - q.age / q.life) })), 0);
  const e = Math.max(0, P.eye === undefined ? 1 : P.eye), eyes = [[B.hhead, [3.9, 47.8, 32]], [B.hhead, [-3.9, 47.8, 32]], [B.head, [1.9, 65.9, 3]], [B.head, [-1.9, 65.9, 3]]].filter(q => q[0]).map(([m, q]) => ({ p: M.at(m, q), s: (m === B.hhead ? 9 : 7.5) * (0.7 + 0.3 * e), c: [1, 0.40, 0.09], a: 0.42 * e * (1 - ease(0, 0.5, P.some || 0)) }));
  const CF = CLIPS[S.nome]; if (CF.fase && (CF.fase === 2 || S.t > 1.3)) for (const [h, s, a] of [[20, 34, 0.30], [36, 52, 0.42], [50, 30, 0.34]]) eyes.push({ p: blade(B, h, 5), s: s * (1 + 0.07 * Math.sin(S.clock * 21 + h)), c: [1, 0.42, 0.10], a });
  const fl = [tw[0] + 36 * 16, tw[1] + 53 * 16, tw[2] + 36 * 16], q = 1 + 0.05 * Math.sin(S.clock * 9) + 0.04 * Math.sin(S.clock * 23); eyes.push({ p: fl, s: 950 * q, c: [1, 0.42, 0.12], a: 0.20 }, { p: fl, s: 330 * q, c: [1, 0.55, 0.20], a: 0.5 }); if (S.flash[3] > 0.05) eyes.push({ p: S.flash.slice(0, 3), s: 62, c: [1, 0.66, 0.34], a: Math.min(0.8, S.flash[3] * 0.4) }); put(eyes, 1);
  if (S.trail.length > 1) { let n = 0; for (const r of S.trail) { const a = 1 - r.age / 0.17; strip.a.set([...r.a, a, 0.05, ...r.b, a, 1], n); n += 10; if (n >= 1990) break; } bind(pTrail); gl.disable(gl.CULL_FACE); gl.bindVertexArray(strip.vao); gl.bindBuffer(gl.ARRAY_BUFFER, strip.b); gl.bufferSubData(gl.ARRAY_BUFFER, 0, strip.a.subarray(0, n)); gl.drawArrays(gl.TRIANGLE_STRIP, 0, n / 5); }
  gl.depthMask(true); gl.disable(gl.BLEND); gl.bindVertexArray(null);
}

// ------------------------------------------------------------------------------------------------ the page
const $ = i => document.getElementById(i), fmt = v => v.toFixed(1).replace('.', ',');
function label() { const c = CLIPS[S.nome]; $('nome').textContent = c.nome; $('texto').textContent = c.texto; $('aviso').textContent = (c.pesado ? 'Golpe pesado, derruba. ' : '') + (c.aviso ? 'Aviso antes do golpe: ' + fmt(c.aviso) + ' s' : c.aberto ? 'Peito aberto por ' + fmt(c.aberto[1] - c.aberto[0]) + ' s' : ''); for (const b of document.querySelectorAll('[data-g]')) b.setAttribute('aria-pressed', String(b.dataset.g === S.nome)); $('demo').setAttribute('aria-pressed', String(S.demo !== null)); $('tempo').max = c.dur; }
for (const g in CLIPS) { const b = document.createElement('button'); b.dataset.g = g; b.textContent = CLIPS[g].nome; b.onclick = () => { S.demo = null; S.play = true; pausa(); start(g); }; $('golpes').append(b); }
function pausa() { $('pausa').textContent = S.play ? 'Pausar' : 'Continuar'; }
$('pausa').onclick = () => { S.play = !S.play; pausa(); };
$('demo').onclick = () => { S.demo = 0; S.play = true; pausa(); start(DEMO[0]); };
$('boneco').onclick = e => { S.boneco = !S.boneco; e.currentTarget.setAttribute('aria-pressed', String(S.boneco)); };
for (const b of document.querySelectorAll('[data-v]')) b.onclick = () => { S.speed = +b.dataset.v; for (const q of document.querySelectorAll('[data-v]')) q.setAttribute('aria-pressed', String(q === b)); };
function seek(t) { const n = S.nome, d = S.demo; start(n); S.demo = d; S.parts = []; S.shake = 0; const m = Math.max(1, Math.round(t * 120)); Som.mute = true; for (let i = 0; i < m; i++) tick(1 / 120); Som.mute = false; S.stop = 0; }
$('tempo').oninput = e => { S.play = false; S.demo = null; pausa(); const d = S.drag.slice(); seek(+e.target.value); S.drag = d; label(); };
const ptr = new Map(); let pinch = 0;
cv.addEventListener('pointerdown', e => { ptr.set(e.pointerId, [e.clientX, e.clientY]); cv.setPointerCapture(e.pointerId); });
cv.addEventListener('pointermove', e => { if (!ptr.has(e.pointerId)) return; const p = ptr.get(e.pointerId); if (ptr.size === 1) { S.drag[0] -= (e.clientX - p[0]) * 0.4; S.drag[1] += (e.clientY - p[1]) * 0.3; } ptr.set(e.pointerId, [e.clientX, e.clientY]); if (ptr.size === 2) { const [a, b] = [...ptr.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) S.drag[2] = clamp(S.drag[2] * pinch / d, 0.4, 3); pinch = d; } });
for (const n of ['pointerup', 'pointercancel']) cv.addEventListener(n, e => { ptr.delete(e.pointerId); pinch = 0; });
cv.addEventListener('wheel', e => { e.preventDefault(); S.drag[2] = clamp(S.drag[2] * Math.exp(e.deltaY * 0.001), 0.4, 3); }, { passive: false });
let last = 0, parado = false; function frame(now) { if (parado) return; const dt = Math.min(0.05, (now - last) / 1000 || 0.016); last = now; advance(dt); draw(dt); if (document.activeElement !== $('tempo') || S.play) $('tempo').value = S.t; requestAnimationFrame(frame); }
window.palco = { S, CLIPS, foto(nome, t, cam) { parado = true; S.demo = null; S.nome = nome; seek(t); label(); S.goal = null; S.snap = true; if (cam) [S.yaw, S.pitch, S.dist] = cam; S.drag = [0, 0, 1]; S.shake = 0; draw(0.016); gl.finish(); } };
if (location.hash === '#foto') { parado = true; start('vigilia'); tick(1 / 120); } else { S.demo = 0; start(DEMO[0]); requestAnimationFrame(frame); }
