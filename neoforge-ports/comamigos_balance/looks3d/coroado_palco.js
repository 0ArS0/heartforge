// The stage: draws the beast, the ring of stones and those who kneel in it, and plays the clips. Only for looking; nothing of this goes to the game.
'use strict';
const DATA = JSON.parse(document.getElementById('dados').textContent);
Rig.load(DATA); Nets.load(DATA, Rig.names);
const cv = document.getElementById('tela'), gl = cv.getContext('webgl2', { antialias: true, alpha: false });
if (!gl) document.getElementById('texto').textContent = 'Este navegador não abriu o desenho em 3D (WebGL 2). Tente no Chrome ou no Edge.';
const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
const LIGHT = V.norm([-0.46, 0.72, 0.52]), FOG = [0.026, 0.040, 0.072], PRINTS = 26, RINGS = 8;
// where the people kneel, in blocks from the middle of the ring
const POVO = [[-4.9, -8.0], [4.9, -8.2], [8.6, -4.6], [-6.6, 8.8], [9.9, 0.9], [-10.3, 2.6], [-9.0, 6.6], [8.9, 6.0], [6.8, 9.8]];
const COMMON = `#version 300 es
precision highp float; precision highp int; precision highp sampler2DShadow;
`;
function program(vs, fs) {
  const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const o = gl.createShader(t); gl.shaderSource(o, COMMON + s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); gl.attachShader(p, o); }
  gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
  const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name.replace('[0]', ''); u[n] = gl.getUniformLocation(p, n); } return { p, u };
}
const HIDES = 48, VOX = `#define HIDES 48
layout(location=0) in uvec4 aP; layout(location=1) in uvec2 aC; layout(location=2) in uvec4 aB; layout(location=3) in vec4 aW;
uniform mat4 uVP; uniform sampler2D uBones, uPal; uniform vec4 uStatic; uniform float uScale; uniform vec4 uOut[HIDES]; uniform float uSeen[HIDES];
flat out float vSeen; out vec3 vPos, vN, vRest; flat out vec4 vC; 
void main(){ int d=int(aP.w), ax=d/2; float s=(d&1)==0?1.:0.; vec3 c=vec3(0); c[ax]=s; c[(ax+1)%3]=float(gl_VertexID&1); c[(ax+2)%3]=float(gl_VertexID>>1); vec3 n=vec3(0); n[ax]=s*2.-1.;
 vec3 p=vec3(aP.xyz)+c; int ci=int(aC.x)+int(aC.y)*256; vC=texelFetch(uPal,ivec2(ci,0),0); vC.a*=255.;
 vSeen=1.; if(uScale>1.){ vPos=p*uScale+uStatic.xyz; vec3 m=(vec3(aP.xyz)+.5)*uScale+vec3(uStatic.x,0.,uStatic.x); for(int i=0;i<HIDES;i++) if((vC.a>7.5?-uOut[i].z:uOut[i].z)>0.&&m.y>uOut[i].w&&distance(m.xz,uOut[i].xy)<abs(uOut[i].z)) vSeen=min(vSeen,uSeen[i]); vN=n; vRest=vec3(aP.xyz); }
 else { p-=vec3(80,0,80); vRest=vec3(aP.xyz); vec4 r0=vec4(0),r1=vec4(0),r2=vec4(0); for(int k=0;k<4;k++){ float w=aW[k]; if(w<=0.) continue; int b=int(aB[k]); r0+=w*texelFetch(uBones,ivec2(0,b),0); r1+=w*texelFetch(uBones,ivec2(1,b),0); r2+=w*texelFetch(uBones,ivec2(2,b),0);} 
  vec4 q=vec4(p,1); vPos=vec3(dot(r0,q),dot(r1,q),dot(r2,q)); vN=normalize(vec3(dot(r0.xyz,n),dot(r1.xyz,n),dot(r2.xyz,n))); }
 gl_Position=uVP*vec4(vPos,1); }`;
const SH = `uniform sampler2DShadow uSh; uniform mat4 uSM; float shadow(vec3 p, vec3 n){ vec4 q=uSM*vec4(p+n*1.1,1); vec3 c=q.xyz*.5+.5; if(any(lessThan(c,vec3(0)))||any(greaterThan(c,vec3(1)))) return 1.; float s=0.; for(int i=-1;i<2;i++) for(int j=-1;j<2;j++) s+=texture(uSh,vec3(c.xy+vec2(i,j)*.75/2048.,c.z-.0009)); return s/9.; }`;
const SOME = `uniform float uSome, uPovo; float h31(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
float gone(vec3 r, float a){ float w=floor((a+.5)/8.), k=a-w*8.; if(w>1.5||(w>.5&&k>3.5)) return 1.; float s=w>.5?uPovo:uSome; return s<=0.?1.: h31(floor(r/2.))*.34+r.y/(w>.5?26.:118.)*.9+.02-s*1.35; }`;
const LIT = `uniform vec3 uEye,uL,uFog; uniform vec4 uFlash,uCor; uniform float uPrim; vec3 fogged(vec3 c, vec3 p, float far){ float d=length(p-uEye); float w=(1.-exp(-d/far))*(.35+.65*exp(-max(p.y,0.)/420.)); return mix(c,uFog*(1.+uPrim*vec3(1.5,1.0,.4)),w); } vec3 tone(vec3 c){ c*=1.5; c=c*(1.+c/5.)/(1.+c); return pow(clamp(c*1.06,0.,1.),vec3(1./2.2)); }
vec3 heart(vec3 p, vec3 n){ vec3 f=uCor.xyz-p; float d=dot(f,f); return vec3(.30,.66,1.)*min(uCor.w,2.6)*(.35+.65*max(dot(n,normalize(f)),0.))*150./(d+230.); }
vec3 burst(vec3 p, vec3 n){ vec3 f=uFlash.xyz-p; return max(dot(n,normalize(f)),0.)*uFlash.w*vec3(.72,.90,1.)*900./(dot(f,f)+300.); }`;
const pVox = program(VOX, `in vec3 vPos,vN,vRest; flat in float vSeen; flat in vec4 vC; out vec4 o; uniform float uEyeGlow,uFar,uScale,uNear; ${SOME}${SH}${LIT}
float h(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
void main(){ vec3 n=normalize(vN); bool far=uScale>1.; float a=floor(vC.a+.5), w=far?0.:floor(a/8.), kd=far?mod(a,8.):a-w*8.; if(far){ if(length(vPos-uEye)<uNear) discard; if(vSeen<.999){ ivec2 d=ivec2(gl_FragCoord.xy)&3; int q=((d.x^d.y)&1)*8+(d.y&1)*4+(((d.x^d.y)>>1)&1)*2+((d.y>>1)&1); if(vSeen<(float(q)+.5)/16.) discard; } } float g=far?1.:gone(vRest,a); if(g<0.) discard;
 vec3 b=pow(vC.rgb,vec3(2.2)); if(far){ vec3 q=floor(vPos-n*.02); b*=.78+.44*h(q)+.10*(h(floor(q/vec3(4.,1.,4.)))-.5); }
 if(kd>1.5&&kd<3.5){ vec3 c; if(far) c=vec3(.55,1.1,1.6)*(.5+.6*b.g); else if(kd<2.5) c=mix(vec3(.010,.014,.020),vec3(.60,1.45,2.1)*(.55+b.g),min(uEyeGlow,1.))*max(1.,uEyeGlow); else c=mix(vec3(.05,.09,.14),vec3(.55,1.35,2.1)*(.35+b.g),min(uCor.w*1.3,1.))*(.55+.5*uCor.w); o=vec4(tone(far?fogged(c,vPos,2600.):c),1); return; }
 vec3 v=normalize(uEye-vPos); float nl=max(dot(n,uL),0.), s=shadow(vPos,n); vec3 l=mix(vec3(.040,.052,.090),vec3(.15,.13,.10),uPrim*.6)*(.78+.34*n.y); l+=nl*s*mix(vec3(.60,.72,1.)*.72,vec3(1.,.84,.58),uPrim*.55); vec3 r=normalize(vec3(.20,.40,-.90)); l+=max(dot(n,r),0.)*vec3(.38,.54,.82)*.34; l+=max(dot(n,normalize(vec3(.62,.22,.72))),0.)*vec3(.60,.64,.74)*.20; l+=max(-n.y,0.)*vec3(.07,.09,.13);
 if(far) l*=.80; l+=heart(vPos,n)*(kd>3.5?1.4:1.)*.9; vec3 c=b*l*(far?1.20:(kd<.5&&b.r>.30?1.45:1.95)); if(kd>.5&&kd<1.5||kd>3.5){ float ice=kd>3.5?1.:0.; vec3 m=normalize(v+uL); c+=(b*.7+.05)*pow(max(dot(n,m),0.),26.)*s*vec3(.9,1.,1.25)*mix(1.9,1.1,ice); m=normalize(v+r); c+=(b*.7+.05)*pow(max(dot(n,m),0.),18.)*vec3(.5,.75,1.)*.8; c+=ice*(w>.5?1.:.0)*vec3(.05,.13,.20)*(.5+.5*pow(1.-max(dot(n,v),0.),2.)); }
 c+=b*burst(vPos,n); if(!far&&g<.10) c+=(w>.5?vec3(1.9,1.35,.55):vec3(.8,1.5,2.1))*smoothstep(.10,0.,g); o=vec4(tone(fogged(c,vPos,far?1500.:uFar)),1); }`);
const pShadow = program(VOX, `in vec3 vPos,vN,vRest; flat in vec4 vC; ${SOME} void main(){ if(gone(vRest,floor(vC.a+.5))<0.) discard; }`);
const pGround = program(`layout(location=0) in vec2 a; uniform mat4 uVP; out vec3 vPos; uniform vec3 uAt; void main(){ vPos=vec3(a.x*5200.+uAt.x,0,a.y*5200.+uAt.z); gl_Position=uVP*vec4(vPos,1); }`, `in vec3 vPos; out vec4 o; uniform float uScroll; uniform vec2 uHim; uniform vec4 uPrint[${PRINTS}], uRing[${RINGS}]; ${SH}${LIT}
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float ns(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
void main(){ vec2 p=vPos.xz+vec2(0,uScroll), px=floor(p), bl=floor(p/16.), wp=floor(vPos.xz)+.5; float far=length(vPos-uEye), lod=smoothstep(500.,1500.,far), r=mix(h(px),.5,lod), R=length(bl+.5);
 vec3 snow=mix(vec3(.27,.33,.45),vec3(.35,.42,.54),r)*(.93+.10*h(bl)), ice=mix(vec3(.10,.17,.30),vec3(.16,.25,.40),ns(px*.22)), stone=mix(vec3(.085,.090,.105),vec3(.20,.205,.225),r), dirt=mix(vec3(.050,.040,.034),vec3(.10,.080,.064),r);
 float q=ns(bl*.21+3.), in_=step(R,14.6+h(bl)*1.2); vec3 b=snow; if(in_>.5){ if(q>.66) b=ice; else if(q<.27) b=stone; if(q<.27&&h(bl*1.7+9.)>.80) b=dirt; }
 float press=0.; for(int i=0;i<${PRINTS};i++){ vec4 k=uPrint[i]; if(k.w<=0.) continue; vec2 d=wp-k.xy; float e=length(d*vec2(1.,.82))+2.2*(h(px+float(i))-.5); press=max(press,k.w*(1.-smoothstep(k.z*.72,k.z,e))); b=mix(b,b*1.22+.03,k.w*.8*smoothstep(k.z*.8,k.z,e)*(1.-smoothstep(k.z*1.1,k.z*1.5,e))); } b=mix(b,mix(b*.42,vec3(.07,.085,.12),.45),press);
 if(uPrim>0.){ float w=uPrim*230.-length(wp-uHim)+38.*(ns(px*.06)-.5)+14.*(h(floor(p/2.))-.5); if(w>0.){ vec3 gr=mix(vec3(.045,.075,.022),vec3(.10,.15,.045),h(px+5.)); vec2 c=floor(p/5.); float f=h(c+2.); if(f>.955&&length(fract(p/5.)-.5)<.36) gr=f>.982?vec3(.80,.60,.10):vec3(.62,.64,.60); b=mix(b,gr,smoothstep(0.,7.,w)); } }
 float s=shadow(vPos,vec3(0,1,0)); vec3 n=vec3(0,1,0), l=mix(vec3(.046,.060,.104),vec3(.17,.15,.11),uPrim*.6)+max(uL.y,0.)*s*mix(vec3(.60,.72,1.)*.72,vec3(1.,.84,.58),uPrim*.55); l+=heart(vPos,n)*1.1; vec3 c=b*l*1.15;
 for(int i=0;i<${RINGS};i++){ vec4 k=uRing[i]; if(k.w<=0.) continue; float e=(length(wp-k.xy)-k.z+3.*(h(px)-.5))/(3.+k.z*.05); c+=vec3(.26,.36,.50)*k.w*exp(-e*e); }
 c+=b*burst(vPos,n); o=vec4(tone(fogged(c,vPos,1500.)),1); }`);
const pSky = program(`layout(location=0) in vec2 a; uniform mat4 uInv; out vec3 vD; void main(){ vec4 p=uInv*vec4(a,1,1), q=uInv*vec4(a,-1,1); vD=p.xyz/p.w-q.xyz/q.w; gl_Position=vec4(a,.99999,1); }`, `in vec3 vD; out vec4 o; uniform float uTime; ${LIT}
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float ns(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
void main(){ vec3 d=normalize(vD); float up=max(d.y,0.); vec3 fog=uFog*(1.+uPrim*vec3(1.5,1.0,.4)), c=mix(vec3(.010,.015,.032),fog*1.3,exp(-up*3.0)); vec2 k=d.xz/(up+.28)*2.2+vec2(uTime*.012,uTime*.02); float cl=ns(k)*.55+ns(k*2.3)*.30+ns(k*5.1)*.15; c+=vec3(.030,.042,.070)*smoothstep(.42,.85,cl)*(1.-exp(-up*9.)); vec2 g=vec2(atan(d.x,d.z)*210.,asin(clamp(d.y,-1.,1.))*210.); c+=smoothstep(.9970,1.,h(floor(g)))*min(up*5.,1.)*vec3(.5,.55,.7)*(1.-smoothstep(.40,.55,cl));
 float m=max(abs(dot(d,normalize(cross(uL,vec3(0,1,0))))),abs(dot(d,normalize(cross(uL,cross(uL,vec3(0,1,0))))))); if(dot(d,uL)>0.){ c+=vec3(.12,.15,.23)*exp(-m*7.); if(m<.045) c=mix(vec3(.95,1.02,1.15)*(.8+.3*h(floor(d.xy*90.))),c,.5*smoothstep(.5,.75,cl)); }
 float a=atan(d.x,d.z); for(int k=0;k<2;k++){ float fk=float(k), n=34.+14.*fk, q=a*n/6.2832*3., i=floor(q), f=abs(fract(q)-.5)*2., t=(.065+.075*h(vec2(i,fk)))*(k==0?1.2:.85), y=t*(1.-f*1.05); y=floor(y*150.)/150.; if(d.y<max(y,.018)) c=k==0?fog*.80:fog*.50; } o=vec4(tone(c),1); }`);
const pDot = program(`layout(location=0) in vec4 a; layout(location=1) in vec4 c; uniform mat4 uVP; uniform float uH; out vec4 vC; void main(){ gl_Position=uVP*vec4(a.xyz,1); gl_PointSize=max(1.5,a.w*uH/gl_Position.w); vC=c; }`, `in vec4 vC; out vec4 o; uniform float uRound; void main(){ float k=1.; if(uRound>0.){ float r=length(gl_PointCoord*2.-1.); k=pow(max(0.,1.-r),2.2); } o=vec4(vC.rgb*vC.a*k,uRound>0.?0.:vC.a*k); if(vC.r<.0) o=vec4(0,0,0,0); }`);
const pTrail = program(`layout(location=0) in vec4 a; layout(location=1) in float e; uniform mat4 uVP; out vec2 v; void main(){ gl_Position=uVP*vec4(a.xyz,1); v=vec2(a.w,e); }`, `in vec2 v; out vec4 o; void main(){ float k=v.x*v.x*pow(v.y,1.5); o=vec4(vec3(.50,.72,1.)*k*.34+vec3(.9,1.,1.)*k*k*.16,0); }`);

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
const strip = dyn(5 * 900, () => { gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 20, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 1, gl.FLOAT, false, 20, 16); });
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
const S = { nome: 'vigilia', t: 0, speed: 1, play: true, was: null, w: 1, B: null, P: null, origin: [0, 0], stop: 0, shake: 0, parts: [], rings: [], prints: [], trails: [[], []], flash: [0, 0, 0, 0], scroll: 0, foe: null, demo: null, yaw: 36, pitch: 7, dist: 225, at: [0, 52, 0], drag: [0, 0, 1], clock: 0, boneco: true, som: false, beat: 0 };
const rnd = (a, b) => a + (b - a) * Math.random(), MAX = 1300;
const Som = { // a throat as wide as a door, ice, weight, and the small bells of the village
  on() { if (!this.c) { this.c = new (window.AudioContext || window.webkitAudioContext)(); this.g = this.c.createGain(); this.g.gain.value = 0.6; const l = this.c.createDynamicsCompressor(); this.g.connect(l); l.connect(this.c.destination); const n = this.c.sampleRate * 2, b = this.noise = this.c.createBuffer(1, n, this.c.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1; } this.c.resume(); },
  tone(f, a, d, when, drop, type) { const c = this.c, o = c.createOscillator(), g = c.createGain(), t = c.currentTime + (when || 0); o.type = type || 'sine'; o.frequency.setValueAtTime(f, t); if (drop) o.frequency.exponentialRampToValueAtTime(drop, t + d * 0.6); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(a, t + 0.004); g.gain.exponentialRampToValueAtTime(0.0001, t + d); o.connect(g); g.connect(this.g); o.start(t); o.stop(t + d + 0.05); },
  hiss(a, d, f, q, type, when, rise) { const c = this.c, s = c.createBufferSource(), g = c.createGain(), l = c.createBiquadFilter(), t = c.currentTime + (when || 0); s.buffer = this.noise; s.loop = true; l.type = type || 'lowpass'; l.frequency.setValueAtTime(f, t); l.frequency.exponentialRampToValueAtTime(Math.max(60, f * 0.35), t + d); l.Q.value = q || 0.7; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(a, t + (rise || 0.012)); g.gain.exponentialRampToValueAtTime(0.0001, t + d); s.connect(l); l.connect(g); g.connect(this.g); s.start(t, Math.random()); s.stop(t + d + 0.05); },
  roar(a) { if (!S.som) return; const c = this.c, t = c.currentTime, d = 0.7 + 1.0 * a, out = c.createGain(), sh = c.createWaveShaper(), k = new Float32Array(257); for (let i = 0; i < 257; i++) { const x = i / 128 - 1; k[i] = Math.tanh(x * 3.2); } sh.curve = k; out.gain.setValueAtTime(0, t); out.gain.linearRampToValueAtTime(0.42 * a, t + 0.10); out.gain.setValueAtTime(0.42 * a, t + d * 0.55); out.gain.exponentialRampToValueAtTime(0.0001, t + d);
    const mix = c.createGain(); mix.gain.value = 0.5; for (const [f, v] of [[46, 1], [47.3, 1], [69.5, 0.7], [93, 0.5], [141, 0.25]]) { const o = c.createOscillator(), g = c.createGain(), lf = c.createOscillator(), lg = c.createGain(); o.type = 'sawtooth'; o.frequency.setValueAtTime(f * 0.8, t); o.frequency.linearRampToValueAtTime(f * 1.35, t + d * 0.28); o.frequency.linearRampToValueAtTime(f * 0.72, t + d); lf.frequency.value = 21 + f * 0.1; lg.gain.value = f * 0.09; lf.connect(lg); lg.connect(o.frequency); g.gain.value = v * 0.22; o.connect(g); g.connect(mix); for (const q of [o, lf]) { q.start(t); q.stop(t + d + 0.1); } }
    const n = c.createBufferSource(), ng = c.createGain(), nf = c.createBiquadFilter(); n.buffer = this.noise; n.loop = true; nf.type = 'bandpass'; nf.frequency.value = 480; nf.Q.value = 0.7; ng.gain.value = 0.55; n.connect(nf); nf.connect(ng); ng.connect(mix); n.start(t); n.stop(t + d + 0.1); mix.connect(sh); for (const [f, q, v] of [[260, 3, 1], [620, 4, 0.7], [1150, 5, 0.3]]) { const b = c.createBiquadFilter(), g = c.createGain(); b.type = 'bandpass'; b.frequency.setValueAtTime(f, t); b.frequency.linearRampToValueAtTime(f * 1.35, t + d * 0.3); b.frequency.linearRampToValueAtTime(f * 0.8, t + d); b.Q.value = q; g.gain.value = v * 1.5; sh.connect(b); b.connect(g); g.connect(out); } out.connect(this.g); },
  thud(a) { if (!S.som) return; this.tone(66, 0.75 * a, 0.5, 0, 29); this.hiss(0.22 * a, 0.28, 320, 0.6); this.hiss(0.10 * a, 0.35, 2600, 0.6, 'bandpass', 0.02); },
  snow(a) { if (!S.som) return; this.hiss(0.15 * a, 0.28, 2100, 0.8, 'bandpass'); },
  ice(a) { if (!S.som) return; this.hiss(0.20 * a, 0.10, 5200, 1.2, 'highpass'); for (let i = 0; i < 5; i++) this.tone(rnd(1500, 4200), 0.045 * a, rnd(0.08, 0.3), rnd(0, 0.09)); this.tone(150, 0.3 * a, 0.18, 0, 70); },
  cut(a) { if (!S.som) return; this.hiss(0.20 * a, 0.36, 800, 1.3, 'bandpass', 0, 0.07); },
  bell(a) { if (!S.som) return; const f = rnd(1, 1.35) * 1180; for (const [m, v, d] of [[1, 1, 0.9], [2.7, 0.5, 0.5], [5.1, 0.25, 0.25]]) this.tone(f * m, 0.035 * a * v, d); },
  puff(a) { if (!S.som) return; this.hiss(0.22 * a, 0.5, 900, 0.9, 'bandpass', 0, 0.05); this.tone(70, 0.12 * a, 0.35, 0, 45, 'sawtooth'); },
  heart(a) { if (!S.som) return; this.tone(52, 0.34 * a, 0.20, 0, 34); this.tone(46, 0.22 * a, 0.20, 0.20, 30); }
};
const ring = (x, z, amp, speed, life) => { S.rings.push({ x, z, r: 6, amp, speed: speed || 90, life: life || 0.9, age: 0 }); if (S.rings.length > RINGS) S.rings.shift(); };
const print = (x, z, r, v) => { S.prints.push([x, z + S.scroll, r, v]); if (S.prints.length > PRINTS) S.prints.shift(); };
const put = q => { if (S.parts.length < MAX) S.parts.push(Object.assign({ age: 0, g: 260, d: 0.985, a: 0.85, c: [0.62, 0.72, 0.88] }, q)); };
function powder(p, a, lean) { // snow thrown up by something heavy: lumps that fall back, and dust that stays a while
  for (let i = 0; i < 20 * a; i++) { const t = rnd(0, 6.28), s = rnd(0.2, 1) * 62 * Math.sqrt(a); put({ p: [p[0] + rnd(-4, 4), 1, p[2] + rnd(-4, 4)], v: [Math.cos(t) * s + (lean ? lean[0] : 0), rnd(0.2, 1) * 92 * Math.sqrt(a), Math.sin(t) * s + (lean ? lean[2] : 0)], s: rnd(0.8, 2.3), life: rnd(0.4, 1.0) }); }
  for (let i = 0; i < 9 * a; i++) { const t = rnd(0, 6.28), s = rnd(0.3, 1) * 50 * Math.sqrt(a); put({ p: [p[0] + rnd(-5, 5), rnd(1, 5), p[2] + rnd(-5, 5)], v: [Math.cos(t) * s, rnd(4, 20), Math.sin(t) * s], g: 6, d: 0.95, s: rnd(6, 12) * Math.sqrt(a), life: rnd(0.7, 1.7), a: 0.10, soft: true, c: [0.55, 0.64, 0.80] }); }
}
function shards(p, n, v) { for (let i = 0; i < n; i++) { const t = rnd(0, 6.28), s = rnd(0.3, 1) * v; put({ p: p.slice(), v: [Math.cos(t) * s, rnd(0.2, 1.2) * v, Math.sin(t) * s], g: 480, d: 0.992, s: rnd(0.6, 1.7), life: rnd(0.3, 0.8), a: 1, c: [0.75, 1.15, 1.5] }); } }
function vapour(B, n, v) { const m = M.at(B.head, [0, 63, 72]), f = M.rv(B.head.r, V.norm([0, -0.35, 1])); for (let i = 0; i < n; i++) put({ p: V.add(m, [rnd(-2, 2), rnd(-2, 1), rnd(-2, 2)]), v: V.add(V.mul(f, rnd(0.3, 1) * v), [rnd(-6, 6), rnd(-2, 8), rnd(-6, 6)]), g: -8, d: 0.965, s: rnd(3, 7), life: rnd(0.7, 1.6), a: 0.11, soft: true, c: [0.66, 0.78, 0.95] }); }
function hit(at, arg) { const c = CLIPS[S.nome]; if (!S.foe || !S.boneco || !c.alvo) return; const d = V.norm(c.empurra || [c.alvo[0], 0, c.alvo[1]]); S.foe.v = [d[0] * 185 * arg, 150 * arg * (c.alto || 1), d[2] * 185 * arg]; S.foe.hit = true; }
function happen(e, B) {
  const [, kind, arg, x] = e, foot = l => { const f = Rig.foot[l]; return M.at(B['pa' + l], V.mix(f.toe, f.heel, 0.4)); }, shake = v => S.shake = Math.max(S.shake, v), flash = (p, v) => S.flash = [p[0], Math.max(12, p[1]), p[2], v];
  if (kind === 'pata') { const p = foot(arg); powder(p, 0.55 * x); print(p[0], p[2], arg[0] === 'F' ? 8.5 : 5.5, 0.85); if (x > 0.8) ring(p[0], p[2], 0.10 * x, 70, 0.5); Som.thud(0.30 * x); Som.snow(0.5 * x); shake(0.75 * x); }
  if (kind === 'raspa') { const p = foot(arg); powder(p, 0.5, [0, 0, -70]); print(p[0], p[2], 6, 0.9); Som.snow(1); }
  if (kind === 'galope') { const p = [B.root.t[0], 0, B.root.t[2]]; powder(p, 1.6, [0, 0, -40]); Som.thud(0.75); shake(2.0); print(p[0] - 9, p[2] + 12, 9, 0.9); print(p[0] + 9, p[2] + 24, 9, 0.9); }
  if (kind === 'freia') { for (const l of ['FL', 'FR']) { const p = foot(l); powder(p, 0.9, [0, 0, 95]); print(p[0], p[2], 9, 0.95); } Som.snow(1.3); shake(1.6); }
  if (kind === 'desaba') { const a = foot('FL'), b = foot('FR'), m = V.mix(a, b, 0.5); powder(a, 1.6 * arg); powder(b, 1.6 * arg); ring(m[0], m[2], 0.55 * arg, 190, 0.9); ring(m[0], m[2], 0.35 * arg, 120, 0.9); print(a[0], a[2], 12, 1); print(b[0], b[2], 12, 1); Som.thud(1); Som.ice(0.5); flash(m, 0.9); shake(7 * arg); S.stop = x; }
  if (kind === 'tomba') { const p = M.at(B.chest, [0, 45, 8]); powder([p[0], 0, p[2]], 3.0 * arg); powder([p[0], 0, p[2] + 20], 1.6 * arg); ring(p[0], p[2], 0.4 * arg, 130, 0.9); print(p[0], p[2], 26, 0.75); Som.thud(arg); shake(5 * arg); }
  if (kind === 'brado') { Som.roar(arg); vapour(B, 26 * arg, 120); shake(2.6 * arg); S.roar = arg; }
  if (kind === 'bufa') { Som.puff(arg); vapour(B, 12 * arg, 75); }
  if (kind === 'puxa') S.puxa = 1.0;
  if (kind === 'corte') Som.cut(1);
  if (kind === 'ara') { const p = M.at(B.head, [0, 84, 52]); powder([p[0] + rnd(-16, 16), 0, p[2] + 10], 1.2, [0, 0, 80]); print(p[0] + rnd(-12, 12), p[2] + 14, 9, 0.9); Som.snow(1.2); shake(1.4); }
  if (kind === 'lanca') { const p = M.at(B.head, [0, 80, 60]); for (let i = 0; i < 46; i++) put({ p: [p[0] + rnd(-34, 34), rnd(4, 40), p[2] + rnd(-4, 18)], v: [rnd(-30, 30), rnd(60, 210), rnd(10, 95)], s: rnd(0.9, 2.6), life: rnd(0.6, 1.3) }); for (let i = 0; i < 9; i++) Som.bell(rnd(0.5, 1.4)); }
  if (kind === 'gelo') { const p = M.at(B.root, [arg[0], 0, arg[1]]); powder(p, 0.9 * x); shards([p[0], 8, p[2]], 12 * x, 130); Som.ice(0.9 * x); shake(2.4 * x); print(p[0], p[2], 11 * (0.6 + x), 0.8); }
  if (kind === 'gelos') { for (let i = 0; i < 12; i++) { const a = i * 0.5236 + 0.2, p = [B.root.t[0] + arg * Math.sin(a), 0, B.root.t[2] + arg * Math.cos(a)]; powder(p, 0.7); shards([p[0], 8, p[2]], 5, 130); } Som.ice(1.3); shake(5); }
  if (kind === 'nevasca') { const p = [B.root.t[0], 0, B.root.t[2]]; ring(p[0], p[2], 0.9, 260, 1.1); ring(p[0], p[2], 0.6, 190, 1.1); ring(p[0], p[2], 0.4, 130, 1.1); flash(B.heart, 3.4); S.onda = { r: 20, age: 0, at: p }; Som.thud(1); Som.ice(1); shake(7); S.stop = x; S.puxa = 0; }
  if (kind === 'golpe') { const c = CLIPS[S.nome]; let p = M.at(B.chest, [8, 52, 20]); if (c.alvo) { if (!S.foe || !S.boneco) return; p = [S.foe.at[0], 18, S.foe.at[1]]; hit(p, arg); } shards(p, 20 * arg, 150); flash(p, 0.75 * arg); S.stop = x; shake(3.6 * arg); Som.thud(0.75); }
  if (kind === 'pousa') { Som.snow(1); powder(M.at(B.head, [0, 60, 66]), 0.6); }
  if (kind === 'apaga') { vapour(B, 16, 30); Som.puff(0.6); }
}
function start(nome, soft) {
  const c = CLIPS[nome]; if (soft && S.P) { S.was = { ...S.P }; S.w = 0; const z = S.P.z || 0; S.origin = [S.origin[0], S.origin[1] + z]; S.was.z = 0; } else { S.was = null; S.w = 1; S.origin = [0, 0]; S.scroll = c.chao ? -2.35 * c.chao : 0; S.cutNow = true; S.at = [0, 52, 0]; S.parts = []; S.prints = []; }
  S.nome = nome; S.t = 0; S.trails = [[], []]; S.rings = []; S.stop = 0; S.puxa = 0; S.onda = null; S.fresh = !soft; S.foe = c.alvo ? { at: [S.origin[0] + c.alvo[0], S.origin[1] + c.alvo[1]], y: 0, v: [0, 0, 0], r: 0, hit: false } : null;
  if (S.auto !== false) { S.goal = c.cam; if (!soft) { [S.yaw, S.pitch, S.dist] = c.cam; S.drag = [0, 0, 1]; } } label();
}
function posed(t) { let P = pose(S.nome, t); if (S.was && S.w < 1) P = crossfade(S.was, P, ease(0, 1, S.w)); P.x = (P.x || 0) + S.origin[0]; P.z = (P.z || 0) + S.origin[1]; return P; }
const BELLS = ['name1', 'name9', 'name3', 'name6'];
function tick(h) { // one step of 1/120 s of his time
  const c = CLIPS[S.nome], t0 = S.t; S.t += h; S.clock += h; if (S.w < 1) S.w = Math.min(1, S.w + h / 0.40);
  let wrapped = false; if (S.t >= c.dur) { if (c.loop) { S.t -= c.dur; wrapped = true; } else S.t = c.dur; }
  const P = posed(S.t), B = Rig.solve(P), v = c.chao || 0; S.scroll += v * h; S.P = { ...P, x: P.x - S.origin[0], z: P.z - S.origin[1] }; S.B = B; Gelo.put(B, c, S.t, B.root); if (c.gelo) for (let i = 0; i < Rig.ice; i++) if (S.nome === 'investida') B['gelo' + i] = NIL;
  if (S.fresh) { Hang.reset(B); S.fresh = false; }
  Hang.step(B, P, h, [16, 0, -26 - 2.0 * v]);
  // the small bells ring when what they hang from stops and they do not
  for (const q of BELLS) { const n = Nets.nets.find(n => n.s.name === q), e = n.p[n.n - 1], top = n.p[0], a = Math.hypot(e[0] - top[0], e[2] - top[2]), d = n.sw === undefined ? 0 : (a - n.sw) / h; if (n.up && d < -6 && a > 4.5 && S.clock - (n.rang || 0) > 0.28) { n.rang = S.clock; Som.bell(Math.min(1.3, a / 9)); } n.up = d > 0; n.sw = a; }
  const hb = P.cor === undefined ? 1 : P.cor; S.beat += h * (0.55 + 0.35 * Math.min(hb, 3)); const bp = S.beat % 1; if (bp < (S.bl || 0) && hb > 0.2) Som.heart(Math.min(1, 0.25 + 0.2 * hb)); S.bl = bp; S.cor = hb * (0.55 + 0.55 * (Math.exp(-(((bp - 0.06) / 0.05) ** 2)) + 0.6 * Math.exp(-(((bp - 0.26) / 0.06) ** 2))));
  for (const e of c.ev) if ((e[0] > t0 && e[0] <= S.t) || (wrapped && e[0] > t0)) happen(e, B);
  const on = c.rastro && S.t > c.rastro[0] && S.t < c.rastro[1];
  if (on) {
    const two = c.chifre ? Rig.horns.map(q => [M.at(B.head, q[q.length - 1]), M.at(B.head, q[2])]) : c.rabo ? [[M.at(B.tail4, [0, 27, -78]), M.at(B.tail3, Rig.piv.tail3)]] : [[M.at(B.paFR, [-17.5, 1.5, 34]), M.at(B.paFR, [-16, 4, 30])], [M.at(B.paFR, [-7.5, 1.5, 34]), M.at(B.paFR, [-9, 4, 30])]]; two.forEach(([a, b], i) => S.trails[i].push({ a, b, age: 0 }));
  } for (const L of S.trails) { for (const q of L) q.age += h; while (L.length && L[0].age > 0.18) L.shift(); }
  for (const q of S.rings) { q.age += h; q.r += q.speed * h; q.z -= v * h; } S.rings = S.rings.filter(q => q.age < q.life);
  if (S.onda) { const o = S.onda; o.age += h; o.r += 210 * h; if (o.age > 0.75) S.onda = null; else for (let i = 0; i < 5; i++) { const a = rnd(0, 6.28); put({ p: [o.at[0] + Math.cos(a) * o.r, rnd(1, 8), o.at[2] + Math.sin(a) * o.r], v: [Math.cos(a) * 120, rnd(20, 120), Math.sin(a) * 120], s: rnd(1, 3), life: rnd(0.4, 0.9) }); if (i < 2) put({ p: [o.at[0] + Math.cos(a) * o.r, rnd(4, 26), o.at[2] + Math.sin(a) * o.r], v: [Math.cos(a) * 120, rnd(6, 26), Math.sin(a) * 120], g: 0, d: 0.97, s: rnd(12, 22), life: rnd(0.6, 1.3), a: 0.09, soft: true }); } }
  if (c.sopra && S.t > c.sopra[0] && S.t < c.sopra[1]) { // the winter itself, out of his mouth and along the ground
    const m = M.at(B.head, [0, 63, 72]), q = M.rv(B.head.r, [0, -0.25, 1]), f = V.norm([q[0], Math.min(-0.16, q[1] * 0.5), q[2]]), side = [f[2], 0, -f[0]];
    for (let i = 0; i < 4; i++) { const u = rnd(-1, 1), v = V.add(V.mul(f, rnd(150, 250)), V.add(V.mul(side, u * 96), [0, rnd(-20, 34), 0])); put({ p: V.add(m, V.mul(f, rnd(0, 8))), v, g: -4, d: 0.985, s: rnd(7, 15), life: rnd(0.5, 1.0), a: 0.17, soft: true, c: [0.50, 0.74, 1.0] }); }
    for (let i = 0; i < 4; i++) { const u = rnd(-1, 1); put({ p: m.slice(), v: V.add(V.mul(f, rnd(190, 300)), V.add(V.mul(side, u * 110), [0, rnd(-34, 60), 0])), g: 90, d: 0.99, s: rnd(0.7, 2.0), life: rnd(0.4, 0.9), a: 1, c: [0.8, 1.15, 1.5] }); }
    if (Math.random() < 0.16) { const d = rnd(70, 190), u = rnd(-0.3, 0.3); powder([m[0] + (f[0] + side[0] * u) * d, 0, m[2] + (f[2] + side[2] * u) * d], 0.28, [f[0] * 90, 0, f[2] * 90]); } S.shake = Math.max(S.shake, 0.9); if (Math.random() < 0.03) Som.snow(1.3);
  }
  if (S.puxa > 0) for (let i = 0; i < 2; i++) { const a = rnd(0, 6.28), r = rnd(60, 120), p = [B.heart[0] + Math.cos(a) * r, rnd(4, 90), B.heart[2] + Math.sin(a) * r], d = V.mul(V.norm(V.sub(B.heart, p)), rnd(90, 150)); put({ p, v: d, g: 0, d: 1.004, s: rnd(0.8, 1.8), life: rnd(0.45, 0.7), a: 0.9, c: [0.6, 0.95, 1.35] }); }   // the winter goes back into him first
  if (Math.random() < 0.05 && P.cor > 0.3) put({ p: V.add(B.heart, [rnd(2, 6), rnd(-6, 6), rnd(-7, 7)]), v: V.add(M.rv(B.chest.r, [rnd(6, 16), rnd(-4, 4), rnd(-5, 5)]), [0, -2, 0]), g: 8, d: 0.985, s: rnd(0.5, 1.1), life: rnd(0.7, 1.6), a: 1, c: [0.5, 0.95, 1.4] });
  const breathing = c.loop || S.nome === 'quebra'; if (breathing && Math.random() < 0.05) vapour(B, 1, 26);
  if (P.some > 0.01 && P.some < 0.98) for (let i = 0; i < 4; i++) { const y = P.some * 76 + rnd(-10, 8); put({ p: [S.origin[0] + rnd(-24, 24), Math.max(2, y * 0.62), S.origin[1] + rnd(-44, 46)], v: [rnd(-10, 14), rnd(10, 42), rnd(-16, 8)], g: -8, d: 0.992, s: rnd(0.6, 1.6), life: rnd(1.0, 2.8), a: 1, c: Math.random() < 0.3 ? [1.6, 1.1, 0.45] : [0.75, 1.0, 1.35] }); }
  if (P.povo > 0.01 && P.povo < 0.98) for (let i = 0; i < 2; i++) { const q = POVO[Math.floor(Math.random() * FOLK)]; put({ p: [q[0] * 16 + rnd(-6, 6), rnd(2, 22), q[1] * 16 - S.scroll + rnd(-6, 6)], v: [rnd(-5, 7), rnd(10, 34), rnd(-7, 5)], g: -8, d: 0.992, s: rnd(0.6, 1.4), life: rnd(1, 2.6), a: 1, c: [1.7, 1.2, 0.5] }); }
  for (const q of S.parts) { q.age += h; q.v[1] -= q.g * h; const d = Math.pow(q.d, h * 120); for (let i = 0; i < 3; i++) { q.v[i] *= d; q.p[i] += q.v[i] * h; } q.p[2] -= v * h; if (q.g > 30 && q.p[1] < 0.3) q.age = q.life; } S.parts = S.parts.filter(q => q.age < q.life);
  if (S.foe && S.foe.hit) { const f = S.foe; f.v[1] -= 560 * h; f.at[0] += f.v[0] * h; f.at[1] += f.v[2] * h; f.y += f.v[1] * h; f.r = Math.min(88, f.r + 260 * h); if (f.y < 0) { f.y = 0; if (f.v[1] < -60) { powder([f.at[0], 1, f.at[1]], 0.9); Som.thud(0.3); } f.v[1] = 0; f.v[0] *= 0.90; f.v[2] *= 0.90; } }
  S.shake *= Math.pow(0.0016, h * 1.6); S.flash[3] *= Math.pow(0.00002, h);
}
const FOLK = POVO.length, DEMO = ['vigilia', 'desafio', 'passo', 'garra', 'arado', 'cauda', 'inverno', 'nevasca', 'investida', 'quebra', 'eterno', 'bote', 'furia', 'sopro', 'queda'];
function advance(dt) {
  if (!S.play) return; let left = dt * S.speed; if (S.stop > 0) { const u = Math.min(S.stop, left); S.stop -= u; left -= u; for (const q of S.parts) q.age += u * 0.2; }
  const h = 1 / 120; S.acc = (S.acc || 0) + left; let n = 0; while (S.acc >= h && n < 14) { S.acc -= h; tick(h); n++; if (S.stop > 0) { S.acc = 0; break; } } if (n === 14) S.acc = 0;
  S.veil = Math.max(0, (S.veil || 0) - dt * 2.2); if (S.demo === null && CLIPS[S.nome].chao && S.scroll > 130) { start(S.nome); S.veil = 1; }
  const c = CLIPS[S.nome], over = c.loop ? S.demo !== null && S.t > 4.7 : S.t >= c.dur;
  if (over) { S.rest = (S.rest || 0) + dt * S.speed; if (S.demo !== null) { if (c.loop || S.rest > (S.nome === 'queda' ? 2.5 : 0.12)) { S.rest = 0; S.demo = (S.demo + 1) % DEMO.length; const away = Math.abs(S.scroll + S.origin[1] + (S.P.z || 0)) > 70; start(DEMO[S.demo], S.demo !== 0 && !away); if (away || !S.demo) S.veil = 1; } } else if (S.rest > 1.2) { S.rest = 0; start(S.nome); } } else S.rest = 0;
}

// ------------------------------------------------------------------------------------------------ drawing
// Whoever stands between him and the eye fades out whole, never cut in half.
const THINGS = DATA.things.map(q => ({ q, v: 1 })), hides = { o: new Float32Array(HIDES * 4), v: new Float32Array(HIDES) };
function clear(dt, eye) {
  const d = [S.at[0] - eye[0], S.at[2] - eye[2]], D = Math.hypot(d[0], d[1]) || 1, list = [];
  for (const o of THINGS) { const [x, z, r, y, w] = o.q, a = x - eye[0], b = z - S.scroll - eye[2], t = (a * d[0] + b * d[1]) / D, side = Math.abs(a * d[1] - b * d[0]) / D, hide = Math.hypot(a, b) < w + 40 || t > -w && t < D - 62 && side < w + 105 * Math.max(0, t) / D; o.v = S.snap || S.cutNow ? (hide ? 0 : 1) : clamp(o.v + (hide ? -1 : 1) * dt * 3.2, 0, 1); if (o.v < 0.999) list.push(o); }
  S.cutNow = false; list.sort((a, b) => a.v - b.v); hides.o.fill(0); list.slice(0, HIDES).forEach((o, i) => { hides.o.set([o.q[0], o.q[1], o.q[2], o.q[3]], i * 4); hides.v[i] = o.v; });
}
const FLAKES = Array.from({ length: 330 }, () => [Math.random(), Math.random(), Math.random(), rnd(0.6, 1.6)]);
function draw(dt) {
  const k = Math.min(2, window.devicePixelRatio || 1), W = Math.round(cv.clientWidth * k), H = Math.round(cv.clientHeight * k); if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
  $('veu').style.opacity = ease(0, 1, S.veil || 0); if (!S.B) tick(1 / 120); const B = S.B, P = S.P; B.alvo = S.foe && S.boneco ? { r: M.rmul(M.ry(Math.atan2(-S.foe.at[0] + B.root.t[0], -S.foe.at[1] + B.root.t[2]) / rad), M.rx(-S.foe.r)), t: [S.foe.at[0], S.foe.y + Math.sin(S.foe.r * rad) * 2, S.foe.at[1]] } : NIL;
  POVO.forEach(([x, z], i) => B['povo' + i] = { r: M.ry(Math.atan2(-x, -z) / rad + [8, -6, 4, -9, 3, -4, 10, -7, 5][i]), t: [x * 16, 0, z * 16 - S.scroll] }); if (S.eye) POVO.forEach(([x, z], i) => { if (Math.hypot(x * 16 - S.eye[0], 12 - S.eye[1], z * 16 - S.scroll - S.eye[2]) < 105) B['povo' + i] = NIL; });
  Hang.bones(B, bones); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, texBones); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 3, Rig.count, gl.RGBA, gl.FLOAT, bones);
  const f = 1 - Math.exp(-dt * 5), go = S.goal; if (go) { S.yaw += (((go[0] - S.yaw + 540) % 360) - 180) * f * 0.6; S.pitch += (go[1] - S.pitch) * f * 0.6; S.dist += (go[2] - S.dist) * f * 0.6; }
  const want = [B.root.t[0], 50 + 0.5 * (P.by || 0) + 0.55 * (P.rear || 0), B.root.t[2] + (CLIPS[S.nome].olha || 6)]; S.at = V.mix(S.at, want, S.snap ? 1 : 1 - Math.exp(-dt * 6));
  const narrow = Math.max(1, 1.35 * cv.height / cv.width), ya = (S.yaw + S.drag[0]) * rad, pi = clamp(S.pitch + S.drag[1], -4, 80) * rad, D = S.dist * S.drag[2] * narrow, sk = S.shake, T = S.clock * 60; const at = V.add(S.at, [sk * 0.34 * Math.sin(T * 1.9), sk * 0.42 * Math.sin(T * 2.7 + 1), sk * 0.2 * Math.sin(T * 2.2)]);
  const eye = V.add(at, [Math.sin(ya) * Math.cos(pi) * D, Math.sin(pi) * D, Math.cos(ya) * Math.cos(pi) * D]); eye[1] = Math.max(9, eye[1]); S.eye = eye;
  const VP = X.mul(X.persp(44, cv.width / cv.height, 4, 7000), X.look(eye, at)), SM = X.mul(X.ortho(250, 10, 1100), X.look(V.add(S.at, V.mul(LIGHT, 480)), S.at)), prim = P.primavera || 0, cor = [...B.heart, S.cor * (1 - ease(0, 0.5, P.some || 0))];
  const bind = p => { gl.useProgram(p.p); const u = p.u; u.uVP && gl.uniformMatrix4fv(u.uVP, false, VP); u.uSM && gl.uniformMatrix4fv(u.uSM, false, SM); u.uEye && gl.uniform3fv(u.uEye, eye); u.uL && gl.uniform3fv(u.uL, LIGHT); u.uFog && gl.uniform3fv(u.uFog, FOG); u.uFlash && gl.uniform4fv(u.uFlash, S.flash); u.uCor && gl.uniform4fv(u.uCor, cor); u.uPrim && gl.uniform1f(u.uPrim, prim); u.uBones && gl.uniform1i(u.uBones, 0); u.uPal && gl.uniform1i(u.uPal, 1); u.uSh && gl.uniform1i(u.uSh, 2); u.uSome && gl.uniform1f(u.uSome, P.some || 0); u.uPovo && gl.uniform1f(u.uPovo, P.povo || 0); u.uScale && gl.uniform1f(u.uScale, 1); u.uFar && gl.uniform1f(u.uFar, 4200); u.uNear && gl.uniform1f(u.uNear, 26); u.uTime && gl.uniform1f(u.uTime, S.clock); return u; };
  clear(dt, eye);
  const tw = [-640, -32, -640 - S.scroll], place = (u, vp) => { gl.uniform1f(u.uScale, 8); gl.uniform4f(u.uStatic, tw[0], tw[1], tw[2], 0); if (u.uOut) { gl.uniform4fv(u.uOut, hides.o); gl.uniform1fv(u.uSeen, hides.v); } gl.bindVertexArray(tower.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, tower.n); };
  gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, null); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, texPal); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, texBones);
  gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.depthMask(true); gl.bindFramebuffer(gl.FRAMEBUFFER, fbo); gl.viewport(0, 0, 2048, 2048); gl.clear(gl.DEPTH_BUFFER_BIT); let u = bind(pShadow); gl.uniformMatrix4fv(u.uVP, false, SM); gl.bindVertexArray(hero.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, hero.n); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, texSh); gl.activeTexture(gl.TEXTURE0); gl.viewport(0, 0, cv.width, cv.height); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  gl.depthMask(false); u = bind(pSky); gl.uniformMatrix4fv(u.uInv, false, X.inv(VP)); gl.bindVertexArray(vaoQuad); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.depthMask(true);
  u = bind(pGround); gl.uniform3fv(u.uAt, [S.at[0], 0, S.at[2]]); gl.uniform1f(u.uScroll, S.scroll); gl.uniform2f(u.uHim, B.root.t[0], B.root.t[2]); const pr = new Float32Array(PRINTS * 4), rg = new Float32Array(RINGS * 4); S.prints.forEach((q, n) => pr.set([q[0], q[1] - S.scroll, q[2], q[3] * (1 - prim)], n * 4)); S.rings.forEach((q, n) => rg.set([q.x, q.z, q.r, q.amp * Math.pow(1 - q.age / q.life, 1.5)], n * 4)); gl.uniform4fv(u.uPrint, pr); gl.uniform4fv(u.uRing, rg); gl.bindVertexArray(vaoQuad); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  u = bind(pVox); gl.uniform1f(u.uEyeGlow, P.eye === undefined ? 1 : Math.max(0, P.eye)); gl.bindVertexArray(hero.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, hero.n); place(u);
  // what glows and what flies
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); const show = (list, round) => { let n = 0; for (const q of list) { if (n >= 1600) break; dots.a.set([...q.p, q.s, ...q.c, q.a], n++ * 8); } if (!n) return; const v = bind(pDot); gl.uniform1f(v.uH, cv.height / Math.tan(22 * rad) / 2); gl.uniform1f(v.uRound, round); gl.bindVertexArray(dots.vao); gl.bindBuffer(gl.ARRAY_BUFFER, dots.b); gl.bufferSubData(gl.ARRAY_BUFFER, 0, dots.a.subarray(0, n * 8)); gl.drawArrays(gl.POINTS, 0, n); };
  show(S.parts.filter(q => !q.soft).map(q => ({ p: q.p, s: q.s, c: q.c, a: q.a * (1 - q.age / q.life) })), 0);
  const soft = S.parts.filter(q => q.soft).map(q => ({ p: q.p, s: q.s * (1 + 2.2 * q.age / q.life), c: q.c, a: q.a * 1.25 * Math.min(1, q.age * 9) * (1 - q.age / q.life) })), e = Math.max(0, P.eye === undefined ? 1 : P.eye), faded = 1 - ease(0, 0.4, P.some || 0);
  const wind = 1 + 1.6 * (S.puxa > 0 ? 1 : 0), snow = FLAKES.map(q => { const c = S.clock * q[3], w = (v, n) => ((v % n) + n) % n; return { p: [S.at[0] - 300 + w(q[0] * 600 + c * 34 * wind + 9 * Math.sin(c * 1.3 + q[2] * 9), 600), w(q[1] * 260 - c * 30, 260), S.at[2] - 300 + w(q[2] * 600 - c * 22 * wind, 600)], s: 1.5 * q[3], c: [0.62, 0.72, 0.90], a: 0.75 * (1 - prim) }; }).filter(q => V.len(V.sub(q.p, eye)) > 70); if (prim < 1) show(snow, 0);
  if (prim > 0.1) show(FLAKES.slice(0, 90).map(q => { const c = S.clock * 0.5 * q[3]; return { p: [S.at[0] - 150 + q[0] * 300 + 8 * Math.sin(c * 2 + q[1] * 20), ((q[1] * 110 + c * 9) % 110), S.at[2] - 150 + q[2] * 300 + 8 * Math.cos(c * 1.7 + q[0] * 20)], s: 1.1 * q[3], c: [1.5, 1.05, 0.4], a: 0.8 * prim * (0.5 + 0.5 * Math.sin(c * 5 + q[2] * 40)) }; }), 0);
  for (const s of [1, -1]) soft.push({ p: M.at(B.head, [9 * s, 73.5, 55.5]), s: 5.5 * (0.8 + 0.25 * e), c: [0.35, 0.78, 1.15], a: 0.24 * e * faded });
  soft.push({ p: M.at(B.chest, [11, 48.5, 2]), s: 13 + 5 * Math.min(S.cor, 5), c: [0.30, 0.68, 1.1], a: Math.min(0.5, 0.10 + 0.11 * S.cor) * faded * Math.min(1, S.cor * 2) });
  for (const g of [35, 130, 232, 325]) { const a = g * rad, p = [11.8 * 16 * Math.sin(a), 38, 11.8 * 16 * Math.cos(a) - S.scroll]; if (V.len(V.sub(p, eye)) > 60) soft.push({ p, s: 34, c: [0.35, 0.65, 1.0], a: 0.22 }); }
  if (S.flash[3] > 0.05) soft.push({ p: S.flash.slice(0, 3), s: 60, c: [0.6, 0.85, 1.1], a: Math.min(0.55, S.flash[3] * 0.4) }); show(soft, 1);
  for (const L of S.trails) if (L.length > 1) { let n = 0; for (const r of L) { const a = 1 - r.age / 0.18; strip.a.set([...r.a, a, 1, ...r.b, a, 0.05], n); n += 10; if (n >= 4490) break; } bind(pTrail); gl.disable(gl.CULL_FACE); gl.bindVertexArray(strip.vao); gl.bindBuffer(gl.ARRAY_BUFFER, strip.b); gl.bufferSubData(gl.ARRAY_BUFFER, 0, strip.a.subarray(0, n)); gl.drawArrays(gl.TRIANGLE_STRIP, 0, n / 5); }
  gl.depthMask(true); gl.disable(gl.BLEND); gl.bindVertexArray(null);
}

// ------------------------------------------------------------------------------------------------ the page
const $ = i => document.getElementById(i), fmt = v => v.toFixed(1).replace('.', ',');
function label() { const c = CLIPS[S.nome]; $('nome').textContent = c.nome; $('texto').textContent = c.texto; $('aviso').textContent = c.aviso ? 'Aviso antes do golpe: ' + fmt(c.aviso) + ' s' : c.aberto ? 'Coração ao alcance por ' + fmt(c.aberto[1] - c.aberto[0]) + ' s' : ''; for (const b of document.querySelectorAll('[data-g]')) b.setAttribute('aria-pressed', String(b.dataset.g === S.nome)); $('demo').setAttribute('aria-pressed', String(S.demo !== null)); $('tempo').max = c.dur; }
for (const g in CLIPS) { const b = document.createElement('button'); b.dataset.g = g; b.textContent = CLIPS[g].nome; b.onclick = () => { S.demo = null; S.play = true; pausa(); start(g); }; $('golpes').append(b); }
function pausa() { $('pausa').textContent = S.play ? 'Pausar' : 'Continuar'; }
$('pausa').onclick = () => { S.play = !S.play; pausa(); };
$('demo').onclick = () => { S.demo = 0; S.play = true; pausa(); start(DEMO[0]); };
$('boneco').onclick = e => { S.boneco = !S.boneco; e.currentTarget.setAttribute('aria-pressed', String(S.boneco)); };
$('som').onclick = e => { S.som = !S.som; if (S.som) { Som.on(); Som.roar(0.5); } e.currentTarget.setAttribute('aria-pressed', String(S.som)); };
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
