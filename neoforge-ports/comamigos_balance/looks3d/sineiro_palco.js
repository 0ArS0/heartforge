// The stage: draws the ringer, the marsh and the chapel, and plays the clips. Only for looking; nothing of this goes to the game.
'use strict';
const DATA = JSON.parse(document.getElementById('dados').textContent);
Rig.load(DATA); Nets.load(DATA, Rig.names);
const cv = document.getElementById('tela'), gl = cv.getContext('webgl2', { antialias: true, alpha: false });
if (!gl) document.getElementById('texto').textContent = 'Este navegador não abriu o desenho em 3D (WebGL 2). Tente no Chrome ou no Edge.';
const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
const LIGHT = V.norm([-0.50, 0.74, 0.52]), FOG = [0.030, 0.046, 0.058], WATER = 3, CAPELA = [-40 * 16, WATER - 40, -93 * 16];
const COMMON = `#version 300 es
precision highp float; precision highp int; precision highp sampler2DShadow;
`;
function program(vs, fs) {
  const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const o = gl.createShader(t); gl.shaderSource(o, COMMON + s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); gl.attachShader(p, o); }
  gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
  const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name.replace('[0]', ''); u[n] = gl.getUniformLocation(p, n); } return { p, u };
}
const VOX = `layout(location=0) in uvec4 aP; layout(location=1) in uvec2 aC; layout(location=2) in uvec4 aB; layout(location=3) in vec4 aW;
uniform mat4 uVP; uniform sampler2D uBones, uPal; uniform vec4 uStatic; uniform float uScale;
out vec3 vPos, vN, vRest; flat out vec4 vC; 
void main(){ int d=int(aP.w), ax=d/2; float s=(d&1)==0?1.:0.; vec3 c=vec3(0); c[ax]=s; c[(ax+1)%3]=float(gl_VertexID&1); c[(ax+2)%3]=float(gl_VertexID>>1); vec3 n=vec3(0); n[ax]=s*2.-1.;
 vec3 p=vec3(aP.xyz)+c; int ci=int(aC.x)+int(aC.y)*256; vC=texelFetch(uPal,ivec2(ci,0),0); vC.a*=255.;
 if(uScale>1.){ vPos=p*uScale+uStatic.xyz; vN=n; vRest=vec3(aP.xyz); }
 else { p-=vec3(64,0,64); vRest=vec3(aP.xyz); vec4 r0=vec4(0),r1=vec4(0),r2=vec4(0); for(int k=0;k<4;k++){ float w=aW[k]; if(w<=0.) continue; int b=int(aB[k]); r0+=w*texelFetch(uBones,ivec2(0,b),0); r1+=w*texelFetch(uBones,ivec2(1,b),0); r2+=w*texelFetch(uBones,ivec2(2,b),0);} 
  vec4 q=vec4(p,1); vPos=vec3(dot(r0,q),dot(r1,q),dot(r2,q)); vN=normalize(vec3(dot(r0.xyz,n),dot(r1.xyz,n),dot(r2.xyz,n))); }
 gl_Position=uVP*vec4(vPos,1); }`;
const SOME = `uniform float uSome; float h31(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
float gone(vec3 r, float a){ return uSome<=0.||a>2.5?1.: h31(floor(r/2.))*.34+r.y/112.*.9+.02-uSome*1.35; }`;
const SH = `uniform sampler2DShadow uSh; uniform mat4 uSM; float shadow(vec3 p, vec3 n){ vec4 q=uSM*vec4(p+n*1.1,1); vec3 c=q.xyz*.5+.5; if(any(lessThan(c,vec3(0)))||any(greaterThan(c,vec3(1)))) return 1.; float s=0.; for(int i=-1;i<2;i++) for(int j=-1;j<2;j++) s+=texture(uSh,vec3(c.xy+vec2(i,j)*.75/2048.,c.z-.0009)); return s/9.; }`;
const LIT = `uniform vec3 uEye,uL,uFog; uniform vec4 uFlash; vec3 fogged(vec3 c, vec3 p, float far){ float d=length(p-uEye); float w=(1.-exp(-d/far))*(.35+.65*exp(-max(p.y,0.)/420.)); return mix(c,uFog,w); } vec3 tone(vec3 c){ c*=1.55; c=c*(1.+c/5.)/(1.+c); return pow(clamp(c*1.06,0.,1.),vec3(1./2.2)); }`;
const pVox = program(VOX, `in vec3 vPos,vN,vRest; flat in vec4 vC; out vec4 o; uniform float uEyeGlow,uFar,uScale,uClip; ${SOME}${SH}${LIT}
void main(){ vec3 n=normalize(vN); vec3 b=pow(vC.rgb,vec3(2.2)); if(vPos.y<uClip) discard; float g=uScale>1.?1.:gone(vRest,vC.a); if(g<0.) discard;
 if(vC.a>1.5&&vC.a<2.5){ vec3 c=uScale>1.?vec3(2.6,1.05,.26)*(.5+b.g):mix(vec3(.01,.016,.018),vec3(.55,2.1,1.75)*(.55+b.g),min(uEyeGlow,1.))*max(1.,uEyeGlow); o=vec4(tone(uScale>1.?fogged(c,vPos,9000.):c),1); return; }
 vec3 v=normalize(uEye-vPos); float nl=max(dot(n,uL),0.), s=uScale>1.?1.:shadow(vPos,n); vec3 l=vec3(.050,.060,.094)*(.75+.35*n.y); l+=nl*s*vec3(.62,.72,.98)*.78; vec3 w=normalize(vec3(.12,.42,-.90)); l+=max(dot(n,w),0.)*vec3(.34,.62,.66)*.36; l+=max(dot(n,normalize(vec3(.55,.25,.80))),0.)*vec3(.62,.66,.60)*.20; l+=max(-n.y,0.)*vec3(.05,.10,.11);
 vec3 c=b*l*(uScale>1.?1.25:2.35); if(vC.a>.5){ vec3 h=normalize(v+uL); c+=(b*.7+.05)*pow(max(dot(n,h),0.),26.)*s*vec3(.9,1.,1.25)*1.9; h=normalize(v+w); c+=(b*.7+.05)*pow(max(dot(n,h),0.),18.)*vec3(.45,.85,.9)*.9; }
 vec3 f=uFlash.xyz-vPos; c+=b*max(dot(n,normalize(f)),0.)*uFlash.w*vec3(.75,.95,.85)*900./(dot(f,f)+300.);
 if(uSome>0.&&uScale<=1.) c+=vec3(.35,1.7,1.45)*smoothstep(.10,0.,g); o=vec4(tone(fogged(c,vPos,uScale>1.?2300.:uFar)),1); }`);
const pShadow = program(VOX, `in vec3 vPos,vN,vRest; flat in vec4 vC; ${SOME} void main(){ if(gone(vRest,vC.a)<0.) discard; }`);
const pGround = program(`layout(location=0) in vec2 a; uniform mat4 uVP; out vec3 vPos; uniform vec3 uAt; void main(){ vPos=vec3(a.x*5200.+uAt.x,0,a.y*5200.+uAt.z); gl_Position=uVP*vec4(vPos,1); }`, `in vec3 vPos; out vec4 o; uniform float uScroll; ${SH}${LIT}
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float ns(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
void main(){ vec2 p=vPos.xz+vec2(0,uScroll); vec2 px=floor(p), bl=floor(p/16.); float far=length(vPos-uEye), lod=smoothstep(500.,1500.,far); float r=mix(h(px),.5,lod), patchy=ns(bl*.13)+.35*(h(bl)-.5);
 vec3 grass=mix(vec3(.030,.036,.026),vec3(.056,.064,.042),r), dirt=mix(vec3(.040,.034,.030),vec3(.074,.062,.052),r), stone=mix(vec3(.105,.108,.112),vec3(.205,.208,.212),r);
 vec3 b=mix(grass,dirt,step(.60,patchy)); float way=abs(bl.x+.5+sin(bl.y*.16)*1.2)+1.4*(h(bl+7.)-.5); if(way<3.4){ b=mix(dirt,stone,step(.34,h(bl+3.))); vec2 m=mod(px,16.); float j=step(m.x,.5)+step(m.y,.5)+step(abs(m.y-8.),.5)+step(abs(m.x-(h(bl)>.5?5.:11.)),.5); if(h(bl+3.)>.34&&lod<.9) b*=j>0.?.52:1.; }
 float s=shadow(vPos,vec3(0,1,0)); vec3 l=vec3(.050,.060,.094)*1.1+max(uL.y,0.)*s*vec3(.62,.72,.98)*.78; vec3 c=b*l*1.55; vec3 f=uFlash.xyz-vPos; c+=b*uFlash.w*vec3(.75,.95,.85)*900.*max(f.y,2.)/(length(f)*(dot(f,f)+300.)); o=vec4(tone(fogged(c,vPos,1500.)),1); }`);
const pSky = program(`layout(location=0) in vec2 a; uniform mat4 uInv; out vec3 vD; void main(){ vec4 p=uInv*vec4(a,1,1), q=uInv*vec4(a,-1,1); vD=p.xyz/p.w-q.xyz/q.w; gl_Position=vec4(a,.99999,1); }`, `in vec3 vD; out vec4 o; ${LIT}
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
void main(){ vec3 d=normalize(vD); float up=max(d.y,0.); vec3 c=mix(vec3(.006,.009,.022),uFog*1.25,exp(-up*3.6)); vec2 g=vec2(atan(d.x,d.z)*210.,asin(clamp(d.y,-1.,1.))*210.); float s=h(floor(g)); c+=smoothstep(.9965,1.,s)*min(up*5.,1.)*vec3(.5,.55,.7);
 float m=max(abs(dot(d,normalize(cross(uL,vec3(0,1,0))))),abs(dot(d,normalize(cross(uL,cross(uL,vec3(0,1,0))))))); if(dot(d,uL)>0.){ c+=vec3(.10,.13,.20)*exp(-m*9.); if(m<.045) c=vec3(.95,1.02,1.15)*(.8+.3*h(floor(d.xy*90.))); }
 float a=atan(d.x,d.z); for(int k=0;k<2;k++){ float q=floor(a*46.+.5)/46., fk=float(k), t=(k==0?.115:.062)*(.62+.25*sin(q*3.+fk*2.)+.18*sin(q*8.+fk)+.08*sin(q*19.+3.*fk)); if(d.y<floor(t*110.)/110.) c=k==0?uFog*.92:uFog*.66; } o=vec4(tone(c),1); }`);
const pWater = program(`layout(location=0) in vec2 a; uniform mat4 uVP; out vec3 vPos; uniform vec3 uAt; void main(){ vPos=vec3(a.x*5200.+uAt.x,3.,a.y*5200.+uAt.z); gl_Position=uVP*vec4(vPos,1); }`, `in vec3 vPos; out vec4 o; uniform sampler2D uMir; uniform vec2 uRes; uniform float uTime,uScroll; uniform vec4 uRing[14]; ${SH}${LIT}
void main(){ vec3 p=vPos; vec2 q=(floor((p.xz+vec2(0,uScroll))/2.)+.5)*2., wq=(floor(p.xz/2.)+.5)*2.; float far=length(p-uEye), fade=1./(1.+far/520.); vec2 g=vec2(0);
 g+=vec2(.050,.030)*cos(q.x*.055+q.y*.021+uTime*.9); g+=vec2(-.026,.050)*cos(q.y*.088-q.x*.034+uTime*1.3); g+=vec2(.022,.030)*cos(q.x*.13+q.y*.17-uTime*1.9); g*=fade*.55; float crest=0.;
 for(int i=0;i<14;i++){ vec4 r=uRing[i]; if(r.w<=0.) continue; vec2 d=wq-r.xy; float l=length(d)+.01, w=4.+r.z*.06, k=(l-r.z)/w; if(abs(k)<3.){ float e=exp(-k*k)*r.w; g+=d/l*sin(k*2.6)*e*.55; crest+=exp(-k*k*2.2)*r.w; } }
 vec3 n=normalize(vec3(-g.x,1.,-g.y)), v=normalize(uEye-p); float F=.10+.90*pow(1.-max(dot(n,v),0.),3.2); vec2 uv=gl_FragCoord.xy/uRes+vec2(g.x,g.y*.6+abs(g.x)*.2)*.34; vec3 m=texture(uMir,clamp(uv,.002,.998)).rgb; m=pow(m,vec3(2.2));
 float s=shadow(p,vec3(0,1,0)); vec3 c=m*F*1.05+vec3(.010,.020,.021)*(1.-F)*(.45+.55*s); vec3 h=normalize(v+uL); c+=vec3(.55,.7,.8)*pow(max(dot(n,h),0.),220.)*1.1*s; c+=vec3(.20,.27,.27)*min(crest,1.4)*.55; vec3 f=uFlash.xyz-p; c+=vec3(.25,.42,.40)*uFlash.w*260./(dot(f,f)+420.);
 float fw=(1.-exp(-far/2300.)); c=mix(pow(clamp(c,0.,1.),vec3(1./2.2)),tone(uFog),fw*.92); o=vec4(c,1.)*mix(.72+.28*F,1.,min(crest+fw,1.)); }`);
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
const mir = { w: 0, h: 0, tex: gl.createTexture(), dep: gl.createRenderbuffer(), fb: gl.createFramebuffer() };
function mirror(w, h) { if (mir.w === w && mir.h === h) return; mir.w = w; mir.h = h; gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, mir.tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); for (const q of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, q, gl.LINEAR); for (const q of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, q, gl.CLAMP_TO_EDGE); gl.bindRenderbuffer(gl.RENDERBUFFER, mir.dep); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h); gl.bindFramebuffer(gl.FRAMEBUFFER, mir.fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, mir.tex, 0); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, mir.dep); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.activeTexture(gl.TEXTURE0); }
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
const S = { nome: 'vigilia', t: 0, speed: 1, play: true, was: null, w: 1, B: null, P: null, origin: [0, 0], stop: 0, shake: 0, parts: [], rings: [], waves: [], trail: [], flash: [0, 0, 0, 0], scroll: 0, foe: null, demo: null, yaw: 38, pitch: 10, dist: 150, at: [0, 48, 0], drag: [0, 0, 1], clock: 0, boneco: true, som: false };
const rnd = (a, b) => a + (b - a) * Math.random();
const Som = { // a bell that was cast low and cracked; water; weight
  on() { if (!this.c) { this.c = new (window.AudioContext || window.webkitAudioContext)(); this.g = this.c.createGain(); this.g.gain.value = 0.55; const l = this.c.createDynamicsCompressor(); this.g.connect(l); l.connect(this.c.destination); const n = this.c.sampleRate * 2, b = this.noise = this.c.createBuffer(1, n, this.c.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1; } this.c.resume(); },
  tone(f, a, d, when, drop) { const c = this.c, o = c.createOscillator(), g = c.createGain(), t = c.currentTime + (when || 0); o.frequency.setValueAtTime(f, t); if (drop) o.frequency.exponentialRampToValueAtTime(drop, t + d * 0.6); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(a, t + 0.004); g.gain.exponentialRampToValueAtTime(0.0001, t + d); o.connect(g); g.connect(this.g); o.start(t); o.stop(t + d + 0.05); },
  hiss(a, d, f, q, type) { const c = this.c, s = c.createBufferSource(), g = c.createGain(), l = c.createBiquadFilter(), t = c.currentTime; s.buffer = this.noise; l.type = type || 'lowpass'; l.frequency.setValueAtTime(f, t); l.frequency.exponentialRampToValueAtTime(Math.max(60, f * 0.3), t + d); l.Q.value = q || 0.7; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(a, t + 0.012); g.gain.exponentialRampToValueAtTime(0.0001, t + d); s.connect(l); l.connect(g); g.connect(this.g); s.start(t, Math.random()); s.stop(t + d + 0.05); },
  bell(a) { if (!S.som) return; const f = 92; [[0.5, 0.50, 9], [1, 0.55, 7], [1.188, 0.42, 5], [1.506, 0.22, 3.6], [2, 0.40, 3.2], [2.52, 0.16, 2.0], [2.67, 0.14, 1.7], [3.01, 0.18, 1.5], [4.17, 0.10, 0.9], [5.43, 0.07, 0.5]].forEach(([m, v, d]) => { const k = a * v * 0.5, l = d * (0.45 + 0.55 * a); this.tone(f * m, k, l); this.tone(f * m * 1.0045, k * 0.5, l * 0.9); }); this.hiss(0.10 * a, 0.10, 3200, 1, 'bandpass'); },
  splash(a) { if (!S.som) return; this.hiss(0.34 * a, 0.35 + 0.5 * a, 1500 + 900 * a, 0.5); },
  thud(a) { if (!S.som) return; this.tone(74, 0.7 * a, 0.45, 0, 34); this.hiss(0.25 * a, 0.25, 300, 0.6); },
  cut(a) { if (!S.som) return; this.hiss(0.16 * a, 0.34, 700, 1.4, 'bandpass'); },
  iron(a) { if (!S.som) return; for (let i = 0; i < 4; i++) this.tone(rnd(900, 2300), 0.035 * a, 0.09, i * rnd(0.02, 0.05)); }
};
const ring = (x, z, amp, speed, life) => { S.rings.push({ x, z, r: 2, amp, speed: speed || 46, life: life || 1.5, age: 0 }); if (S.rings.length > 14) S.rings.shift(); };
function spray(p, n, v, up, size) { for (let i = 0; i < n && S.parts.length < 1100; i++) { const a = rnd(0, 6.28), s = rnd(0.15, 1) * v; S.parts.push({ p: [p[0] + rnd(-3, 3), WATER + 0.5, p[2] + rnd(-3, 3)], v: [Math.cos(a) * s, rnd(0.25, 1) * up, Math.sin(a) * s], g: 430, d: 0.992, s: size * rnd(0.5, 1.3), life: rnd(0.4, 1.1), age: 0, c: [0.42, 0.56, 0.58], a: 0.75, agua: true }); } }
function splash(p, a) { spray(p, Math.round(26 * a), 52 * Math.sqrt(a), 118 * Math.sqrt(a), 1.5 + 0.5 * a); ring(p[0], p[2], Math.min(1.5, 0.55 * a + 0.2), 42 + 26 * a, 1.1 + 0.5 * a); Som.splash(Math.min(1, 0.45 * a)); }
function sparks(p, n, v, c) { for (let i = 0; i < n && S.parts.length < 1100; i++) { const a = rnd(0, 6.28), s = rnd(0.3, 1) * v; S.parts.push({ p: p.slice(), v: [Math.cos(a) * s, rnd(0.1, 1.1) * v, Math.sin(a) * s], g: 560, d: 0.99, s: rnd(0.5, 1.3), life: rnd(0.2, 0.65), age: 0, c: c || [2.4, rnd(0.8, 1.4), 0.3], a: 1, hot: true }); } }
function hit(at, arg) { const c = CLIPS[S.nome]; if (!S.foe || !S.boneco || !c.alvo) return false; const d = c.empurra || V.norm([c.alvo[0], 0, c.alvo[1]]); S.foe.v = [d[0] * 190 * arg, 155 * arg, d[2] * 190 * arg]; S.foe.hit = true; return true; }
const PISA = [[60, 104], [20, 128], [-26, 118], [-64, 86]];                                                                       // where the one who will not stand still goes
function jorra(x, z) { for (let i = 0; i < 70 && S.parts.length < 1150; i++) { const a = rnd(0, 6.28), r = rnd(0, 9); S.parts.push({ p: [x + Math.cos(a) * r, WATER + 1, z + Math.sin(a) * r], v: [Math.cos(a) * rnd(4, 40), rnd(120, 360), Math.sin(a) * rnd(4, 40)], g: 430, d: 0.994, s: rnd(1.2, 3.4), life: rnd(0.6, 1.5), age: 0, c: [0.40, 0.72, 0.70], a: 0.8, agua: true }); } splash([x, 1, z], 2.2); ring(x, z, 1.2, 110, 1.4); S.shake = Math.max(S.shake, 2.6); Som.thud(0.6); }
function happen(e, B) {
  if (e[1] === 'puxa') { S.sobe = 1.5; Som.splash(1); S.shake = 2.2; return; }
  if (e[1] === 'pancada') { const p = B.ball; splash(p, 1.4); sparks([p[0], 14, p[2]], 30, 160); Som.thud(0.9); Som.iron(2); S.flash = [p[0], 16, p[2], 1.2]; S.shake = 3.4; S.stop = 0.08; if (S.foe && S.boneco) { const to = CLIPS.punho.alvo, f = S.foe; f.v = [(S.origin[0] + to[0] - f.at[0]) / 0.46, 128, (S.origin[1] + to[1] - f.at[1]) / 0.46]; f.hit = true; f.puxa = 0.46; } return; }
  if (e[1] === 'marca') { const q = PISA[e[2]]; S.marcas.push({ x: S.origin[0] + q[0], z: S.origin[1] + q[1], i: e[2], age: 0 }); if (S.foe && e[2] < 2) S.foe.vai = [S.origin[0] + PISA[e[2] + 1][0], S.origin[1] + PISA[e[2] + 1][1], 0.30]; return; }
  if (e[1] === 'jorro') { const m = S.marcas.find(m => m.i === e[2]); S.marcas = S.marcas.filter(m => m.i !== e[2]); if (m) jorra(m.x, m.z); return; }
  const [, kind, arg, stop] = e, foot = k => M.at(B['ft' + k], [Rig.piv['ft' + k][0], 0, Rig.piv['ft' + k][2] + 5]), knee = k => M.at(B['sh' + k], [Rig.piv['sh' + k][0], 20, Rig.piv['sh' + k][2]]), lip = M.at(Hang.bell(B, S.P || {}), Rig.sino.lip);
  const shake = v => S.shake = Math.max(S.shake, v), flash = (p, v) => S.flash = [p[0], Math.max(12, p[1]), p[2], v];
  if (kind === 'pe') { const a = stop || 1; splash(foot(arg), 0.55 * a); Som.thud(0.45 * a); shake(0.9 * a); }
  if (kind === 'joelho') { const a = stop; splash(knee(arg), 1.3 * a); Som.thud(0.8 * a); shake(3.0 * a); }
  if (kind === 'mao') { splash(M.at(B['ha' + arg], Rig.piv['ha' + arg]), 0.7); shake(1.2); Som.thud(0.4); }
  if (kind === 'sai') { splash(B.ball, 0.9); Som.iron(1); }
  if (kind === 'cai') { splash(B.ball, 1.3 * arg); Som.thud(0.6 * arg); Som.iron(1); shake(2 * arg); }
  if (kind === 'corte') Som.cut(1);
  if (kind === 'esmaga') { const p = B.ball; splash(p, 3.2 * arg); ring(p[0], p[2], 1.3, 130, 1.5); sparks([p[0], 5, p[2]], 34, 170); flash(p, 1.4); Som.thud(1); Som.bell(0.22); shake(6.5 * arg); S.stop = stop; hit(p, arg); }
  if (kind === 'punho') { const p = M.at(B.haL, Rig.piv.haL); splash(p, 2.4); ring(p[0], p[2], 1.1, 105, 1.3); flash(p, 0.9); Som.thud(0.95); shake(4.6); S.stop = stop; hit(p, arg); }
  if (kind === 'golpe') { const c = CLIPS[S.nome]; let p = M.at(B.chest, [0, 52, 22]); if (c.alvo) { if (!S.foe || !S.boneco) return; p = [S.foe.at[0], 20, S.foe.at[1]]; hit(p, arg); } sparks(p, 26 * arg, 165); flash(p, 1.5 * arg); S.stop = stop; shake(3.2 * arg); Som.thud(0.7); }
  if (kind === 'dobre') { const p = B.ball; Hang.va += 130 * arg; Som.bell(Math.min(1, 0.85 * arg)); sparks(p, 30, 150, [1.5, 2.2, 1.7]); flash(p, 2.0 * arg); shake(3.6 * arg); S.stop = 0.07; ring(0 + S.origin[0], S.origin[1], 1.0 * arg, 150, 1.7); ring(S.origin[0], S.origin[1], 0.6 * arg, 105, 1.7); }
  if (kind === 'onda') S.waves.push({ x: S.origin[0], z: S.origin[1], r: 12, age: 0 });
  if (kind === 'baque') { const p = [lip[0], 1, lip[2] - 10]; splash(p, 4); ring(p[0], p[2], 1.4, 140, 1.6); ring(p[0], p[2], 0.8, 95, 1.6); Som.bell(1); Som.thud(1); flash(p, 1.2); shake(7.5); S.stop = stop; hit(p, arg); }
  if (kind === 'solta') { const p = M.at(B.chest, Rig.piv.bell); sparks(p, 26, 130); Som.iron(2.5); shake(1.5); }
  if (kind === 'sino') { splash([lip[0], 1, lip[2]], 4.2); ring(lip[0], lip[2], 1.4, 130, 1.8); Som.bell(1); Som.thud(1); shake(7); flash([lip[0], 14, lip[2]], 1.0); S.stop = 0.09; }
  if (kind === 'dobre2') { Som.bell(arg); ring(lip[0], lip[2], arg * 1.4, 70, 2); }
}
function start(nome, soft) {
  const c = CLIPS[nome]; if (soft && S.P) { S.was = { ...S.P }; S.w = 0; const z = S.P.z || 0; S.origin = [S.origin[0], S.origin[1] + z]; S.was.z = 0; } else { S.was = null; S.w = 1; S.origin = [0, 0]; S.scroll = 0; S.at = [0, 48, 0]; S.parts = []; }
  S.nome = nome; S.t = 0; S.trail = []; S.marcas = []; S.sobe = 0; S.rings = []; S.waves = []; S.ball = null; S.stop = 0; S.fresh = !soft; S.foe = c.alvo ? { at: [S.origin[0] + c.alvo[0], S.origin[1] + c.alvo[1]], y: 0, v: [0, 0, 0], r: 0, hit: false } : null;
  if (S.auto !== false) { S.goal = c.cam; if (!soft) { [S.yaw, S.pitch, S.dist] = c.cam; S.drag = [0, 0, 1]; } } label();
}
function posed(t) { let P = pose(S.nome, t); if (S.was && S.w < 1) P = crossfade(S.was, P, ease(0, 1, S.w)); P.x = (P.x || 0) + S.origin[0]; P.z = (P.z || 0) + S.origin[1]; return P; }
function tick(h) { // one step of 1/120 s of his time
  const c = CLIPS[S.nome], t0 = S.t; S.t += h; S.clock += h; if (S.w < 1) S.w = Math.min(1, S.w + h / 0.34);
  let wrapped = false; if (S.t >= c.dur) { if (c.loop) { S.t -= c.dur; wrapped = true; } else S.t = c.dur; }
  const P = posed(S.t), B = Rig.solve(P), v = c.chao || 0; S.scroll += v * h; S.P = { ...P, x: P.x - S.origin[0], z: P.z - S.origin[1] }; S.full = P; S.B = B;
  if (S.fresh || !Hang.p) { Hang.reset(B, P); S.fresh = false; }
  const rang = Hang.step(B, P, h, [14, 0, -20 - 1.5 * v]); if (rang > 0 && !(P.solta > 0.3)) { Som.bell(rang * 0.42); if (rang > 0.3) ring(B.root.t[0], B.root.t[2], rang * 0.5, 70, 1.2); }
  for (const e of c.ev) if ((e[0] > t0 && e[0] <= S.t) || (wrapped && e[0] > t0)) happen(e, B);
  const ball = B.ball, prev = S.ball || ball, sp = V.len(V.sub(ball, prev)) / h; S.ball = ball.slice();
  if (ball[1] < 11 && (sp > 30 || c.arrasta) && Math.random() < (c.arrasta ? 0.05 : 0.5)) { if (c.risca || c.arrasta) spray(ball, c.arrasta ? 1 : 3, 26 + sp * 0.03, c.arrasta ? 34 : 70, 1.5); if (Math.random() < 0.3) ring(ball[0], ball[2], 0.32, 34, 1.0); }
  const on = c.rastro && S.t > c.rastro[0] && S.t < c.rastro[1]; if (on) { const d = V.norm(V.sub(ball, B.hold)); S.trail.push({ a: V.add(ball, V.mul(d, -7)), b: V.add(ball, V.mul(d, 8)), age: 0 }); } for (const q of S.trail) q.age += h; while (S.trail.length && S.trail[0].age > 0.20) S.trail.shift();
  if (c.fase && (c.fase === 2 || S.t > 2) && Math.random() < 0.22) { const a = rnd(0, 6.28), r = rnd(16, 46); S.parts.push({ p: [B.root.t[0] + Math.cos(a) * r, WATER + 1, B.root.t[2] + Math.sin(a) * r], v: [-Math.sin(a) * 14, rnd(16, 52), Math.cos(a) * 14], g: -10, d: 0.992, s: rnd(0.5, 1.5), life: rnd(0.9, 2.2), age: 0, c: [0.3, rnd(1.1, 1.6), 1.25], a: 1, hot: true }); }
  if (S.sobe > 0) { S.sobe -= h; for (let i = 0; i < 5 && S.parts.length < 1100; i++) { const a = rnd(0, 6.28), r = 58 - 20 * (1 - S.sobe / 1.5); S.parts.push({ p: [B.root.t[0] + Math.cos(a) * r, WATER + 1, B.root.t[2] + 10 + Math.sin(a) * r], v: [-Math.cos(a) * 34 - Math.sin(a) * 95, rnd(90, 230), -Math.sin(a) * 34 + Math.cos(a) * 95], g: 150, d: 0.992, s: rnd(1, 2.8), life: rnd(0.7, 1.3), age: 0, c: [0.38, 0.72, 0.70], a: 0.75, agua: true }); } }
  for (const m of S.marcas) { m.age += h; if (Math.random() < 0.5 && S.parts.length < 1100) { const a = rnd(0, 6.28), r = 15 * Math.sqrt(Math.random()); S.parts.push({ p: [m.x + Math.cos(a) * r, WATER + 0.6, m.z + Math.sin(a) * r], v: [0, rnd(20, 60 + 60 * m.age), 0], g: 260, d: 0.99, s: rnd(0.8, 2), life: 0.5, age: 0, c: [0.5, 1.2, 1.1], a: 0.9, agua: true }); } if (m.age - (m.w || -1) > 0.2) { m.w = m.age; ring(m.x, m.z, 0.5, 46, 0.5); } }
  if (S.foe && S.foe.vai && !S.foe.hit) { const f = S.foe, g = f.vai; if ((g[2] -= h) < 0) { const d = [g[0] - f.at[0], g[1] - f.at[1]], l = Math.hypot(...d); if (l > 1) { const s = Math.min(l, 92 * h); f.at[0] += d[0] / l * s; f.at[1] += d[1] / l * s; } } }
  for (const w of S.waves) { w.age += h; w.r += 145 * h; for (let i = 0; i < 2; i++) { const a = rnd(0, 6.28); if (S.parts.length < 1100) S.parts.push({ p: [w.x + Math.cos(a) * w.r, WATER + 1, w.z + Math.sin(a) * w.r], v: [Math.cos(a) * 60, rnd(40, 105), Math.sin(a) * 60], g: 430, d: 0.99, s: rnd(1, 2.4), life: rnd(0.3, 0.6), age: 0, c: [0.5, 0.72, 0.70], a: 0.8, agua: true }); } } S.waves = S.waves.filter(w => w.age < 1.5);
  for (const q of S.rings) { q.age += h; q.r += q.speed * h; q.z -= v * h; } S.rings = S.rings.filter(q => q.age < q.life);
  for (const q of S.parts) { q.age += h; q.v[1] -= q.g * h; const d = Math.pow(q.d, h * 120); for (let i = 0; i < 3; i++) { q.v[i] *= d; q.p[i] += q.v[i] * h; } q.p[2] -= v * h; if (q.g > 0 && q.p[1] < WATER) q.age = q.life; } S.parts = S.parts.filter(q => q.age < q.life);
  if (c.c.some && P.some > 0.01 && P.some < 0.97 && S.parts.length < 1000) for (let i = 0; i < 2; i++) { const y = P.some * 74 + rnd(-8, 8); S.parts.push({ p: [S.origin[0] + rnd(-20, 20), Math.max(4, y * 0.9), S.origin[1] + rnd(-14, 26)], v: [rnd(-8, 12), rnd(6, 30), rnd(-14, 6)], g: -6, d: 0.992, s: rnd(0.5, 1.3), life: rnd(1.0, 2.8), age: 0, c: [0.35, rnd(1.2, 1.7), 1.3], a: 1, hot: true }); }
  if (S.foe && S.foe.hit) { const f = S.foe; f.v[1] -= 560 * h; f.at[0] += f.v[0] * h; f.at[1] += f.v[2] * h; f.y += f.v[1] * h; if (!(f.puxa > 0)) f.r = Math.min(88, f.r + 260 * h); else if ((f.puxa -= h) <= 0) { f.hit = false; f.v = [0, 0, 0]; f.y = 0; } if (f.y < 0) { f.y = 0; if (f.v[1] < -60) splash([f.at[0], 1, f.at[1]], 0.9); f.v[1] = 0; f.v[0] *= 0.90; f.v[2] *= 0.90; } }
  S.shake *= Math.pow(0.0016, h * 1.6); S.flash[3] *= Math.pow(0.00002, h);
}
const DEMO = ['vigilia', 'desafio', 'passo', 'martelo', 'giro', 'punho', 'sentada', 'dobre', 'quebra', 'cheia', 'carrilhao', 'arrasto', 'afogados', 'queda'];
function advance(dt) {
  if (!S.play) return; let left = dt * S.speed; if (S.stop > 0) { const u = Math.min(S.stop, left); S.stop -= u; left -= u; for (const q of S.parts) q.age += u * 0.2; }
  const h = 1 / 120; S.acc = (S.acc || 0) + left; let n = 0; while (S.acc >= h && n < 14) { S.acc -= h; tick(h); n++; if (S.stop > 0) { S.acc = 0; break; } } if (n === 14) S.acc = 0;
  const c = CLIPS[S.nome], over = c.loop ? S.demo !== null && S.t > 4.1 : S.t >= c.dur;
  if (over) { S.rest = (S.rest || 0) + dt * S.speed; if (S.demo !== null) { if (c.loop || S.rest > 0.12) { S.rest = 0; S.demo = (S.demo + 1) % DEMO.length; start(DEMO[S.demo], S.demo !== 0); } } else if (S.rest > 0.9) { S.rest = 0; start(S.nome); } } else S.rest = 0;
}

// ------------------------------------------------------------------------------------------------ drawing
function draw(dt) {
  const k = Math.min(2, window.devicePixelRatio || 1), W = Math.round(cv.clientWidth * k), H = Math.round(cv.clientHeight * k); if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
  if (!S.B) tick(1 / 120); const B = S.B, P = S.P; B.alvo = S.foe && S.boneco ? { r: M.rmul(M.ry(Math.atan2(-S.foe.at[0] + B.root.t[0], -S.foe.at[1] + B.root.t[2]) / rad), M.rx(-S.foe.r)), t: [S.foe.at[0], S.foe.y + Math.sin(S.foe.r * rad) * 2, S.foe.at[1]] } : { r: [0, 0, 0, 0, 0, 0, 0, 0, 0], t: [0, -50, 0] };
  Hang.bones(B, S.full, bones); gl.bindTexture(gl.TEXTURE_2D, texBones); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 3, Rig.count, gl.RGBA, gl.FLOAT, bones);
  const f = 1 - Math.exp(-dt * 5), go = S.goal; if (go) { S.yaw += (((go[0] - S.yaw + 540) % 360) - 180) * f * 0.6; S.pitch += (go[1] - S.pitch) * f * 0.6; S.dist += (go[2] - S.dist) * f * 0.6; }
  const want = [B.root.t[0], 46 + 0.6 * (P.by || 0), B.root.t[2] + (CLIPS[S.nome].olha || 2)]; S.at = V.mix(S.at, want, S.snap ? 1 : 1 - Math.exp(-dt * 7));
  const narrow = Math.max(1, 1.25 * cv.height / cv.width), ya = (S.yaw + S.drag[0]) * rad, pi = clamp(S.pitch + S.drag[1], -2, 80) * rad, D = S.dist * S.drag[2] * narrow, sk = S.shake, T = S.clock * 60; const at = V.add(S.at, [sk * 0.34 * Math.sin(T * 1.9), sk * 0.42 * Math.sin(T * 2.7 + 1), sk * 0.2 * Math.sin(T * 2.2)]);
  const eye = V.add(at, [Math.sin(ya) * Math.cos(pi) * D, Math.sin(pi) * D, Math.cos(ya) * Math.cos(pi) * D]); eye[1] = Math.max(8, eye[1]);
  const VP = X.mul(X.persp(44, cv.width / cv.height, 4, 7000), X.look(eye, at)), SM = X.mul(X.ortho(190, 10, 1000), X.look(V.add(S.at, V.mul(LIGHT, 420)), S.at));
  const bind = p => { gl.useProgram(p.p); const u = p.u; u.uVP && gl.uniformMatrix4fv(u.uVP, false, VP); u.uSM && gl.uniformMatrix4fv(u.uSM, false, SM); u.uEye && gl.uniform3fv(u.uEye, eye); u.uL && gl.uniform3fv(u.uL, LIGHT); u.uFog && gl.uniform3fv(u.uFog, FOG); u.uFlash && gl.uniform4fv(u.uFlash, S.flash); u.uBones && gl.uniform1i(u.uBones, 0); u.uPal && gl.uniform1i(u.uPal, 1); u.uSh && gl.uniform1i(u.uSh, 2); u.uSome && gl.uniform1f(u.uSome, P.some || 0); u.uScale && gl.uniform1f(u.uScale, 1); u.uFar && gl.uniform1f(u.uFar, 5200); return u; };
  gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, null); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, texPal); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, texBones);
  gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.depthMask(true); gl.bindFramebuffer(gl.FRAMEBUFFER, fbo); gl.viewport(0, 0, 2048, 2048); gl.clear(gl.DEPTH_BUFFER_BIT); let u = bind(pShadow); gl.uniformMatrix4fv(u.uVP, false, SM); gl.bindVertexArray(hero.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, hero.n); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  const sky = vp => { gl.depthMask(false); const q = bind(pSky); gl.uniformMatrix4fv(q.uInv, false, X.inv(vp)); gl.bindVertexArray(vaoQuad); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.depthMask(true); };
  const all = (vp, clip) => { const q = bind(pVox); gl.uniformMatrix4fv(q.uVP, false, vp); gl.uniform1f(q.uClip, clip); gl.uniform1f(q.uEyeGlow, P.eye === undefined ? 1 : Math.max(0, P.eye)); gl.bindVertexArray(hero.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, hero.n); gl.uniform1f(q.uScale, 16); gl.uniform4f(q.uStatic, tw[0], tw[1], tw[2], 0); gl.bindVertexArray(tower.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, tower.n); };
  const tw = [CAPELA[0], CAPELA[1], B.root.t[2] * 0.96 + CAPELA[2]], FL = new Float32Array([1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 0, 2 * WATER, 0, 1]), MVP = X.mul(VP, FL);
  gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, texSh); gl.activeTexture(gl.TEXTURE0); mirror(cv.width >> 1, cv.height >> 1); gl.bindTexture(gl.TEXTURE_2D, texBones); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, null); gl.activeTexture(gl.TEXTURE0);
  gl.bindFramebuffer(gl.FRAMEBUFFER, mir.fb); gl.viewport(0, 0, mir.w, mir.h); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); sky(MVP); all(MVP, WATER); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  gl.viewport(0, 0, cv.width, cv.height); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); sky(VP);
  u = bind(pGround); gl.uniform3fv(u.uAt, [S.at[0], 0, S.at[2]]); gl.uniform1f(u.uScroll, S.scroll % 16000); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); all(VP, -99);
  gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, mir.tex); gl.activeTexture(gl.TEXTURE0); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); u = bind(pWater); gl.uniform1i(u.uMir, 3); gl.uniform2f(u.uRes, cv.width, cv.height); gl.uniform1f(u.uTime, S.clock); gl.uniform1f(u.uScroll, S.scroll % 16000); gl.uniform3fv(u.uAt, [S.at[0], 0, S.at[2]]);
  const rg = new Float32Array(56); [...S.waves.map(w => [w.x, w.z, w.r, 1.5 * (1 - w.age / 1.5)]), ...S.rings.map(q => [q.x, q.z, q.r, q.amp * Math.pow(1 - q.age / q.life, 1.4)])].slice(0, 14).forEach((q, n) => rg.set(q, n * 4)); gl.uniform4fv(u.uRing, rg); gl.bindVertexArray(vaoQuad); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.depthMask(true);
  // what glows and what flies
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); const put = (list, round) => { let n = 0; for (const q of list) { if (n >= 1600) break; dots.a.set([...q.p, q.s, ...q.c, q.a], n++ * 8); } if (!n) return; const v = bind(pDot); gl.uniform1f(v.uH, cv.height / Math.tan(22 * rad) / 2); gl.uniform1f(v.uRound, round); gl.bindVertexArray(dots.vao); gl.bindBuffer(gl.ARRAY_BUFFER, dots.b); gl.bufferSubData(gl.ARRAY_BUFFER, 0, dots.a.subarray(0, n * 8)); gl.drawArrays(gl.POINTS, 0, n); };
  put(S.parts.map(q => ({ p: q.p, s: q.s * (q.hot ? 1 : 1 + q.age), c: q.hot ? q.c : V.mul(q.c, 0.8), a: q.a * (1 - q.age / q.life) })), 0);
  const e = Math.max(0, P.eye === undefined ? 1 : P.eye), eyes = [3.0, -3.0].map(x => ({ p: M.at(B.head, [x, 62.5, 39.4]), s: 6.5 * (0.8 + 0.2 * e), c: [0.20, 1.0, 0.82], a: 0.26 * e * (1 - ease(0, 0.5, P.some || 0)) }));
  const q = 1 + 0.05 * Math.sin(S.clock * 9) + 0.04 * Math.sin(S.clock * 23), spot = (x, y, z) => [tw[0] + (x + 40) * 16, tw[1] + y * 16, tw[2] + (z + 40) * 16]; eyes.push({ p: spot(-2.4, 4.8, 14.4), s: 120 * q, c: [1, 0.45, 0.14], a: 0.30 }, { p: spot(0.3, 5.6, 9), s: 260 * q, c: [1, 0.42, 0.12], a: 0.16 }); if (S.flash[3] > 0.05) eyes.push({ p: S.flash.slice(0, 3), s: 70, c: [0.55, 0.95, 0.80], a: Math.min(0.55, S.flash[3] * 0.4) }); put(eyes, 1);
  if (S.trail.length > 1) { let n = 0; for (const r of S.trail) { const a = 1 - r.age / 0.20; strip.a.set([...r.a, a, 0.05, ...r.b, a, 1], n); n += 10; if (n >= 1990) break; } bind(pTrail); gl.disable(gl.CULL_FACE); gl.bindVertexArray(strip.vao); gl.bindBuffer(gl.ARRAY_BUFFER, strip.b); gl.bufferSubData(gl.ARRAY_BUFFER, 0, strip.a.subarray(0, n)); gl.drawArrays(gl.TRIANGLE_STRIP, 0, n / 5); }
  gl.depthMask(true); gl.disable(gl.BLEND); gl.bindVertexArray(null);
}

// ------------------------------------------------------------------------------------------------ the page
const $ = i => document.getElementById(i), fmt = v => v.toFixed(1).replace('.', ',');
function label() { const c = CLIPS[S.nome]; $('nome').textContent = c.nome; $('texto').textContent = c.texto; $('aviso').textContent = c.aviso ? 'Aviso antes do golpe: ' + fmt(c.aviso) + ' s' : c.aberto ? 'Cabeça ao alcance por ' + fmt(c.aberto[1] - c.aberto[0]) + ' s' : ''; for (const b of document.querySelectorAll('[data-g]')) b.setAttribute('aria-pressed', String(b.dataset.g === S.nome)); $('demo').setAttribute('aria-pressed', String(S.demo !== null)); $('tempo').max = c.dur; }
for (const g in CLIPS) { const b = document.createElement('button'); b.dataset.g = g; b.textContent = CLIPS[g].nome; b.onclick = () => { S.demo = null; S.play = true; pausa(); start(g); }; $('golpes').append(b); }
function pausa() { $('pausa').textContent = S.play ? 'Pausar' : 'Continuar'; }
$('pausa').onclick = () => { S.play = !S.play; pausa(); };
$('demo').onclick = () => { S.demo = 0; S.play = true; pausa(); start(DEMO[0]); };
$('boneco').onclick = e => { S.boneco = !S.boneco; e.currentTarget.setAttribute('aria-pressed', String(S.boneco)); };
$('som').onclick = e => { S.som = !S.som; if (S.som) { Som.on(); Som.bell(0.5); } e.currentTarget.setAttribute('aria-pressed', String(S.som)); };
for (const b of document.querySelectorAll('[data-v]')) b.onclick = () => { S.speed = +b.dataset.v; for (const q of document.querySelectorAll('[data-v]')) q.setAttribute('aria-pressed', String(q === b)); };
function seek(t) { const n = S.nome, d = S.demo; start(n); S.demo = d; S.parts = []; S.shake = 0; const som = S.som; S.som = false; const m = Math.max(1, Math.round(t * 120)); for (let i = 0; i < m; i++) tick(1 / 120); S.stop = 0; S.som = som; }
$('tempo').oninput = e => { S.play = false; S.demo = null; pausa(); const d = S.drag.slice(); seek(+e.target.value); S.drag = d; label(); };
const ptr = new Map(); let pinch = 0;
cv.addEventListener('pointerdown', e => { ptr.set(e.pointerId, [e.clientX, e.clientY]); cv.setPointerCapture(e.pointerId); });
cv.addEventListener('pointermove', e => { if (!ptr.has(e.pointerId)) return; const p = ptr.get(e.pointerId); if (ptr.size === 1) { S.drag[0] -= (e.clientX - p[0]) * 0.4; S.drag[1] += (e.clientY - p[1]) * 0.3; } ptr.set(e.pointerId, [e.clientX, e.clientY]); if (ptr.size === 2) { const [a, b] = [...ptr.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) S.drag[2] = clamp(S.drag[2] * pinch / d, 0.4, 3); pinch = d; } });
for (const n of ['pointerup', 'pointercancel']) cv.addEventListener(n, e => { ptr.delete(e.pointerId); pinch = 0; });
cv.addEventListener('wheel', e => { e.preventDefault(); S.drag[2] = clamp(S.drag[2] * Math.exp(e.deltaY * 0.001), 0.4, 3); }, { passive: false });
let last = 0, parado = false; function frame(now) { if (parado) return; const dt = Math.min(0.05, (now - last) / 1000 || 0.016); last = now; advance(dt); draw(dt); if (document.activeElement !== $('tempo') || S.play) $('tempo').value = S.t; requestAnimationFrame(frame); }
window.palco = { S, CLIPS, foto(nome, t, cam) { parado = true; S.demo = null; S.nome = nome; seek(t); label(); S.goal = null; S.snap = true; if (cam) [S.yaw, S.pitch, S.dist] = cam; S.drag = [0, 0, 1]; S.shake = 0; draw(0.016); gl.finish(); } };
if (location.hash === '#foto') { parado = true; start('vigilia'); tick(1 / 120); } else { S.demo = 0; start(DEMO[0]); requestAnimationFrame(frame); }
