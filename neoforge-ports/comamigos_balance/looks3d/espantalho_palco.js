// The stage: draws the warden, his field and the wheat that still stands in it, and plays the clips. Only for looking; nothing of this goes to the game.
'use strict';
const DATA = JSON.parse(document.getElementById('dados').textContent);
Rig.load(DATA); Nets.load(DATA, Rig.names);
const cv = document.getElementById('tela'), gl = cv.getContext('webgl2', { antialias: true, alpha: false });
if (!gl) document.getElementById('texto').textContent = 'Este navegador não abriu o desenho em 3D (WebGL 2). Tente no Chrome ou no Edge.';
const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
const LIGHT = V.norm([-0.52, 0.70, 0.50]), MOON = V.norm([0.30, 0.25, -1]), FOG = [0.050, 0.033, 0.030], PRINTS = 26, RINGS = 8;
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
float gone(vec3 r, float a){ float w=floor((a+.5)/8.), k=a-w*8.; if(w>1.5||(w>.5&&k>3.5)) return 1.; float s=w>.5?uPovo:uSome; return s<=0.?1.: h31(floor(r/2.))*.34+r.y/150.*.9+.02-s*1.35; }`;
const LIT = `uniform vec3 uEye,uL,uFog; uniform vec4 uFlash,uCor; uniform float uPrim; vec3 fogged(vec3 c, vec3 p, float far){ float d=length(p-uEye); float w=(1.-exp(-d/far))*(.35+.65*exp(-max(p.y,0.)/420.)); return mix(c,uFog*(1.+uPrim*vec3(1.5,1.0,.4)),w); } vec3 tone(vec3 c){ c*=1.5; c=c*(1.+c/5.)/(1.+c); return pow(clamp(c*1.06,0.,1.),vec3(1./2.2)); }
vec3 heart(vec3 p, vec3 n){ vec3 f=uCor.xyz-p; float d=dot(f,f); return vec3(1.,.58,.18)*min(uCor.w,3.4)*(.35+.65*max(dot(n,normalize(f)),0.))*150./(d+230.); }
vec3 burst(vec3 p, vec3 n){ vec3 f=uFlash.xyz-p; return max(dot(n,normalize(f)),0.)*uFlash.w*vec3(1.,.70,.40)*900./(dot(f,f)+300.); }`;
const pVox = program(VOX, `in vec3 vPos,vN,vRest; flat in float vSeen; flat in vec4 vC; out vec4 o; uniform float uEyeGlow,uFar,uScale,uNear; ${SOME}${SH}${LIT}
float h(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
void main(){ vec3 n=normalize(vN); bool far=uScale>1.; float a=floor(vC.a+.5), w=far?0.:floor(a/8.), kd=far?mod(a,8.):a-w*8.; if(far){ if(length(vPos-uEye)<uNear) discard; if(vSeen<.999){ ivec2 d=ivec2(gl_FragCoord.xy)&3; int q=((d.x^d.y)&1)*8+(d.y&1)*4+(((d.x^d.y)>>1)&1)*2+((d.y>>1)&1); if(vSeen<(float(q)+.5)/16.) discard; } } float g=far?1.:gone(vRest,a); if(g<0.) discard;
 vec3 b=pow(vC.rgb,vec3(2.2)); if(far){ vec3 q=floor(vPos-n*.02); b*=.78+.44*h(q)+.10*(h(floor(q/vec3(4.,1.,4.)))-.5); }
 if(kd>1.5&&kd<3.5){ vec3 c; if(far) c=vec3(2.5,1.15,.34)*(.5+.6*b.g); else if(kd<2.5) c=mix(vec3(.030,.020,.012),vec3(2.3,1.25,.36)*(.45+b.g),min(uEyeGlow,1.))*max(1.,uEyeGlow); else c=mix(vec3(.16,.09,.03),vec3(1.9,.98,.26)*(.35+b.g),min(uCor.w*1.3,1.))*(.55+.34*uCor.w); o=vec4(tone(far?fogged(c,vPos,2600.):c),1); return; }
 vec3 v=normalize(uEye-vPos); float nl=max(dot(n,uL),0.), s=shadow(vPos,n); vec3 l=vec3(.062,.056,.082)*(.78+.34*n.y); l+=nl*s*vec3(.96,.80,.62)*.66; vec3 r=normalize(vec3(.20,.40,-.90)); l+=max(dot(n,r),0.)*vec3(1.,.54,.20)*.46; l+=max(dot(n,normalize(vec3(.62,.22,.72))),0.)*vec3(.64,.62,.74)*.24; l+=max(-n.y,0.)*vec3(.12,.08,.05);
 if(far) l*=.80; l+=heart(vPos,n)*(kd>3.5?1.4:1.)*.9; vec3 c=b*l*(far?1.20:(kd<.5&&b.r>.30?1.45:1.95)); if(kd>.5&&kd<1.5||kd>3.5){ float ice=kd>3.5?1.:0.; vec3 m=normalize(v+uL); c+=(b*.7+.05)*pow(max(dot(n,m),0.),26.)*s*vec3(1.1,1.,.9)*mix(1.9,1.1,ice); m=normalize(v+r); c+=(b*.7+.05)*pow(max(dot(n,m),0.),18.)*vec3(1.,.62,.3)*.9; c+=ice*(w>.5?1.:.0)*vec3(.05,.13,.20)*(.5+.5*pow(1.-max(dot(n,v),0.),2.)); }
 c+=b*burst(vPos,n); if(!far&&g<.10) c+=vec3(3.0,1.25,.25)*smoothstep(.10,0.,g); o=vec4(tone(fogged(c,vPos,far?1500.:uFar)),1); }`);
const pShadow = program(VOX, `in vec3 vPos,vN,vRest; flat in vec4 vC; ${SOME} void main(){ if(gone(vRest,floor(vC.a+.5))<0.) discard; }`);
const FIELD = `float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float ns(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }`;
const pGround = program(`layout(location=0) in vec2 a; uniform mat4 uVP; out vec3 vPos; uniform vec3 uAt; void main(){ vPos=vec3(a.x*5200.+uAt.x,0,a.y*5200.+uAt.z); gl_Position=uVP*vec4(vPos,1); }`, `in vec3 vPos; out vec4 o; uniform float uScroll; uniform vec4 uPrint[${PRINTS}], uRing[${RINGS}]; ${SH}${LIT}${FIELD}
void main(){ vec2 p=vPos.xz+vec2(0,uScroll), px=floor(p), bl=floor(p/16.), b2=bl+.5, wp=floor(vPos.xz)+.5; float far=length(vPos-uEye), lod=smoothstep(500.,1500.,far), r=mix(h(px),.5,lod), R=length(b2), an=atan(b2.x,b2.y), road=2.6*sin((b2.y-9.)*.16)*clamp((b2.y-9.)/8.,0.,1.);
 bool bare=R<9.2+.5*sin(an*5.)||(R<15.5&&R>9.&&mod(R-1.05*an,6.6)<1.9)||(b2.y>6.&&abs(b2.x-road)<1.7)||length(b2-vec2(-13.,-19.))<7.||(abs(b2.x-12.5)<3.4&&abs(b2.y+6.5)<6.2);
 vec3 dirt=mix(vec3(.055,.038,.026),vec3(.120,.082,.055),r), path=mix(vec3(.105,.078,.044),vec3(.170,.130,.075),r), pod=mix(vec3(.050,.032,.018),vec3(.115,.074,.040),r), grass=mix(vec3(.060,.055,.022),vec3(.125,.108,.046),r), row=mix(vec3(.040,.026,.018),vec3(.085,.056,.038),r)*(.62+.5*step(.5,fract(px.y/8.)));
 float q=ns(bl*.25+3.); vec3 b=bare?(q>.60?pod:q<.34?path:dirt):(mod(bl.y,5.)<1.?dirt:row); if(R>34.+3.*q) b=grass; b*=.90+.18*h(bl); if(bare){ float st=h(floor(p/vec2(1.,5.))+4.); if(st>.965) b=mix(vec3(.30,.215,.10),vec3(.42,.31,.15),r); }
 float press=0.; for(int i=0;i<${PRINTS};i++){ vec4 k=uPrint[i]; if(k.w<=0.) continue; vec2 d=wp-k.xy; float e=length(d)+2.2*(h(px+float(i))-.5); press=max(press,k.w*(1.-smoothstep(k.z*.72,k.z,e))); b=mix(b,b*1.3+.01,k.w*.8*smoothstep(k.z*.8,k.z,e)*(1.-smoothstep(k.z*1.1,k.z*1.5,e))); } b=mix(b,b*.36,press);
 float s=shadow(vPos,vec3(0,1,0)); vec3 n=vec3(0,1,0), l=vec3(.070,.060,.082)+max(uL.y,0.)*s*vec3(.96,.80,.62)*.66+vec3(1.,.54,.20)*.13; l+=heart(vPos,n)*1.2; vec3 c=b*l*1.55;
 for(int i=0;i<${RINGS};i++){ vec4 k=uRing[i]; if(k.w<=0.) continue; float e=(length(wp-k.xy)-k.z+3.*(h(px)-.5))/(3.+k.z*.05); c+=vec3(1.3,.56,.14)*k.w*exp(-e*e); }
 c+=b*burst(vPos,n); o=vec4(tone(fogged(c,vPos,1500.)),1); }`);
// the standing crop: two crossed cards a block, drawn stalk by stalk
const pWheat = program(`layout(location=0) in vec3 a; uniform mat4 uVP; uniform float uTime,uScroll; uniform vec3 uEye; out vec3 vPos; out vec2 vUV; flat out vec2 vS; void main(){ int k=gl_VertexID%6, c=gl_VertexID/6; vec2 q=vec2(k==1||k==2||k==4?1.:0.,k==2||k==4||k==5?1.:0.); float sd=fract(sin(a.x*12.9+a.z*78.2)*437.5), t=a.x*.35+a.z*.2; vec2 d=c==0?vec2(.7071,.7071):vec2(.7071,-.7071);
 vec3 p=vec3(a.x*16.,a.y*16.,a.z*16.-uScroll); p.xz+=d*(q.x-.5)*22.; p.y+=q.y*30.; float w=q.y*q.y*(2.6*sin(uTime*1.5+t)+1.2*sin(uTime*3.1+t*2.3+sd*6.)); p.x+=w; p.z+=w*.5; vPos=p; vUV=vec2(q.x*22.,q.y*30.); vS=vec2(sd,float(c)); gl_Position=uVP*vec4(p,1); }`, `in vec3 vPos; in vec2 vUV; flat in vec2 vS; out vec4 o; uniform float uNear; uniform vec3 uHide; ${SH}${LIT}${FIELD}
void main(){ float far=length(vPos-uEye); if(far<uNear) discard; vec2 to=normalize(uHide.xy-uEye.xz), d=vPos.xz-uEye.xz; float along=dot(d,to), side=abs(d.x*to.y-d.y*to.x); if(along>0.&&along<uHide.z&&side<30.+along*.34){ ivec2 g=ivec2(gl_FragCoord.xy)&1; if(far<uHide.z*.82) discard; if(g.x!=g.y) discard; }
 float x=floor(vUV.x), y=floor(vUV.y), r=h(vec2(x,vS.x*91.+vS.y*17.)), top=19.+9.*h(vec2(x+3.,vS.x*57.)); bool stalk=r>.40, ear=r>.52&&y>top-6.; float w=ear?1.:0.; if(!stalk||y>top){ float r2=h(vec2(x-1.,vS.x*91.+vS.y*17.)), t2=19.+9.*h(vec2(x+2.,vS.x*57.)); if(!(r2>.66&&y<t2-1.&&y>t2-5.)) discard; w=1.; }
 float k=h(vec2(x*3.,y+vS.x*40.)); vec3 b=w>.5?mix(vec3(.42,.27,.075),vec3(.80,.57,.20),k):mix(vec3(.17,.115,.045),vec3(.34,.24,.095),k)*(.35+.65*clamp(y/20.,0.,1.)); float s=shadow(vPos,vec3(0,1,0)); vec3 l=vec3(.066,.058,.080)+s*vec3(.96,.80,.62)*.42+vec3(1.,.54,.20)*.26*clamp(y/24.,0.,1.); l+=heart(vPos,normalize(uCor.xyz-vPos))*1.2; vec3 c=b*l*1.35+b*burst(vPos,normalize(uFlash.xyz-vPos)); o=vec4(tone(fogged(c,vPos,1400.)),1); }`);
const pSky = program(`layout(location=0) in vec2 a; uniform mat4 uInv; out vec3 vD; void main(){ vec4 p=uInv*vec4(a,1,1), q=uInv*vec4(a,-1,1); vD=p.xyz/p.w-q.xyz/q.w; gl_Position=vec4(a,.99999,1); }`, `in vec3 vD; out vec4 o; uniform float uTime; uniform vec3 uMoon; ${LIT}${FIELD}
void main(){ vec3 d=normalize(vD); float up=max(d.y,0.), to=.45+.55*pow(clamp((dot(d,uMoon)+.2)/1.2,0.,1.),2.); vec3 fog=uFog, c=mix(vec3(.012,.012,.026),fog*1.25,exp(-up*3.2)); c+=vec3(.150,.058,.018)*exp(-up*5.)*to; vec2 k=d.xz/(up+.28)*2.2+vec2(uTime*.010,uTime*.016); float cl=ns(k)*.55+ns(k*2.3)*.30+ns(k*5.1)*.15; c+=vec3(.060,.034,.028)*smoothstep(.45,.85,cl)*(1.-exp(-up*9.))*(.5+to); vec2 g=vec2(atan(d.x,d.z)*210.,asin(clamp(d.y,-1.,1.))*210.); c+=smoothstep(.9975,1.,h(floor(g)))*min(up*5.,1.)*vec3(.6,.55,.55)*(1.-smoothstep(.40,.55,cl));
 float an=acos(clamp(dot(d,uMoon),-1.,1.)), sz=.135; c+=vec3(.16,.075,.018)*exp(-max(0.,an-sz)*7.); if(an<sz){ vec3 sx=normalize(cross(vec3(0,1,0),uMoon)); vec2 m=floor(vec2(dot(d,sx),d.y)*170.)/170.; float sp=ns(m*26.+4.)*.6+ns(m*58.)*.4; c=vec3(.90,.47,.125)*(1.-.34*smoothstep(.52,.72,sp)); c=mix(c,vec3(.10,.05,.03),.45*smoothstep(.56,.80,cl)); }
 float a=atan(d.x,d.z); for(int k=0;k<2;k++){ float fk=float(k), q=floor(a*46.+.5)/46., hh=(k==0?.085:.046)*(.62+.25*sin(q*3.1+fk*2.)+.18*sin(q*7.7+fk)+.08*sin(q*19.+3.*fk)); if(d.y<max(floor(hh*120.)/120.,.012)) c=k==0?fog*.72:fog*.44; } o=vec4(tone(c),1); }`);
const pDot = program(`layout(location=0) in vec4 a; layout(location=1) in vec4 c; uniform mat4 uVP; uniform float uH; out vec4 vC; void main(){ gl_Position=uVP*vec4(a.xyz,1); gl_PointSize=max(1.5,a.w*uH/gl_Position.w); vC=c; }`, `in vec4 vC; out vec4 o; uniform float uRound; void main(){ float k=1.; if(uRound>0.){ float r=length(gl_PointCoord*2.-1.); k=pow(max(0.,1.-r),2.2); } o=vec4(vC.rgb*vC.a*k,uRound>0.?0.:vC.a*k); if(vC.r<.0) o=vec4(0,0,0,0); }`);
const pTrail = program(`layout(location=0) in vec4 a; layout(location=1) in float e; uniform mat4 uVP; out vec2 v; void main(){ gl_Position=uVP*vec4(a.xyz,1); v=vec2(a.w,e); }`, `uniform float uHot; in vec2 v; out vec4 o; void main(){ float k=v.x*v.x*pow(v.y,1.5); o=vec4(mix(vec3(.92,.80,.60),vec3(1.5,.62,.14),uHot)*k*(.30+.35*uHot)+vec3(1.,.95,.85)*k*k*.16,0); }`);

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
const wheat = (() => { const vao = gl.createVertexArray(), b = gl.createBuffer(), a = new Float32Array(DATA.trigo.flat()); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, a, gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0); gl.vertexAttribDivisor(0, 1); return { vao, n: a.length / 3 }; })();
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
const S = { nome: 'vigilia', t: 0, speed: 1, play: true, was: null, w: 1, B: null, P: null, origin: [0, 0], stop: 0, shake: 0, parts: [], rings: [], prints: [], trails: [[], []], flash: [0, 0, 0, 0], scroll: 0, foe: null, demo: null, yaw: 36, pitch: 7, dist: 225, at: [0, 62, 0], drag: [0, 0, 1], clock: 0, boneco: true, som: false, beat: 0 };
const rnd = (a, b) => a + (b - a) * Math.random(), MAX = 1300;
const ring = (x, z, amp, speed, life) => { S.rings.push({ x, z, r: 6, amp, speed: speed || 90, life: life || 0.9, age: 0 }); if (S.rings.length > RINGS) S.rings.shift(); };
const print = (x, z, r, v) => { S.prints.push([x, z + S.scroll, r, v]); if (S.prints.length > PRINTS) S.prints.shift(); };
const put = q => { if (S.parts.length < MAX) S.parts.push(Object.assign({ age: 0, g: 260, d: 0.985, a: 0.85, c: [0.42, 0.29, 0.17] }, q)); };
const STRAW = [[0.95, 0.70, 0.34], [0.78, 0.55, 0.24], [0.55, 0.38, 0.16]], any = L => L[Math.floor(Math.random() * L.length)];
function earth(p, a, lean) { // soil thrown up in lumps, and the dust of a dry field
  for (let i = 0; i < 18 * a; i++) { const t = rnd(0, 6.28), s = rnd(0.2, 1) * 58 * Math.sqrt(a); put({ p: [p[0] + rnd(-3, 3), 1, p[2] + rnd(-3, 3)], v: [Math.cos(t) * s + (lean ? lean[0] : 0), rnd(0.2, 1) * 98 * Math.sqrt(a), Math.sin(t) * s + (lean ? lean[2] : 0)], s: rnd(0.8, 2.4), life: rnd(0.4, 1.0), g: 330, c: any([[0.30, 0.20, 0.12], [0.20, 0.13, 0.08], [0.46, 0.33, 0.20]]) }); }
  for (let i = 0; i < 7 * a; i++) { const t = rnd(0, 6.28), s = rnd(0.3, 1) * 46 * Math.sqrt(a); put({ p: [p[0] + rnd(-5, 5), rnd(1, 5), p[2] + rnd(-5, 5)], v: [Math.cos(t) * s, rnd(4, 20), Math.sin(t) * s], g: 3, d: 0.95, s: rnd(6, 12) * Math.sqrt(a), life: rnd(0.7, 1.7), a: 0.10, soft: true, c: [0.58, 0.42, 0.26] }); }
}
function straw(p, n, v, up) { for (let i = 0; i < n; i++) { const t = rnd(0, 6.28), s = rnd(0.2, 1) * v; put({ p: V.add(p, [rnd(-5, 5), rnd(-5, 5), rnd(-5, 5)]), v: [Math.cos(t) * s, rnd(-0.1, 1) * (up || v), Math.sin(t) * s], g: 120, d: 0.962, s: rnd(0.7, 1.8), life: rnd(0.7, 1.9), a: 0.95, c: any(STRAW) }); } }
function splinters(p, n, v) { for (let i = 0; i < n; i++) { const t = rnd(0, 6.28), s = rnd(0.3, 1) * v; put({ p: p.slice(), v: [Math.cos(t) * s, rnd(0.2, 1.2) * v, Math.sin(t) * s], g: 420, d: 0.992, s: rnd(0.8, 2), life: rnd(0.35, 0.8), a: 1, c: any([[0.45, 0.34, 0.22], [0.26, 0.19, 0.12]]) }); } }
function flames(p, n, v, r) { for (let i = 0; i < n; i++) { const a = rnd(0, 6.28), q = r * Math.sqrt(Math.random()); put({ p: [p[0] + Math.cos(a) * q, p[1] + rnd(0, 3), p[2] + Math.sin(a) * q], v: [rnd(-10, 10), rnd(0.4, 1) * v, rnd(-10, 10)], g: -30, d: 0.97, s: rnd(3, 8), life: rnd(0.25, 0.7), a: 0.42, soft: true, fire: true, c: [1.5, rnd(0.45, 0.8), 0.12] }); if (i % 2) put({ p: [p[0] + Math.cos(a) * q, p[1] + 2, p[2] + Math.sin(a) * q], v: [rnd(-22, 22), rnd(0.5, 1.5) * v, rnd(-22, 22)], g: -6, d: 0.985, s: rnd(0.6, 1.6), life: rnd(0.5, 1.4), a: 1, c: [2.6, rnd(0.8, 1.5), 0.25] }); } }
function feathers(p, n) { for (let i = 0; i < n; i++) { const t = rnd(0, 6.28); put({ p: V.add(p, [rnd(-4, 4), rnd(-3, 5), rnd(-4, 4)]), v: [Math.cos(t) * rnd(10, 50), rnd(0, 46), Math.sin(t) * rnd(10, 50)], g: 30, d: 0.955, s: rnd(1, 2.2), life: rnd(0.9, 2.2), a: 1, c: [0.045, 0.048, 0.065] }); } }
function hit(at, arg) { const c = CLIPS[S.nome]; if (!S.foe || !S.boneco || !c.alvo || S.foe.hit) return; const d = V.norm(c.empurra || [c.alvo[0], 0, c.alvo[1]]); S.foe.v = [d[0] * 185 * arg, 150 * arg * (c.alto || 1), d[2] * 185 * arg]; S.foe.hit = true; }
const BLADE = B => M.at(B.scythe, [-24, 128, 2]);
function happen(e, B) {
  const [, kind, arg, x] = e, tip = M.at(B.shR, Rig.tip), root = M.at(B.ftL, [Rig.piv.ftL[0], 1, 1]), quake = v => S.shake = Math.max(S.shake, v), flash = (p, v) => S.flash = [p[0], Math.max(12, p[1]), p[2], v], low = p => [p[0], 0, p[2]];
  if (kind === 'estaca') { earth(tip, 0.5 * arg); print(tip[0], tip[2], 3.6, 1); quake(0.9 * arg); }
  if (kind === 'raiz') { earth(root, 0.55 * arg); print(root[0], root[2], 7.5, 0.7); quake(0.7 * arg); }
  if (kind === 'estala') { straw(M.at(B.chest, [0, 84, 4]), 7 * arg, 34); splinters(M.at(B.chest, [0, 97, 2]), 4 * arg, 50); }
  if (kind === 'parte') { straw(M.at(B.chest, [0, 80, 8]), 40 * arg, 90); splinters(M.at(B.chest, [8, 84, 8]), 22 * arg, 130); quake(2.5); }
  if (kind === 'brado') { straw(M.at(B.head, [0, 102, 38]), 22 * arg, 70); quake(2.8 * arg); }
  if (kind === 'revoada') { for (let i = 0; i < N_CROWS; i++) feathers(M.at(B.chest, Corvos.perch(i)), 6 * arg); }
  if (kind === 'ara') { const p = low(BLADE(B)); earth(p, 0.45, [30, 0, 0]); print(p[0], p[2], 5, 0.8); }
  if (kind === 'crava') { earth(tip, 1.5 * arg); straw([tip[0], 3, tip[2]], 10, 60); print(tip[0], tip[2], 8 * Math.sqrt(arg), 1); quake(4.2 * arg); flash(tip, 0.5 * arg); S.stop = x || 0; }
  if (kind === 'lamina') { const p = low(M.at(B.haL, Rig.claws[1])); earth(p, 0.9 * arg); print(p[0], p[2], 8, 0.8); quake(1.6 * arg); }
  if (kind === 'enterra') { const p = low(BLADE(B)), q = low(M.at(B.scythe, [0, 138, 0])); earth(p, 2.4 * arg); earth(q, 1.4 * arg); straw([q[0], 4, q[2]], 30, 110); print(p[0], p[2], 15, 1); quake(6.5 * arg); flash(q, 0.9); S.stop = x || 0; }
  if (kind === 'arranca') { const p = low(arg > 1 ? BLADE(B) : tip); earth(p, 1.2 * arg, [0, 0, -60]); quake(2 * arg); }
  if (kind === 'puxa' && S.foe && S.boneco) { const f = S.foe; f.hit = true; f.v = [(B.root.t[0] - f.at[0]) * 1.2, 90, (B.root.t[2] + 40 - f.at[1]) * 2.0]; }
  if (kind === 'ceifa') { for (let i = 0; i < 26; i++) { const a = rnd(-1.2, 1.2), r = rnd(50, 130); straw([B.root.t[0] + Math.sin(a) * r, rnd(2, 20), B.root.t[2] + Math.cos(a) * r], 1, 50, 70); } }
  if (kind === 'labareda') { for (let i = 0; i < 34; i++) { const a = CLIPS[S.nome].volta ? rnd(0, 6.28) : rnd(-1.25, 1.25), r = rnd(84, 132); flames([B.root.t[0] + Math.sin(a) * r, 1, B.root.t[2] + Math.cos(a) * r], 2, 62 * arg, 5); } flash([B.root.t[0], 14, B.root.t[2] + 90], 1.2 * arg); }
  if (kind === 'roda') { S.onda = { r: 14, age: 0, at: low(tip) }; ring(tip[0], tip[2], 1.1, 190, 0.9); flash(tip, 2.2); }
  if (kind === 'acende') { flames(M.at(B.chest, [0, 100, -6]), 46 * arg, 120, 26); flames(B.fogo, 20, 60, 8); S.onda = arg > 1 ? { r: 20, age: 0, at: [B.root.t[0], 0, B.root.t[2]] } : null; flash(M.at(B.chest, [0, 96, 10]), 3.0 * arg); quake(5 * arg); if (x) S.stop = x; }
  if (kind === 'solta') { quake(1.2 * arg); } if (kind === 'pega') { splinters(M.at(B.haR, Rig.piv.haR), 8, 60); quake(1.8); }
  if (kind === 'corvo') { const p = [B.root.t[0] + arg[0], 8, B.root.t[2] + arg[1]]; feathers(p, 9); earth(low(p), 0.35); quake(0.9); }
  if (kind === 'cava' || kind === 'brota') { const p = [B.root.t[0] + Rig.tip[0], 0, B.root.t[2]]; earth(p, kind === 'brota' ? 2.6 : 1.3 * arg); straw([p[0], 3, p[2]], 24 * arg, 70, 120); print(p[0] + 8, p[2], 24, 0.9); quake(2.6 * arg); }
  if (kind === 'tomba') { const p = M.at(B.chest, [0, 80, 10]); earth(low(p), 1.2 * arg); straw(p, 26 * arg, 70); quake(3.4 * arg); }
  if (kind === 'pousa') { const p = B.fogo; straw(p, 8, 30); earth(low(p), 0.3); flash([p[0], 12, p[2]], 0.8); }
  if (kind === 'golpe') { const c = CLIPS[S.nome]; let p = M.at(B.chest, [4, 84, 14]); if (c.alvo) { if (!S.foe || !S.boneco) return; p = [S.foe.at[0], 18, S.foe.at[1]]; hit(p, arg); } else straw(p, 30, 110); for (let i = 0; i < 16 * arg; i++) { const t = rnd(0, 6.28), s = rnd(0.3, 1) * 150; put({ p: p.slice(), v: [Math.cos(t) * s, rnd(0.2, 1.2) * 150, Math.sin(t) * s], g: 480, d: 0.992, s: rnd(0.6, 1.6), life: rnd(0.25, 0.6), a: 1, c: [2.0, 1.25, 0.5] }); } flash(p, 0.8 * arg); S.stop = Math.max(S.stop, x || 0); quake(3.4 * arg); }
}
function start(nome, soft) {
  const c = CLIPS[nome]; if (soft && S.P) { S.was = { ...S.P }; S.w = 0; const z = S.P.z || 0; S.origin = [S.origin[0], S.origin[1] + z]; S.was.z = 0; } else { S.was = null; S.w = 1; S.origin = [0, 0]; S.scroll = c.chao ? -2.35 * c.chao : 0; S.cutNow = true; S.at = [0, 62, 0]; S.parts = []; S.prints = []; }
  S.nome = nome; S.t = 0; S.trails = [[], []]; S.rings = []; S.stop = 0; S.onda = null; S.fresh = !soft; S.foe = c.alvo ? { at: [S.origin[0] + c.alvo[0], S.origin[1] + c.alvo[1]], y: 0, v: [0, 0, 0], r: 0, hit: false } : null;
  if (S.auto !== false) { S.goal = c.cam; if (!soft) { [S.yaw, S.pitch, S.dist] = c.cam; S.drag = [0, 0, 1]; } } label();
}
function posed(t) { let P = pose(S.nome, t); if (S.was && S.w < 1) P = pisa(S.was, P, ease(0, 1, S.w)); P.x = (P.x || 0) + S.origin[0]; P.z = (P.z || 0) + S.origin[1]; return P; }
function tick(h) { // one step of 1/120 s of his time
  const c = CLIPS[S.nome], t0 = S.t; S.t += h; S.clock += h; if (S.w < 1) S.w = Math.min(1, S.w + h / 0.40);
  let wrapped = false; if (S.t >= c.dur) { if (c.loop) { S.t -= c.dur; wrapped = true; } else S.t = c.dur; }
  const P = posed(S.t), B = Rig.solve(P), v = c.chao || 0; S.scroll += v * h; S.P = { ...P, x: P.x - S.origin[0], z: P.z - S.origin[1] }; S.B = B;
  if (S.fresh) { Hang.reset(B); S.fresh = false; }
  Hang.step(B, P, h, [13, 0, -18 - 1.9 * v]); Corvos.put(B, c, S.t); S.hot = c.fase === 2 || (c.fase === 1 && S.t > 2.4);
  // the pots sound when what they hang from stops and they do not
  for (const q of ['tin0', 'tin2', 'tin4', 'tin1', 'tin3']) { const n = Nets.nets.find(n => n.s.name === q), e = n.p[n.n - 1], top = n.p[0], a = Math.hypot(e[0] - top[0], e[2] - top[2]), d = n.sw === undefined ? 0 : (a - n.sw) / h; if (n.up && d < -6 && a > 4.5 && S.clock - (n.rang || 0) > 0.6 && S.clock - (S.rang || 0) > 0.28) { n.rang = S.rang = S.clock; Som.ev([0, q === 'tin1' || q === 'tin3' ? 'ossos' : 'lata', Math.min(1.3, a / 9)], S.nome); } n.up = d > 0; n.sw = a; }
  const hb = P.cor === undefined ? 1 : P.cor; S.beat += h * (0.7 + 0.35 * Math.min(hb, 3)); S.cor = hb * (0.85 + 0.25 * Math.sin(S.beat * 6.28) * 0.6 + 0.12 * Math.sin(S.clock * 23) * Math.min(1, hb));
  Som.falas(c, S.nome, t0, S.t, wrapped);
  for (const e of c.ev) if ((e[0] > t0 && e[0] <= S.t) || (wrapped && e[0] > t0)) { Som.ev(e, S.nome); happen(e, B); }
  const on = [c.rastro, c.rastro2, c.rastro3].findIndex(r => r && S.t > r[0] && S.t < r[1]);
  if (on >= 0) {
    const pairs = c.mao && on === 0 ? [[M.at(B.haL, Rig.claws[1]), M.at(B.haL, V.mix(Rig.claws[1], Rig.piv.haL, 0.4))], [M.at(B.haL, Rig.claws[2]), M.at(B.haL, V.mix(Rig.claws[2], Rig.piv.haL, 0.4))]] : c.pe ? [[M.at(B.shR, Rig.tip), M.at(B.shR, V.mix(Rig.tip, Rig.piv.shR, 0.5))]] : c.ponta ? [[M.at(B.scythe, [0, 9, 0]), M.at(B.scythe, [0, 30, 0])]] : [[M.at(B.scythe, Rig.blade[0]), M.at(B.scythe, [-3, 131, 0])]]; pairs.forEach(([a, b], i) => S.trails[i].push({ a, b, age: 0 }));
    if (S.hot && !(c.mao && on === 0) && Math.random() < 0.8) flames(M.at(B.scythe, Rig.blade[Math.floor(Math.random() * 4)]), 1, 26, 3);
  } for (const L of S.trails) { for (const q of L) q.age += h; while (L.length && L[0].age > 0.18) L.shift(); }
  if (c.ara && Math.random() < 0.35) { const p = BLADE(B); earth([p[0] + rnd(-10, 10), 0, p[2] + rnd(-6, 6)], 0.22, [0, 0, -60]); }
  if (c.terra && S.t > c.terra[0] && S.t < c.terra[1] && Math.random() < 0.5) { const a = rnd(0, 6.28), r = rnd(8, 30); earth([B.root.t[0] - 8 + Math.cos(a) * r, 0, B.root.t[2] + Math.sin(a) * r], 0.35, [-Math.sin(a) * 50, 0, Math.cos(a) * 50]); straw([B.root.t[0] - 8 + Math.cos(a) * r, 3, B.root.t[2] + Math.sin(a) * r], 3, 50, 80); }
  for (const q of S.rings) { q.age += h; q.r += q.speed * h; q.z -= v * h; } S.rings = S.rings.filter(q => q.age < q.life);
  if (S.onda) { const o = S.onda; o.age += h; o.r += 165 * h; if (o.age > 0.62) S.onda = null; else for (let i = 0; i < 3; i++) { const a = rnd(0, 6.28); flames([o.at[0] + Math.cos(a) * o.r, 1, o.at[2] + Math.sin(a) * o.r], 2, 70, 5); } }
  const fire = S.hot ? c.fase === 1 ? ease(2.4, 2.7, S.t) : 1 : S.nome === 'queda' ? 0.5 * (1 - ease(0.5, 3.6, S.t)) + ease(7.7, 8.4, S.t) * (1 - ease(10.2, 11.2, S.t)) : 0;
  if (fire > 0 && (P.y || 0) > -40) for (let i = 0; i < (S.nome === 'queda' ? 4 : 7); i++) if (Math.random() < 0.66 * fire) { // the crop on his back, alight
    const fim = S.nome === 'queda' && S.t > 5, u = rnd(-21, 21), y = fim ? Math.min(118, Math.max(6, 150 * P.some + rnd(-12, 22))) : 102 - 0.15 * u + rnd(0, 9); flames(M.at(fim ? B.chest : B.crop, [u * (fim ? 0.7 : 1), y, fim ? rnd(-10, 12) : rnd(-16, -4)]), 1, 58, 4); }
  if (P.some > 0.01 && P.some < 0.98) for (let i = 0; i < 2; i++) { const y = P.some * 120 + rnd(-8, 8); put({ p: [S.origin[0] + rnd(-22, 22), Math.max(2, y), S.origin[1] + rnd(-12, 12)], v: [rnd(-10, 18), rnd(20, 60), rnd(-16, 8)], g: -8, d: 0.992, s: rnd(0.6, 1.6), life: rnd(1.0, 2.8), a: 1, c: Math.random() < 0.5 ? [2.4, 1.1, 0.3] : [0.10, 0.08, 0.07] }); }
  if (Math.random() < 0.03) straw(M.at(B.chest, [rnd(-14, 14), rnd(70, 100), rnd(-8, 8)]), 1, 8, 2);
  if (Math.random() < 0.05 * Math.min(3, hb)) put({ p: V.add(B.fogo, [rnd(-3, 3), rnd(-4, 5), rnd(1, 5)]), v: [rnd(-7, 7), rnd(6, 24), rnd(-4, 9)], g: -6, d: 0.985, s: rnd(0.5, 1.1), life: rnd(0.7, 1.6), a: 1, c: [2.2, 1.25, 0.4] });
  for (const q of S.parts) { q.age += h; q.v[1] -= q.g * h; const d = Math.pow(q.d, h * 120); for (let i = 0; i < 3; i++) { q.v[i] *= d; q.p[i] += q.v[i] * h; } q.p[2] -= v * h; if (q.g > 20 && q.p[1] < 0.5) { q.p[1] = 0.5; q.v = [0, 0, 0]; q.g = 21; } } S.parts = S.parts.filter(q => q.age < q.life);
  if (S.foe && S.foe.hit) { const f = S.foe; f.v[1] -= 560 * h; f.at[0] += f.v[0] * h; f.at[1] += f.v[2] * h; f.y += f.v[1] * h; f.r = Math.min(88, f.r + 260 * h); if (f.y < 0) { f.y = 0; if (f.v[1] < -60) { earth([f.at[0], 1, f.at[1]], 0.8); Som.play('pata', 0.4, 1.2); } f.v[1] = 0; f.v[0] *= 0.90; f.v[2] *= 0.90; } }
  S.shake *= Math.pow(0.0016, h * 1.6); S.flash[3] *= Math.pow(0.00002, h);
}
const DEMO = ['vigilia', 'desafio', 'passo', 'corrida', 'rastelo', 'estocada', 'cabo', 'ceifa', 'reves', 'debulha', 'roda', 'lanca', 'corvos', 'some', 'brota', 'quebra', 'arde', 'salto', 'redemoinho', 'furia', 'queda'];
function advance(dt) {
  if (!S.play) return; let left = dt * S.speed; if (S.stop > 0) { const u = Math.min(S.stop, left); S.stop -= u; left -= u; for (const q of S.parts) q.age += u * 0.2; }
  const h = 1 / 120; S.acc = (S.acc || 0) + left; let n = 0; while (S.acc >= h && n < 14) { S.acc -= h; tick(h); n++; if (S.stop > 0) { S.acc = 0; break; } } if (n === 14) S.acc = 0;
  S.veil = Math.max(0, (S.veil || 0) - dt * 2.2); if (S.demo === null && CLIPS[S.nome].chao && S.scroll > 130) { start(S.nome); S.veil = 1; }
  const c = CLIPS[S.nome], over = c.loop ? S.demo !== null && S.t > 4.7 : S.t >= c.dur;
  if (over) { S.rest = (S.rest || 0) + dt * S.speed; if (S.demo !== null) { if (c.loop || S.rest > (S.nome === 'queda' ? 2.5 : 0.12)) { S.rest = 0; S.demo = (S.demo + 1) % DEMO.length; const away = Math.abs(S.scroll + S.origin[1] + (S.P.z || 0)) > 70 || S.nome === 'some' || DEMO[S.demo] === 'arde'; start(DEMO[S.demo], S.demo !== 0 && !away); if (away || !S.demo) S.veil = 1; } } else if (S.rest > 1.2) { S.rest = 0; start(S.nome); } } else S.rest = 0;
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
  Hang.bones(B, bones); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, texBones); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 3, Rig.count, gl.RGBA, gl.FLOAT, bones);
  const f = 1 - Math.exp(-dt * 5), go = S.goal; if (go) { S.yaw += (((go[0] - S.yaw + 540) % 360) - 180) * f * 0.6; S.pitch += (go[1] - S.pitch) * f * 0.6; S.dist += (go[2] - S.dist) * f * 0.6; }
  const want = [B.root.t[0], 62 + 0.4 * (P.by || 0) + 0.45 * Math.max(0, P.y || 0), B.root.t[2] + (CLIPS[S.nome].olha || 14)]; S.at = V.mix(S.at, want, S.snap ? 1 : 1 - Math.exp(-dt * 6));
  const narrow = Math.max(1, 1.35 * cv.height / cv.width), ya = (S.yaw + S.drag[0]) * rad, pi = clamp(S.pitch + S.drag[1], -4, 80) * rad, D = S.dist * S.drag[2] * narrow, sk = S.shake, T = S.clock * 60; const at = V.add(S.at, [sk * 0.34 * Math.sin(T * 1.9), sk * 0.42 * Math.sin(T * 2.7 + 1), sk * 0.2 * Math.sin(T * 2.2)]);
  const eye = V.add(at, [Math.sin(ya) * Math.cos(pi) * D, Math.sin(pi) * D, Math.cos(ya) * Math.cos(pi) * D]); eye[1] = Math.max(9, eye[1]); S.eye = eye;
  const VP = X.mul(X.persp(44, cv.width / cv.height, 4, 7000), X.look(eye, at)), SM = X.mul(X.ortho(260, 10, 1100), X.look(V.add(S.at, V.mul(LIGHT, 480)), S.at)), prim = 0, cor = [...B.fogo, S.cor * (1 - ease(0, 0.5, P.some || 0))];
  const bind = p => { gl.useProgram(p.p); const u = p.u; u.uVP && gl.uniformMatrix4fv(u.uVP, false, VP); u.uSM && gl.uniformMatrix4fv(u.uSM, false, SM); u.uEye && gl.uniform3fv(u.uEye, eye); u.uL && gl.uniform3fv(u.uL, LIGHT); u.uFog && gl.uniform3fv(u.uFog, FOG); u.uFlash && gl.uniform4fv(u.uFlash, S.flash); u.uCor && gl.uniform4fv(u.uCor, cor); u.uPrim && gl.uniform1f(u.uPrim, prim); u.uBones && gl.uniform1i(u.uBones, 0); u.uPal && gl.uniform1i(u.uPal, 1); u.uSh && gl.uniform1i(u.uSh, 2); u.uSome && gl.uniform1f(u.uSome, P.some || 0); u.uMoon && gl.uniform3fv(u.uMoon, MOON); u.uScale && gl.uniform1f(u.uScale, 1); u.uFar && gl.uniform1f(u.uFar, 4200); u.uNear && gl.uniform1f(u.uNear, 26); u.uTime && gl.uniform1f(u.uTime, S.clock); return u; };
  clear(dt, eye);
  const tw = [-560 - 16, -24, -560 - 16 - S.scroll], place = (u, vp) => { gl.uniform1f(u.uScale, 8); gl.uniform4f(u.uStatic, tw[0], tw[1], tw[2], 0); if (u.uOut) { gl.uniform4fv(u.uOut, hides.o); gl.uniform1fv(u.uSeen, hides.v); } gl.bindVertexArray(tower.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, tower.n); };
  gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, null); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, texPal); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, texBones);
  gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.depthMask(true); gl.bindFramebuffer(gl.FRAMEBUFFER, fbo); gl.viewport(0, 0, 2048, 2048); gl.clear(gl.DEPTH_BUFFER_BIT); let u = bind(pShadow); gl.uniformMatrix4fv(u.uVP, false, SM); gl.bindVertexArray(hero.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, hero.n); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, texSh); gl.activeTexture(gl.TEXTURE0); gl.viewport(0, 0, cv.width, cv.height); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  gl.depthMask(false); u = bind(pSky); gl.uniformMatrix4fv(u.uInv, false, X.inv(VP)); gl.bindVertexArray(vaoQuad); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.depthMask(true);
  u = bind(pGround); gl.uniform3fv(u.uAt, [S.at[0], 0, S.at[2]]); gl.uniform1f(u.uScroll, S.scroll); const pr = new Float32Array(PRINTS * 4), rg = new Float32Array(RINGS * 4); S.prints.forEach((q, n) => pr.set([q[0], q[1] - S.scroll, q[2], q[3] * (1 - prim)], n * 4)); S.rings.forEach((q, n) => rg.set([q.x, q.z, q.r, q.amp * Math.pow(1 - q.age / q.life, 1.5)], n * 4)); gl.uniform4fv(u.uPrint, pr); gl.uniform4fv(u.uRing, rg); gl.bindVertexArray(vaoQuad); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  u = bind(pVox); gl.uniform1f(u.uEyeGlow, P.eye === undefined ? 1 : Math.max(0, P.eye)); gl.bindVertexArray(hero.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, hero.n); place(u);
  u = bind(pWheat); gl.disable(gl.CULL_FACE); gl.uniform1f(u.uScroll, S.scroll); gl.uniform3f(u.uHide, S.at[0], S.at[2], Math.hypot(eye[0] - S.at[0], eye[2] - S.at[2])); gl.bindVertexArray(wheat.vao); gl.drawArraysInstanced(gl.TRIANGLES, 0, 12, wheat.n);
  // what glows and what flies
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); const show = (list, round) => { let n = 0; for (const q of list) { if (n >= 1600) break; dots.a.set([...q.p, q.s, ...q.c, q.a], n++ * 8); } if (!n) return; const v = bind(pDot); gl.uniform1f(v.uH, cv.height / Math.tan(22 * rad) / 2); gl.uniform1f(v.uRound, round); gl.bindVertexArray(dots.vao); gl.bindBuffer(gl.ARRAY_BUFFER, dots.b); gl.bufferSubData(gl.ARRAY_BUFFER, 0, dots.a.subarray(0, n * 8)); gl.drawArrays(gl.POINTS, 0, n); };
  show(S.parts.filter(q => !q.soft).map(q => ({ p: q.p, s: q.s, c: q.c, a: q.a * (1 - q.age / q.life) })), 0);
  const soft = S.parts.filter(q => q.soft).map(q => ({ p: q.p, s: q.s * (1 + 2.2 * q.age / q.life), c: q.c, a: q.a * 1.25 * Math.min(1, q.age * 9) * (1 - q.age / q.life) })), e = Math.max(0, P.eye === undefined ? 1 : P.eye), faded = 1 - ease(0, 0.4, P.some || 0);
  const chaff = FLAKES.slice(0, 150).map(q => { const c = S.clock * q[3], w = (v, n) => ((v % n) + n) % n; return { p: [S.at[0] - 260 + w(q[0] * 520 + c * 17 + 9 * Math.sin(c * 1.3 + q[2] * 9), 520), w(q[1] * 190 + c * 3 + 5 * Math.sin(c * 0.9 + q[0] * 20), 190), S.at[2] - 260 + w(q[2] * 520 - c * 9, 520)], s: 0.9 * q[3], c: [0.95, 0.66, 0.30], a: 0.30 + 0.25 * Math.sin(c * 4 + q[2] * 40) }; }).filter(q => V.len(V.sub(q.p, eye)) > 60); show(chaff, 0);
  for (const s of [1, -1]) soft.push({ p: M.at(B.head, [4.9 * s - 1.5, 110 + 1.2 * s, 39]), s: 6.5 * (0.7 + 0.3 * e), c: [1.1, 0.58, 0.16], a: 0.24 * e * faded });
  soft.push({ p: B.fogo, s: 15 + 5 * Math.min(S.cor, 6), c: [1.1, 0.58, 0.16], a: Math.min(0.5, 0.08 + 0.10 * S.cor) * Math.min(1, S.cor * 2) });
  for (const [x, y, z] of [[12.3, 3.6, -7.5], [12.7, 3.1, -3.2], [-11, 17.5, -14]]) { const p = [x * 16, y * 16, z * 16 - S.scroll]; if (V.len(V.sub(p, eye)) > 60) soft.push({ p, s: 46, c: [1.0, 0.52, 0.16], a: 0.20 }); }
  if (S.flash[3] > 0.05) soft.push({ p: S.flash.slice(0, 3), s: 60, c: [1.1, 0.72, 0.36], a: Math.min(0.55, S.flash[3] * 0.4) }); show(soft, 1);
  for (const L of S.trails) if (L.length > 1) { let n = 0; for (const r of L) { const a = 1 - r.age / 0.18; strip.a.set([...r.a, a, 1, ...r.b, a, 0.05], n); n += 10; if (n >= 4490) break; } gl.uniform1f(bind(pTrail).uHot, S.hot ? 1 : 0); gl.disable(gl.CULL_FACE); gl.bindVertexArray(strip.vao); gl.bindBuffer(gl.ARRAY_BUFFER, strip.b); gl.bufferSubData(gl.ARRAY_BUFFER, 0, strip.a.subarray(0, n)); gl.drawArrays(gl.TRIANGLE_STRIP, 0, n / 5); }
  gl.depthMask(true); gl.disable(gl.BLEND); gl.bindVertexArray(null);
}

// ------------------------------------------------------------------------------------------------ the page
const $ = i => document.getElementById(i), fmt = v => v.toFixed(1).replace('.', ',');
function label() { const c = CLIPS[S.nome]; $('nome').textContent = c.nome; $('texto').textContent = c.texto; $('aviso').textContent = (c.pesado ? 'Golpe pesado, derruba. ' : '') + (c.aviso ? 'Aviso antes do golpe: ' + fmt(c.aviso) + ' s' : c.aberto ? 'Espiga ao alcance por ' + fmt(c.aberto[1] - c.aberto[0]) + ' s' : ''); for (const b of document.querySelectorAll('[data-g]')) b.setAttribute('aria-pressed', String(b.dataset.g === S.nome)); $('demo').setAttribute('aria-pressed', String(S.demo !== null)); $('tempo').max = c.dur; }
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
