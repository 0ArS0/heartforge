// The stage of the last guardians: draws whoever DATA says, and the place where he waits, and plays the clips. Only for looking; nothing of this goes to the game.
'use strict';
const DATA = JSON.parse(document.getElementById('dados').textContent);
Rig.load(DATA); Nets.load(DATA, Rig.names);
const cv = document.getElementById('tela'), gl = cv.getContext('webgl2', { antialias: true, alpha: false });
if (!gl) document.getElementById('texto').textContent = 'Este navegador não abriu o desenho em 3D (WebGL 2). Tente no Chrome ou no Edge.';
const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
const LIGHT = V.norm([-0.52, 0.70, 0.50]), PRINTS = 26, RINGS = 8;
// what each place is made of: the air, the light, the floor (b = its colour, q = what shines in it) and what flies when something falls
const TEMA = {
  atlante: {
    olho: 2.6,
    fog: [0.034, 0.040, 0.070], lua: V.norm([-0.50, 0.30, -1]), sol: 'vec3(.74,.82,1.06)*.66', amb: 'vec3(.056,.066,.100)', tras: 'vec3(1.,.70,.40)*.30', brilho: [0.34, 0.74, 1.25], alcance: 1700, alto: 92, sombra: 330, pedra: [[0.40, 0.41, 0.44], [0.30, 0.31, 0.35], [0.52, 0.52, 0.54]], po: [0.42, 0.42, 0.46], faisca: [0.55, 1.35, 2.3], flocos: [0.70, 0.74, 0.90],
    chao: `vec2 st=vec2(p.x+8.*mod(floor(p.y/16.),2.),p.y), sb=floor(st/16.); float nz=ns(bl*.22+5.), cr=abs(ns(vec2(an*5.+2.,R*.09))-.5)+abs(R-7.)*.0016, w2=abs(ns(vec2(an*2.2+9.,R*.05+4.))-.5); b=mix(vec3(.150,.155,.175),vec3(.215,.220,.240),r)*(.80+.36*h(sb)); if(mod(st.x,16.)<1.||mod(p.y,16.)<1.) b*=.55; if(nz>.60) b=mix(b,mix(vec3(.060,.085,.045),vec3(.100,.130,.065),r),.75); if(R>19.+3.*ns(bl*.4)) b=mix(vec3(.085,.095,.060),vec3(.125,.130,.085),r); if(cr<.030+.05/(R+1.)&&R<24.) b=vec3(.022,.022,.028); else if(w2<.016&&R<16.) b*=.42; if(R<4.5) b*=.55+.30*h(bl);`,
    ceu: 'vec3(.016,.022,.052)', hora: 'vec3(.070,.084,.150)', disco: 'vec3(.95,1.02,1.20)', halo: 'vec3(.10,.13,.24)'
  },
  pedra: {
    olho: 0.95,
    fog: [0.030, 0.022, 0.054], lua: V.norm([-0.42, -0.5, -1]), sol: 'vec3(.80,.74,1.)*.60', amb: 'vec3(.078,.064,.115)', tras: 'vec3(.62,.44,1.)*.40', brilho: [0.66, 0.46, 1.45], alcance: 1900, alto: 92, sombra: 330, pedra: [[0.10, 0.08, 0.16], [0.17, 0.13, 0.26], [0.62, 0.62, 0.47]], po: [0.52, 0.50, 0.46], faisca: [1.25, 0.95, 2.4], flocos: [0.75, 0.50, 1.10],
    chao: `float nz=ns(bl*.22+5.); b=mix(vec3(.400,.405,.270),vec3(.520,.525,.355),r)*(.84+.20*ns(p*.35)); bool an1=abs(R-10.)<.8||abs(R-6.)<.6; if(an1&&ns(bl*.6+2.)>.20){ b=mix(vec3(.012,.009,.022),vec3(.040,.028,.066),r); vec2 gl2=floor(mod(p,16.)/2.); if(h(gl2+bl*9.)>.80&&max(abs(gl2.x-3.5),abs(gl2.y-3.5))<2.6) q=vec3(.20,.13,.50)*min(uCor.w,5.)*.5; } else if(R<12.&&ns(bl*.5)>.60){ b*=vec3(.90,.90,1.02); if(mod(p.x+8.*mod(floor(p.y/8.),2.),16.)<1.||mod(p.y,8.)<1.) b*=.66; }`,
    ceu: 'vec3(.010,.007,.022)', hora: 'vec3(.045,.028,.085)', disco: 'vec3(.0)', halo: 'vec3(.05,.03,.10)'
  },
  forja: {
    olho: 1.5, fogo: 0.75, fog: [0.020, 0.0085, 0.0055], lua: V.norm([0, -0.6, -1]), sol: 'vec3(1.,.62,.34)*.50', amb: 'vec3(.085,.056,.054)', tras: 'vec3(1.,.42,.12)*.62', brilho: [1.20, 0.50, 0.13], alcance: 1700, alto: 102, sombra: 340, pedra: [[0.16, 0.13, 0.14], [0.26, 0.21, 0.21], [0.09, 0.07, 0.08]], po: [0.30, 0.24, 0.22], faisca: [2.6, 1.15, 0.28], flocos: [1.8, 0.75, 0.20],
    chao: `vec2 ck=floor(bl/3.); b=mix(vec3(.034,.030,.036),vec3(.062,.054,.062),r)*(mod(ck.x+ck.y,2.)<1.?1.25:.80)*(.85+.3*h(bl)); vec2 bk=vec2(p.x+8.*mod(floor(p.y/8.),2.),p.y); if(mod(bk.x,16.)<1.||mod(p.y,8.)<1.) b*=.55; bool gut=(abs(b2.x)>11.5&&abs(b2.x)<13.2&&abs(b2.y)<38.)||((abs(R-9.5)<.7||abs(R-15.5)<.7)&&ns(bl*.5)>.36); if(gut){ float fl=ns(p*.10+vec2(uEye.y*.0,uCor.w*.15)); b=vec3(.03,.012,.006); q=mix(vec3(.34,.055,.006),vec3(1.05,.34,.045),smoothstep(.25,.9,fl))*(.55+.14*min(uCor.w,6.)); }`,
    ceu: 'vec3(.012,.005,.004)', hora: 'vec3(.050,.016,.006)', disco: 'vec3(.0)', halo: 'vec3(.06,.02,.006)'
  },
  azhur: {
    olho: 1.05, fogo: 0.9, fog: [0.020, 0.030, 0.034], lua: V.norm([-0.20, 0.50, -1]), sol: 'vec3(.86,.92,.98)*.74', amb: 'vec3(.070,.084,.098)', tras: 'vec3(1.,.74,.36)*.30', brilho: [1.05, 0.76, 0.30], alcance: 2100, alto: 100, sombra: 440, pedra: [[0.16, 0.19, 0.20], [0.26, 0.30, 0.31], [0.38, 0.42, 0.42]], po: [0.36, 0.38, 0.38], faisca: [2.1, 1.5, 0.55], flocos: [0.62, 0.66, 0.62],
    // a round floor of slabs, ring inside ring like an iris; the writing between them has been dark for an age
    chao: `float RR=length(wp/16.), A=an/6.28318+.5, k0=floor(RR/2.6), n0=max(6.,floor(k0*3.5)+5.), sa=A*n0+h(vec2(k0,3.)), fa=fract(sa), fr=fract(RR/2.6); vec2 id=vec2(k0,floor(sa)); b=mix(vec3(.085,.098,.105),vec3(.140,.158,.165),r)*(.72+.50*h(id)); float cr=abs(ns(vec2(an*4.+2.,R*.10))-.5); if(fr<.05||min(fa,1.-fa)*6.28*RR/n0<.06) b*=.42; bool trilho=(RR>7.4&&RR<8.5)||(RR>18.2&&RR<19.5); if(trilho&&RR<22.){ b=vec3(.030,.036,.040)*(.8+.4*h(bl)); vec2 g=vec2(floor(A*(RR<10.?150.:330.)),floor((RR-(RR<10.?7.4:18.2))*(RR<10.?4.5:3.9))); if(mod(g.x,4.)>.5&&g.y>.5&&g.y<4.5&&h(g+3.)>.45){ b=vec3(.11,.095,.050); q=vec3(.85,.58,.16)*uMais.y*.9; } } if(RR>22.+4.*ns(bl*.35)) b=mix(vec3(.060,.070,.066),vec3(.095,.105,.095),r)*(.7+.5*ns(bl*.5)); if(cr<.020+.03/(R+1.)&&R<22.) b*=.30; b*=.60+.36*ns(wp*.045);`,
    ceu: 'vec3(.008,.014,.020)', hora: 'vec3(.040,.058,.058)', disco: 'vec3(.0015,.002,.003)', halo: 'vec3(.30,.22,.085)',
    globos: true
  }
};
for (const k of ['vareth1', 'vareth2', 'vareth3']) TEMA[k] = TEMA[k] || { ...TEMA.forja, olho: 2.2, alto: 46, sombra: 190, brilho: [1.25, 0.40, 0.14] };
Object.assign(TEMA.vareth3, { alto: 112, sombra: 340 });
const ARENA = DATA.arena ? Arena : null; if (ARENA) { Rig.martelo = false; ARENA.A = DATA.arena; ARENA.sl = ARENA.glsl(); }      // a place with a machine in it (catedral.js)
const TM = ARENA ? { ...ARENA.tema, ...(DATA.quem === 'vareth3' ? { alto: 112, sombra: 340 } : {}) } : TEMA[DATA.quem], FOG = TM.fog, MOON = TM.lua, v3 = a => 'vec3(' + a.map(q => q.toFixed(3)).join() + ')';
// what only the Eye needs: the sky seen through the pupil (stars at many distances, so they slide past each other when you move), writing that goes out, light in the shape of people, and everything wet
const ALEM = `float hq(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); } float n3(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(mix(hq(i),hq(i+vec3(1,0,0)),f.x),mix(hq(i+vec3(0,1,0)),hq(i+vec3(1,1,0)),f.x),f.y),mix(mix(hq(i+vec3(0,0,1)),hq(i+vec3(1,0,1)),f.x),mix(hq(i+vec3(0,1,1)),hq(i+vec3(1,1,1)),f.x),f.y),f.z); }
vec3 alem(vec3 p, vec3 d){ float a=n3(d*2.3+4.), b2=n3(d*4.7+11.), e=n3(d*11.+2.), m=a*.6+b2*.4; vec3 c=mix(vec3(.0008,.0014,.005),vec3(.004,.009,.030),smoothstep(.25,.75,m)); c+=vec3(.025,.085,.26)*pow(smoothstep(.48,.90,m),2.)*(.4+e); c+=vec3(.50,.30,.10)*pow(smoothstep(.58,.95,b2*.7+a*.35),2.)*(.3+e);
 float t=14.; vec3 last=vec3(9e9); for(int i=0;i<15;i++){ float cz=18.+float(i)*9.; vec3 q=p+d*t, ci=floor(q/cz); float r=hq(ci+float(i)*3.); if(r>.62){ vec3 s=(ci+.22+.56*vec3(hq(ci+7.),hq(ci+13.),hq(ci+19.)))*cz, w=s-p; float al=dot(w,d), dd=length(w-d*al), g=(p==vec3(0.)?.10+.0021*t:.30+.0034*t)*(r>.95?2.1:1.); float tw=.75+.25*sin(uMais.w*(1.+3.*hq(ci+3.))+r*90.); c+=mix(vec3(.62,.76,1.25),vec3(1.25,.95,.55),step(.80,hq(ci+5.)))*tw*(exp(-dd*dd/(g*g))*1.5+exp(-dd/(g*3.2))*.10)*(1.-float(i)*.035); } t+=cz*.92; } return c; }`;
const AZ = TM.globos ? {
  ceu: ALEM,
  // the wall lets go of itself, piece by piece, from the top
  solta: ` if(uMais.x>0.){ vec3 cc=floor(vec3(aP.xyz)/vec3(13.,9.,13.)); float hh=fract(sin(dot(cc,vec3(12.99,78.23,37.72)))*43758.5), kk=smoothstep(.62*fract(hh*3.7),.62*fract(hh*3.7)+.38,uMais.x)*smoothstep(17.,24.,cc.y*9.+9.*hh); kk*=kk; float vai=step(.16,fract(hh*7.3)); vPos+=vec3(5.*sin(uMais.w*.5+hh*40.),mix(26.+70.*hh,900.,vai)*kk+5.*kk*sin(uMais.w*.7+hh*60.),5.*cos(uMais.w*.4+hh*50.))*vec3(kk,1.,kk); }`,
  vs: `const vec4 GLOBO[${DATA.globos.length}]=vec4[](${DATA.globos.map(q => 'vec4(' + q.map(a => a.toFixed(2)).join() + ')').join()}); uniform vec4 uMais; flat out vec3 vS;`,
  liso: ` vS=vN; vec3 mm=vec3(aP.xyz)-vec3(${DATA.half.toFixed(1)},0,${DATA.half.toFixed(1)})+.5*sz; for(int i=0;i<${DATA.globos.length};i++){ vec3 g=mm-GLOBO[i].xyz; if(length(g)<GLOBO[i].w+2.) { vS=normalize(vec3(dot(r0.xyz,g),dot(r1.xyz,g),dot(r2.xyz,g))); vS*=1.5; break; } }`,
  fs: `flat in vec3 vS; ${ALEM}`,
  cor: `vec3 c9; float molha=0.; if(!far&&kd>3.5){ vec3 vv=normalize(uEye-vPos); if(kd>6.5){ float z=hq(floor(vRest/2.)+floor(uMais.w*9.)*.37); if(z*.55+.45*hq(floor(vRest/5.)+.5)>uMais.z*1.02) discard; vec3 q9=vC.rgb; float e=pow(1.-abs(dot(n,vv)),2.), on9=.84+.16*sin(vPos.y*.55-uMais.w*4.), br=q9.r*q9.r; if(q9.b>.8) c9=vec3(1.75,1.02,.40)*1.5*on9; else if(q9.b>.3) { float tras=max(dot(n,normalize(vec3(.55,.30,-.78))),0.)+.7*max(dot(n,normalize(vec3(-.8,.45,-.4))),0.); c9=vec3(.0030,.0024,.0026)+vec3(.020,.0125,.0075)*q9.g*(.2+.9*max(n.y,0.)+.5*max(dot(n,normalize(vec3(-.6,.3,.7))),0.))+vec3(1.45,.56,.14)*(br*.55+tras*(.10+.35*e)*(.4+.6*q9.g)+e*e*.10)*on9; } else c9=vec3(1.05,.74,.36)*(.06+.16*q9.g*(.5+max(n.y,0.))+.95*br+.35*e)*on9; o=vec4(tone(c9*1.15),1); return; }
 if(kd>5.5){ float k9=clamp(uMais.y*(.82+.30*sin(vPos.y*.05+uMais.w*2.)),0.,1.2); c9=mix(vec3(.0035,.0045,.005),b*1.75,k9*k9*.6+k9*.4); o=vec4(tone(fogged(c9,vPos,uFar)),1); return; }
 if(kd<4.5){ vec3 al=alem(vPos,-vv)*uMais.x; al=mix(al,vec3(.42,.66,1.12)*dot(al,vec3(.34)),.85*(1.-smoothstep(.5,1.2,max(al.r,al.b)))*w); al*=mix(1.,mix(.30,1.,smoothstep(.30,.8,max(al.r,al.b))),w); if(w<.5) c9=al+vec3(.0008); else { float e=pow(1.-max(dot(n,vv),0.),1.6), nl9=max(dot(n,uL),0.); c9=b*(${TM.amb}*1.6+nl9*vec3(.70,.78,.95)*.50+max(dot(n,normalize(vec3(.2,.4,-.9))),0.)*vec3(.40,.52,.85)*.5)*1.0+al*.80+vec3(.060,.105,.20)*e*.50+b*min(dot(burst(vPos,n),vec3(.33)),.8)*vec3(.42,.55,.72); } if(g<.10) c9+=vec3(.5,.7,1.8)*smoothstep(.10,0.,g); o=vec4(tone(c9),1); return; }
 molha=1.; kd=0.; }`,
  brilho: `{ bool gl9=dot(vS,vS)>1.5; vec3 sn=normalize(vS), vv=normalize(uEye-vPos), m9=normalize(vv+uL), m8=normalize(vv+normalize(vec3(.62,.22,.72))); float f9=pow(1.-max(dot(sn,vv),0.),4.); c+=molha*(gl9?1.:.36)*(pow(max(dot(sn,m9),0.),gl9?150.:30.)*(gl9?2.2:.42)*(gl9?vec3(.95,1.,1.05):vec3(.95,.96,.84))*(.25+.75*s)+pow(max(dot(sn,m8),0.),gl9?60.:22.)*(gl9?.30:.045)*vec3(.92,.95,.86)+f9*(gl9?.07:.035)*vec3(.5,.62,.60)); }`,
  iris: `if(!far&&kd<2.5){ vec3 sn=normalize(vS), vv=normalize(uEye-vPos), m9=normalize(vv+uL); c+=(pow(max(dot(sn,m9),0.),420.)*2.6+pow(max(dot(sn,m9),0.),60.)*.10)*vec3(.95,1.,1.05)+pow(1.-max(dot(sn,vv),0.),4.)*.10*vec3(.5,.62,.7); }`
} : { ceu: '', solta: '', vs: '', liso: '', fs: '', cor: '', brilho: '', iris: '' };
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
uniform mat4 uVP; uniform sampler2D uBones, uPal; uniform vec4 uStatic; uniform vec2 uGrao; uniform float uScale; uniform vec4 uOut[HIDES]; uniform float uSeen[HIDES];
flat out float vSeen; out vec3 vPos, vN, vRest; flat out vec4 vC; ${AZ.vs}
void main(){ int d=int(aP.w&7u), ax=d/2; float sz=aP.w>7u?2.:1.; float s=(d&1)==0?1.:0.; vec3 c=vec3(0); c[ax]=s; c[(ax+1)%3]=float(gl_VertexID&1); c[(ax+2)%3]=float(gl_VertexID>>1); vec3 n=vec3(0); n[ax]=s*2.-1.;
 vec3 p=vec3(aP.xyz)+c*sz; int ci=int(aC.x)+int(aC.y)*256; vC=texelFetch(uPal,ivec2(ci,0),0); vC.a*=255.;
 vSeen=1.; if(uScale>1.){ vPos=p*uScale+uStatic.xyz;${AZ.solta} vec3 m=(vec3(aP.xyz)+.5)*uScale+vec3(uStatic.x,0.,uStatic.x); for(int i=0;i<HIDES;i++) if((vC.a>7.5?-uOut[i].z:uOut[i].z)>0.&&m.y>uOut[i].w&&distance(m.xz,uOut[i].xy)<abs(uOut[i].z)) vSeen=min(vSeen,uSeen[i]); vN=n; vRest=vec3(aP.xyz); }
 else { p=(p-vec3(uGrao.x,0,uGrao.x))*uGrao.y; vRest=vec3(aP.xyz); vec4 r0=vec4(0),r1=vec4(0),r2=vec4(0); for(int k=0;k<4;k++){ float w=aW[k]; if(w<=0.) continue; int b=int(aB[k]); r0+=w*texelFetch(uBones,ivec2(0,b),0); r1+=w*texelFetch(uBones,ivec2(1,b),0); r2+=w*texelFetch(uBones,ivec2(2,b),0);} 
  vec4 q=vec4(p,1); vPos=vec3(dot(r0,q),dot(r1,q),dot(r2,q)); vN=normalize(vec3(dot(r0.xyz,n),dot(r1.xyz,n),dot(r2.xyz,n)));${AZ.liso} }
 gl_Position=uVP*vec4(vPos,1); }`;
const SH = `uniform sampler2DShadow uSh; uniform mat4 uSM; float shadow(vec3 p, vec3 n){ vec4 q=uSM*vec4(p+n*1.1,1); vec3 c=q.xyz*.5+.5; if(any(lessThan(c,vec3(0)))||any(greaterThan(c,vec3(1)))) return 1.; float s=0.; for(int i=-1;i<2;i++) for(int j=-1;j<2;j++) s+=texture(uSh,vec3(c.xy+vec2(i,j)*.75/2048.,c.z-.0009)); return s/9.; }`;
const SOME = `uniform float uSome; float h31(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
float gone(vec3 r, float a){ return uSome<=0.||a>7.5?1.:h31(floor(r/2.))*.34+r.y/190.*.9+.02-uSome*1.35; }`;
const LIT = `${TM.globos ? 'uniform vec4 uMais;' : ''} uniform vec3 uEye,uL,uFog; uniform vec4 uFlash,uCor; uniform float uPrim; vec3 fogged(vec3 c, vec3 p, float far){ ${TM.globos ? 'c*=1.-.80*uMais.z;' : ''} float d=length(p-uEye); float w=(1.-exp(-d/far))*(.35+.65*exp(-max(p.y,0.)/420.)); return mix(c,uFog*(1.+uPrim*vec3(1.5,1.0,.4))${TM.globos ? '*(1.-.65*uMais.z)*mix(vec3(1.),vec3(.55,.62,1.15),uMais.x)' : ''},w); } vec3 tone(vec3 c){ c*=1.5; c=c*(1.+c/5.)/(1.+c); return pow(clamp(c*1.06,0.,1.),vec3(1./2.2)); }
${ARENA ? ARENA.sl.luz : ''}
vec3 heart(vec3 p, vec3 n){ vec3 f=uCor.xyz-p; float d=dot(f,f); return ${v3(TM.brilho)}*min(uCor.w,7.)*(.30+.70*max(dot(n,normalize(f)),0.))*2700./(d+2600.); }
vec3 burst(vec3 p, vec3 n){ vec3 f=uFlash.xyz-p; return max(dot(n,normalize(f)),0.)*uFlash.w*vec3(1.,.70,.40)*900./(dot(f,f)+300.)${ARENA ? '+luz(p,n)' : ''}; }`;
const pVox = program(VOX, `in vec3 vPos,vN,vRest; flat in float vSeen; flat in vec4 vC; out vec4 o; uniform vec3 uFenda; uniform float uEyeGlow,uFar,uScale,uNear${ARENA ? ',uCorte,uApaga' : ''}; uniform vec3 uHide; ${SOME}${SH}${LIT}${AZ.fs}
float h(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
void main(){ vec3 n=normalize(vN); bool far=uScale>1.; float a=floor(vC.a+.5), w=far?0.:floor(a/8.), kd=far?mod(a,8.):a-w*8.; if(far${ARENA ? '||uCorte>.5' : ''}){ float fd=length(vPos-uEye); if(fd<uNear) discard; vec2 to=normalize(uHide.xy-uEye.xz), dd=vPos.xz-uEye.xz; float al=dot(dd,to), sd=abs(dd.x*to.y-dd.y*to.x); if(al<uHide.z-40.&&sd<60.+al*.36&&vPos.y>26.) discard; if(vSeen<.999){ ivec2 d=ivec2(gl_FragCoord.xy)&3; int q=((d.x^d.y)&1)*8+(d.y&1)*4+(((d.x^d.y)>>1)&1)*2+((d.y>>1)&1); if(vSeen<(float(q)+.5)/16.) discard; } } float g=far?1.:gone(vRest,a); if(g<0.) discard;
 vec3 b=pow(vC.rgb,vec3(2.2)); if(far){ vec3 q=floor(vPos-n*.02); b*=.78+.44*h(q)+.10*(h(floor(q/vec3(4.,1.,4.)))-.5); } ${AZ.cor}
 if(kd>1.5&&kd<3.5){ vec3 c; if(far) c=b*(${(TM.fogo || 2.2).toFixed(2)}${ARENA ? '*(1.-.97*uApaga)' : ''})*(.55+.75*h(floor(vPos/vec3(8.,8.,8.)))); else if(kd<2.5) c=mix(b*.05+.01,b*${TM.olho.toFixed(2)}+.03,min(uEyeGlow,1.))*max(1.,.6+.4*uEyeGlow); else c=mix(b*.02,b*(1.3+1.2*b.g),min(uCor.w*1.2,1.))*(.50+.30*min(uCor.w,7.)); ${AZ.iris} o=vec4(tone(far?fogged(c,vPos,2600.):c),1); return; }
 bool fd=${TM.globos ? "false" : "!far&&kd>4.5"}; if(fd){ float on=kd<5.5?uFenda.x:kd<6.5?uFenda.y:uFenda.z; vec3 g2=b*(1.1+1.5*b.g)*(.55+.30*min(uCor.w,6.)); if(on>.02){ o=vec4(tone(mix(b*.02,g2,min(on,1.))),1); if(on>.98) return; } b=mix(vec3(.018,.020,.027),b,min(on,1.)*.8); kd=1.; }
 vec3 v=normalize(uEye-vPos); float nl=max(dot(n,uL),0.), s=shadow(vPos,n); vec3 l=${TM.amb}*(.78+.34*n.y); l+=nl*s*${TM.sol}; vec3 r=normalize(vec3(.20,.40,-.90)); l+=max(dot(n,r),0.)*${TM.tras}; l+=max(dot(n,normalize(vec3(.62,.22,.72))),0.)*vec3(.64,.62,.74)*.24; l+=max(-n.y,0.)*${TM.amb};
 if(far) l*=.50${ARENA ? '*(1.-.45*uApaga)' : ''}; l+=heart(vPos,n)*(kd>3.5?1.4:1.)*.9; vec3 c=b*l*(far?1.20:(kd<.5&&b.r>.30?1.45:1.95)); if(kd>.5&&kd<1.5||kd>3.5){ float ice=kd>3.5?1.:0.; vec3 m=normalize(v+uL); c+=(b*.7+.05)*pow(max(dot(n,m),0.),26.)*s*vec3(1.1,1.,.9)*mix(1.9,1.1,ice); m=normalize(v+r); c+=(b*.7+.05)*pow(max(dot(n,m),0.),18.)*vec3(1.,.62,.3)*.9; c+=ice*(w>.5?1.:.0)*vec3(.05,.13,.20)*(.5+.5*pow(1.-max(dot(n,v),0.),2.)); }
 ${AZ.brilho} c+=b*burst(vPos,n); if(!far&&g<.10) c+=vec3(3.0,1.25,.25)*smoothstep(.10,0.,g); o=vec4(tone(fogged(c,vPos,far?1500.:uFar)),1); }`);
const pShadow = program(VOX, `in vec3 vPos,vN,vRest; flat in vec4 vC; ${SOME} void main(){ if(gone(vRest,floor(vC.a+.5))<0.${TM.globos ? '||floor(vC.a+.5)==7.' : ''}) discard; }`);
const FIELD = `float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float ns(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }`;
const pGround = program(`layout(location=0) in vec2 a; uniform mat4 uVP; out vec3 vPos; uniform vec3 uAt; void main(){ vPos=vec3(a.x*5200.+uAt.x,0,a.y*5200.+uAt.z); gl_Position=uVP*vec4(vPos,1); }`, `in vec3 vPos; out vec4 o; uniform float uScroll, uTime; uniform vec4 uPoca[24]; uniform vec4 uPrint[${PRINTS}], uRing[${RINGS}]; ${SH}${LIT}${FIELD}${ARENA ? ARENA.sl.canal : ''}
void main(){ vec2 p=vPos.xz+vec2(0,uScroll), px=floor(p), bl=floor(p/16.), b2=bl+.5, wp=floor(vPos.xz)+.5; float far=length(vPos-uEye), lod=smoothstep(500.,1500.,far), r=mix(h(px),.5,lod), R=length(b2), an=atan(b2.x,b2.y), road=0.;
 vec2 cw=p/34., ci=floor(cw); float d1=9., d2=9.; for(int i=-1;i<2;i++) for(int j=-1;j<2;j++){ vec2 g=ci+vec2(i,j); float d=length(cw-g-vec2(h(g),h(g+7.))); if(d<d1){ d2=d1; d1=d; } else d2=min(d2,d); }
 vec3 b=vec3(0), q=vec3(0); ${TM.chao} b*=.92+.14*h(bl);
 float press=0.; for(int i=0;i<${PRINTS};i++){ vec4 k=uPrint[i]; if(k.w<=0.) continue; vec2 d=wp-k.xy; float e=length(d)+2.2*(h(px+float(i))-.5); press=max(press,k.w*(1.-smoothstep(k.z*.72,k.z,e))); b=mix(b,b*1.3+.01,k.w*.8*smoothstep(k.z*.8,k.z,e)*(1.-smoothstep(k.z*1.1,k.z*1.5,e))); } b=mix(b,b*.36,press);
 float po=0.; for(int i=0;i<24;i++){ vec4 k=uPoca[i]; if(k.w<=0.) continue; float e=length(wp-k.xy)+(ns(wp*.11+float(i)*7.)-.5)*k.z*.55; po=max(po,k.w*(1.-smoothstep(k.z-2.5,k.z,e))); b=mix(b,vec3(.012,.008,.008),min(k.w*1.5,1.)*(1.-smoothstep(k.z,k.z+5.,e))); } if(po>0.){ float fl=ns(wp*.085+vec2(uTime*.22,uTime*.13))*.65+ns(wp*.21-vec2(uTime*.3))*.35; q=mix(q,mix(vec3(.16,.016,.003),vec3(1.25,.30,.022),smoothstep(.30,.74,fl))*min(po,1.),min(po*1.6,1.)); } float s=shadow(vPos,vec3(0,1,0)); vec3 n=vec3(0,1,0), l=${TM.amb}*1.15+max(uL.y,0.)*s*${TM.sol}+${TM.tras}*.35; l+=heart(vPos,n)*1.2; vec3 c=b*l*.95+q;
 for(int i=0;i<${RINGS};i++){ vec4 k=uRing[i]; if(k.w<=0.) continue; float e=(length(wp-k.xy)-k.z+3.*(h(px)-.5))/(3.+k.z*.05); c+=${v3(TM.brilho)}*.9*k.w*exp(-e*e); }
 c+=b*burst(vPos,n); o=vec4(tone(fogged(c,vPos,1500.)),1); }`);
const pSky = program(`layout(location=0) in vec2 a; uniform mat4 uInv; out vec3 vD; void main(){ vec4 p=uInv*vec4(a,1,1), q=uInv*vec4(a,-1,1); vD=p.xyz/p.w-q.xyz/q.w; gl_Position=vec4(a,.99999,1); }`, `in vec3 vD; out vec4 o; uniform float uTime; uniform vec3 uMoon; ${LIT}${FIELD}${AZ.ceu}
void main(){ vec3 d=normalize(vD); float up=max(d.y,0.), to=.45+.55*pow(clamp((dot(d,uMoon)+.2)/1.2,0.,1.),2.); vec3 fog=uFog, c=mix(${TM.ceu},fog*.95,exp(-up*3.2)); c+=${TM.hora}*exp(-up*4.)*to; vec2 k=d.xz/(up+.28)*2.2+vec2(uTime*.010,uTime*.016); float cl=ns(k)*.55+ns(k*2.3)*.30+ns(k*5.1)*.15; c+=${TM.hora}*.35*smoothstep(.45,.85,cl)*(1.-exp(-up*9.))*(.5+to); vec2 g=vec2(atan(d.x,d.z)*210.,asin(clamp(d.y,-1.,1.))*210.); c+=smoothstep(.9975,1.,h(floor(g)))*min(up*5.,1.)*vec3(.6,.55,.55)*(1.-smoothstep(.40,.55,cl));
 float an=acos(clamp(dot(d,uMoon),-1.,1.)), sz=.105; c+=${TM.halo}*exp(-max(0.,an-sz)*6.); if(an<sz){ c=${TM.disco}; c*=1.-.46*exp(-pow((d.y-uMoon.y-.05-.012*sin(d.x*40.))/.010,2.))-.34*exp(-pow((d.y-uMoon.y+.045)/.014,2.)); }
 float a=atan(d.x,d.z); for(int k=0;k<2;k++){ float fk=float(k), q=floor(a*46.+.5)/46., hh=(k==0?.085:.046)*(.62+.25*sin(q*3.1+fk*2.)+.18*sin(q*7.7+fk)+.08*sin(q*19.+3.*fk)); if(d.y<max(floor(hh*120.)/120.,.012)) c=k==0?fog*.72:fog*.44; } ${TM.globos ? 'if(uMais.x>0.) c=mix(c*mix(vec3(1.),vec3(.30,.38,.72),uMais.x),alem(vec3(0.),d)*1.15+fog*.35*exp(-up*7.),uMais.x*smoothstep(.0,.10,d.y)); c*=1.-.75*uMais.z;' : ''} o=vec4(tone(c),1); }`);
const pDot = program(`layout(location=0) in vec4 a; layout(location=1) in vec4 c; uniform mat4 uVP; uniform float uH; out vec4 vC; void main(){ gl_Position=uVP*vec4(a.xyz,1); gl_PointSize=max(1.5,a.w*uH/gl_Position.w); vC=c; }`, `in vec4 vC; out vec4 o; uniform float uRound; void main(){ float k=1.; if(uRound>0.){ float r=length(gl_PointCoord*2.-1.); k=pow(max(0.,1.-r),2.2); } o=vec4(vC.rgb*vC.a*k,uRound>0.?0.:vC.a*k); if(vC.r<.0) o=vec4(0,0,0,0); }`);
const pTrail = program(`layout(location=0) in vec4 a; layout(location=1) in float e; uniform mat4 uVP; out vec2 v; void main(){ gl_Position=uVP*vec4(a.xyz,1); v=vec2(a.w,e); }`, `uniform float uHot; uniform vec3 uTom; in vec2 v; out vec4 o; void main(){ float k=v.x*v.x*pow(v.y,1.5); o=vec4(mix(vec3(.80,.84,.95),uTom,uHot)*k*(.30+.35*uHot)+vec3(1.,.95,.85)*k*k*.16,0); }`);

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
const ossos = n => { const a = new Float32Array(n * 12), t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, 3, n, 0, gl.RGBA, gl.FLOAT, a); for (const q of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, q, gl.NEAREST); return { a, t, n }; };
const outro = DATA.outro ? { ...voxels(bytes(DATA.outro.hero)), o: ossos(DATA.outro.bones.length + DATA.outro.softs.reduce((a, s) => a + s.rows * s.cols, 0)) } : null;      // a second body in the same scene, with bones of its own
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

if (ARENA) ARENA.load(DATA.arena);

// ------------------------------------------------------------------------------------------------ playing
const S = { nome: DEMO[0], t: 0, speed: 1, play: true, was: null, w: 1, B: null, P: null, origin: [0, 0], stop: 0, shake: 0, parts: [], rings: [], prints: [], trails: [[], [], []], flash: [0, 0, 0, 0], scroll: 0, foe: null, demo: null, yaw: 36, pitch: 7, dist: 225, at: [0, TM.alto, 0], drag: [0, 0, 1], clock: 0, boneco: true, som: false, beat: 0 };
const rnd = (a, b) => a + (b - a) * Math.random(), MAX = 1300;
const ring = (x, z, amp, speed, life) => { S.rings.push({ x, z, r: 6, amp, speed: speed || 90, life: life || 0.9, age: 0 }); if (S.rings.length > RINGS) S.rings.shift(); };
const print = (x, z, r, v) => { S.prints.push([x, z + S.scroll, r, v]); if (S.prints.length > PRINTS) S.prints.shift(); };
const put = q => { if (S.parts.length < MAX) S.parts.push(Object.assign({ age: 0, g: 260, d: 0.985, a: 0.85, c: [0.42, 0.29, 0.17] }, q)); };
const any = L => L[Math.floor(Math.random() * L.length)];
function dust(p, a, lean) { // stone: pieces that weigh, and the dust that stays
  for (let i = 0; i < 15 * a; i++) { const t = rnd(0, 6.28), s = rnd(0.2, 1) * 78 * Math.sqrt(a); put({ p: [p[0] + rnd(-4, 4), 1, p[2] + rnd(-4, 4)], v: [Math.cos(t) * s + (lean ? lean[0] : 0), rnd(0.2, 1) * 120 * Math.sqrt(a), Math.sin(t) * s + (lean ? lean[2] : 0)], s: rnd(0.9, 2.9), life: rnd(0.5, 1.3), g: 400, a: 1, c: any(TM.pedra) }); }
  for (let i = 0; i < 9 * a; i++) { const t = rnd(0, 6.28), s = rnd(0.3, 1) * 56 * Math.sqrt(a); put({ p: [p[0] + rnd(-6, 6), rnd(1, 6), p[2] + rnd(-6, 6)], v: [Math.cos(t) * s + (lean ? lean[0] * 0.4 : 0), rnd(3, 20), Math.sin(t) * s + (lean ? lean[2] * 0.4 : 0)], g: 2, d: 0.95, s: rnd(7, 16) * Math.sqrt(a), life: rnd(0.9, 2.3), a: 0.10, soft: true, c: TM.po }); }
}
const bits = (p, n, v, L, k) => { for (let i = 0; i < n; i++) { const t = rnd(0, 6.28), s = rnd(0.3, 1) * v; put({ p: V.add(p, [rnd(-4, 4), rnd(-4, 4), rnd(-4, 4)]), v: [Math.cos(t) * s, rnd(0.1, 1.2) * v, Math.sin(t) * s], g: k || 420, d: k ? 0.965 : 0.992, s: rnd(0.8, 2.4), life: rnd(0.4, k ? 1.8 : 1.0), a: 1, c: any(L) }); } };
const stones = (p, n, v) => bits(p, n, v, TM.pedra), sparks = (p, n, v) => bits(p, n, v, [TM.faisca, TM.faisca.map(q => q * 0.7)]), low = p => [p[0], 0, p[2]];
const wheel = (p, n, r, a, out) => { for (let i = 0; i < n; i++) { const t = i / n * 6.28; dust([p[0] + Math.cos(t) * r, 0, p[2] + Math.sin(t) * r], a, [Math.cos(t) * out, 0, Math.sin(t) * out]); } };
const from = (p, r) => { const a = rnd(0, 6.28), q = rnd(-1, 1), k = Math.sqrt(1 - q * q) * r; return V.add(p, [Math.cos(a) * k, q * r, Math.sin(a) * k]); };
function hit(at, arg) { const c = CLIPS[S.nome]; if (!S.foe || !S.boneco || !c.alvo || S.foe.hit) return; const d = V.norm(c.empurra || [c.alvo[0], 0, c.alvo[1]]); S.foe.v = [d[0] * 185 * arg, 150 * arg * (c.alto || 1), d[2] * 185 * arg]; S.foe.hit = true; S.ergue = 0; }
function happen(e, B) {
  const [, kind, arg, x] = e, quake = v => S.shake = Math.max(S.shake, v), flash = (p, v) => S.flash = [p[0], Math.max(12, p[1]), p[2], v], o = B.root.t, p = Rig.onde(kind, B, arg, x), k = typeof arg === 'number' ? arg : 1, R = Rig.raio || 20;
  if (kind === 'passo') { dust(p, 0.55 * k); print(p[0], p[2], 11, 0.5); quake(1.9 * k); }
  if (kind === 'pisa') { dust(p, 2.0 * k); wheel(p, 12, 16, 0.35, 90); print(p[0], p[2], 21, 1); ring(p[0], p[2], 1.3, 190, 1.0); quake(7 * k); flash(p, 0.6); }
  if (kind === 'pedra' && Rig.astro) { for (let i = 0; i < 9 * k; i++) put({ p: from(B.fogo, R), v: [rnd(-16, 16), rnd(-10, 20), rnd(-16, 16)], g: 330, d: 0.995, s: rnd(0.9, 2.8), life: rnd(0.9, 1.5), a: 1, c: any(TM.pedra) }); quake(1.0 * k); }
  if (kind === 'corrente') { sparks(from(B.fogo, R), 7 * k, 50); quake(0.7 * k); }
  if (B.head && (kind === 'geme' || kind === 'suspira')) { for (let i = 0; i < 7 * k; i++) put({ p: p.slice(), v: V.add(M.rv(B.head.r, [rnd(-7, 7), rnd(-12, 2), rnd(20, 44)]), [0, 0, 0]), g: -6, d: 0.96, s: rnd(4, 8), life: rnd(0.7, 1.4), a: 0.09, soft: true, c: [0.6, 0.62, 0.70] }); if (kind === 'geme') quake(1.3 * k); }
  if (kind === 'brado') { wheel(o, 26, 46, 0.3, 90); ring(o[0], o[2], 0.8 * k, 210, 1.0); quake(4 * k); }
  if (kind === 'brilho') { sparks(B.fogo, 24 * k, 130); flash(B.fogo, 1.0 * k); }
  if (kind === 'baque') { const q = kind === 'baque' && S.nome === 'martelo' ? low(M.at(B.haR, Rig.piv.haR)) : low(o); dust(q, 1.4 * k); wheel(q, 18, 26, 0.35, 120); ring(q[0], q[2], 1.3 * k, 230, 1.0); quake(6 * k); print(q[0], q[2], 24, 0.5); }
  if (kind === 'desaba' && Rig.astro) { dust(p, 3.0 * k); wheel(p, 20, 30, 0.5, 130); print(p[0], p[2], 30, 1); ring(p[0], p[2], 1.7 * k, 260, 1.1); quake(9 * k); flash([p[0], 20, p[2]], 1.5 * k); sparks([p[0], 6, p[2]], 34, 190); }
  if (kind === 'pousa') { dust(p, 0.9); wheel(p, 14, 26, 0.2, 40); print(p[0], p[2], 28, 0.8); quake(2.2); }
  if (kind === 'rola' && !Rig.astro) { const q = S.P && S.P.serra > 0.5 ? [B.root.t[0] + S.P.fx, 0, B.root.t[2] + S.P.fz] : low(o); dust(q, 0.8 * k); quake(3 * k); }
  if (kind === 'rola' && Rig.astro) { dust(p, 0.9 * k); print(p[0], p[2], 20, 0.9); quake(3 * k); }
  if (kind === 'lasca') { dust(p, 1.1); print(p[0], p[2], 14, 0.9); sparks([p[0], 3, p[2]], 12, 110); ring(p[0], p[2], 0.6, 110, 0.6); quake(2.6); flash([p[0], 12, p[2]], 0.5); }
  if (kind === 'ergue') { S.ergue = arg; ring(o[0], o[2], 0.9, 160, 1.2); quake(1.5); }
  if (kind === 'punho') { const q = low(p); dust(q, 2.2 * k); print(q[0], q[2], 22, 1); flash(q, 0.9); }
  if (kind === 'zune') quake(1.0 * k);
  if (kind === 'casca') { stones(B.fogo, 34 * k, 190); quake(4 * k); }
  if (kind === 'nova') { for (let i = 0; i < 70 * k; i++) { const q = V.norm([rnd(-1, 1), rnd(-0.6, 1), rnd(-1, 1)]); put({ p: V.add(B.fogo, V.mul(q, 26)), v: V.mul(q, rnd(120, 290)), g: 30, d: 0.975, s: rnd(1, 2.6), life: rnd(0.5, 1.2), a: 1, c: TM.faisca }); } wheel(low(B.fogo), 26, 34, 0.35, 150); ring(B.fogo[0], B.fogo[2], 1.9 * k, 300, 1.1); quake(8 * k); flash(B.fogo, 2.6 * k); }
  if (kind === 'puxa') { S.puxa = 1.1 * k; for (let i = 0; i < 46; i++) { const a = rnd(0, 6.28), r = rnd(80, 230), q = [B.fogo[0] + Math.cos(a) * r, rnd(1, 60), B.fogo[2] + Math.sin(a) * r], to = V.sub(B.fogo, q); put({ p: q, v: V.add(V.mul(to, rnd(0.8, 1.2)), [-Math.sin(a) * 60, 0, Math.cos(a) * 60]), g: 0, d: 1, s: rnd(0.8, 2.2), life: 0.85, a: 0.9, c: i % 3 ? any(TM.pedra) : TM.faisca }); } quake(1.6 * k); flash(B.fogo, 0.5); }
  if (kind === 'treme' || kind === 'engole') { const c = V.add(B.root.t, kind === 'engole' ? [0, 0, 0] : [arg[0], 0, arg[1]]), q = [S.origin[0] + arg[0], 0, S.origin[1] + arg[1]], m = kind === 'engole'; for (let i = 0; i < (m ? 26 : 9); i++) { const a = rnd(0, 6.28), r2 = rnd(4, 44); dust([q[0] + Math.cos(a) * r2, 0, q[2] + Math.sin(a) * r2], m ? 0.8 : 0.3); } ring(q[0], q[2], m ? 1.8 : 0.6, m ? 280 : 90, 1); quake(m ? 9 : 2.5); if (m) flash([q[0], 30, q[2]], 2); }
  if (kind === 'golpe') { const c = CLIPS[S.nome]; let q = B.chest ? M.at(B.chest, [0, 90, 16]) : B.fogo; if (c.alvo) { if (!S.foe || !S.boneco) return; q = [S.foe.at[0], 18 + S.foe.y, S.foe.at[1]]; hit(q, arg); } else stones(q, 30, 130); sparks(q, 16 * k, 150); flash(q, 0.8 * k); S.stop = Math.max(S.stop, x || 0); quake(3.4 * k); }
  if (ARENA) ARENA.ev(kind, arg, x, p);
  if (Rig.faz) Rig.faz(kind, B, arg, x, { S, put, dust, sparks, stones, ring, print, quake, flash, wheel, rnd, low });
}
function start(nome, soft) {
  const c = CLIPS[nome]; if (soft && S.P) { S.was = { ...S.P }; S.w = 0; const z = S.P.z || 0; S.origin = [S.origin[0], S.origin[1] + z]; S.was.z = 0; } else { S.was = null; S.w = 1; S.origin = [0, 0]; S.scroll = c.chao ? -2.35 * c.chao : 0; S.cutNow = true; S.at = [0, TM.alto, 0]; S.parts = []; S.prints = []; }
  if (ARENA && !soft) ARENA.reset(pose(nome, 0)); S.nome = nome; S.t = 0; S.trails = [[], [], []]; S.rings = []; S.stop = 0; S.onda = null; S.fresh = !soft; S.foe = c.alvo ? { at: [S.origin[0] + c.alvo[0], S.origin[1] + c.alvo[1]], y: 0, v: [0, 0, 0], r: 0, hit: false } : null;
  if (S.auto !== false) { S.goal = c.cam; if (!soft) { [S.yaw, S.pitch, S.dist] = c.cam; S.drag = [0, 0, 1]; } } label();
}
function posed(t) { let P = pose(S.nome, t); if (S.was && S.w < 1) P = pisa(S.was, P, ease(0, 1, S.w)); P.x = (P.x || 0) + S.origin[0]; P.z = (P.z || 0) + S.origin[1]; return P; }
function tick(h) { // one step of 1/120 s of his time
  const c = CLIPS[S.nome], t0 = S.t; S.t += h; S.clock += h; if (S.w < 1) S.w = Math.min(1, S.w + h / 0.40);
  let wrapped = false; if (S.t >= c.dur) { if (c.loop) { S.t -= c.dur; wrapped = true; S.pocas = []; } else S.t = c.dur; }
  const P = posed(S.t), B = Rig.solve(P), v = c.chao || 0; S.scroll += v * h; S.P = { ...P, x: P.x - S.origin[0], z: P.z - S.origin[1] }; S.B = B;
  if (S.fresh) { Hang.reset(B); S.fresh = false; }
  Hang.step(B, P, h, [20, 0, -12 - 1.6 * v]); S.hot = false;
  const hb = P.cor === undefined ? 1 : P.cor; S.beat += h * (0.7 + 0.35 * Math.min(hb, 3)); S.cor = hb * (0.9 + 0.13 * Math.sin(S.beat * 6.28) + 0.05 * Math.sin(S.clock * 23));
  Som.falas(c, S.nome, t0, S.t, wrapped);
  for (const e of c.ev) if ((e[0] > t0 && e[0] <= S.t) || (wrapped && e[0] > t0)) { Som.ev(e, S.nome); happen(e, B); }
  const on = [c.rastro, c.rastro2, c.rastro3].findIndex(r => r && S.t > r[0] && S.t < r[1]);
  if (on >= 0) {
    const who = [c.quem, c.quem2, c.quem3][on] || c.quem || 'R'; let a, b; if (who === 'astro') { const C = B.fogo, d = V.sub(C, S.antes || C), L = S.trails[on], up = L.length ? L.up : (L.up = Math.abs(d[1]) > Math.hypot(d[0], d[2])), q = (Rig.raio || 20) * 0.9; [a, b] = up ? [[C[0] - q, C[1], C[2]], [C[0] + q, C[1], C[2]]] : [[C[0], C[1] + q, C[2]], [C[0], Math.max(2, C[1] - q), C[2]]]; } else if (Rig.fio) [a, b] = Rig.fio(who, B); else if (who === 'pe') { a = M.at(B.ftL, [22, 2, 16]); b = M.at(B.shL, Rig.piv.shL); } else { const h = Rig.piv['ha' + who]; a = M.at(B['ha' + who], V.add(h, [0, 8, 2])); b = M.at(B['fo' + who], V.mix(h, Rig.piv['fo' + who], 0.35)); }
    S.trails[on].push({ a, b, age: 0 }); S.hot = who === 'astro';
  } S.antes = B.fogo; for (const L of S.trails) { for (const q of L) q.age += h; while (L.length && L[0].age > 0.18) L.shift(); }
  if (S.ergue > 0) { S.ergue -= h; if (S.foe && S.boneco && !S.foe.hit) { S.foe.y += (52 - S.foe.y) * 2.2 * h; S.foe.r = 22 * Math.sin(S.clock * 2); } for (let i = 0; i < 2; i++) { const a = rnd(0, 6.28), r = rnd(24, 190); put({ p: [B.root.t[0] + Math.cos(a) * r, 1, B.root.t[2] + Math.sin(a) * r], v: [0, rnd(20, 70), 0], g: 0, d: 0.998, s: rnd(0.9, 3.4), life: Math.min(1.4, S.ergue + 0.1), a: 1, c: any(TM.pedra) }); } }
  if (ARENA) ARENA.step(h, S, B, P);
  if (Rig.sempre) Rig.sempre(S, B, P, h, { put, dust, sparks, rnd, any, print, low, stones });
  if (S.nome === 'empurra' && S.t > 1.4 && S.t < 3.2 && Math.random() < 0.5) dust(low(V.add(B.fogo, [rnd(-22, 22), 0, 0])), 0.4, [0, 0, 60]);
  for (const q of S.rings) { q.age += h; q.r += q.speed * h; q.z -= v * h; } S.rings = S.rings.filter(q => q.age < q.life);
  if (P.some > 0.01 && P.some < 0.98) for (let i = 0; i < 4; i++) put({ p: M.at(B.chest || B.olho || B.t2 || B.root, [rnd(-24, 24), rnd(50, 120), rnd(-14, 18)]), v: [rnd(6, 34), rnd(-6, 14), rnd(-20, 4)], g: 26, d: 0.985, s: rnd(0.7, 1.8), life: rnd(0.8, 2.2), a: 1, c: any(TM.pedra) });
  if (Math.random() < 0.07 * Math.min(4, hb)) put({ p: from(B.fogo, (Rig.raio || 12) + 1), v: [rnd(-7, 7), rnd(4, 20), rnd(-7, 7)], g: -4, d: 0.985, s: rnd(0.7, 1.4), life: rnd(0.7, 1.7), a: 1, c: TM.faisca });
  if (S.puxa > 0 && S.foe && S.boneco && !S.foe.hit && Rig.astro) { const f = S.foe; f.at[0] += (B.root.t[0] - f.at[0]) * 0.9 * S.puxa * h; f.at[1] += (B.root.t[2] + 66 - f.at[1]) * 1.5 * S.puxa * h; f.r = 12 * Math.min(1, S.puxa); S.puxa *= Math.pow(0.1, h); }
  for (const q of S.parts) { q.age += h; q.v[1] -= q.g * h; const d = Math.pow(q.d, h * 120); for (let i = 0; i < 3; i++) { q.v[i] *= d; q.p[i] += q.v[i] * h; } q.p[2] -= v * h; if (q.g > 20 && q.p[1] < 0.5) { q.p[1] = 0.5; q.v = [0, 0, 0]; q.g = 21; } } S.parts = S.parts.filter(q => q.age < q.life);
  if (S.foe && S.foe.hit) { const f = S.foe; f.v[1] -= 560 * h; f.at[0] += f.v[0] * h; f.at[1] += f.v[2] * h; f.y += f.v[1] * h; f.r = Math.min(88, f.r + 260 * h); if (f.y < 0) { f.y = 0; if (f.v[1] < -60) { dust([f.at[0], 1, f.at[1]], 0.5); Som.play('baque', 0.3, 1.4); } f.v[1] = 0; f.v[0] *= 0.90; f.v[2] *= 0.90; } }
  S.shake *= Math.pow(0.0016, h * 1.6); S.flash[3] *= Math.pow(0.00002, h);
}
function advance(dt) {
  if (!S.play) return; let left = dt * S.speed; if (S.stop > 0) { const u = Math.min(S.stop, left); S.stop -= u; left -= u; for (const q of S.parts) q.age += u * 0.2; }
  const h = 1 / 120; S.acc = (S.acc || 0) + left; let n = 0; while (S.acc >= h && n < 14) { S.acc -= h; tick(h); n++; if (S.stop > 0) { S.acc = 0; break; } } if (n === 14) S.acc = 0;
  S.veil = Math.max(0, (S.veil || 0) - dt * 2.2); if (S.demo === null && CLIPS[S.nome].chao && S.scroll > 150) { start(S.nome); S.veil = 1; }
  const c = CLIPS[S.nome], over = c.loop ? S.demo !== null && S.t > 4.7 : S.t >= c.dur;
  if (over) { S.rest = (S.rest || 0) + dt * S.speed; if (S.demo !== null) { if (c.loop || S.rest > (S.nome === 'queda' ? 2.5 : 0.12)) { S.rest = 0; S.demo = (S.demo + 1) % DEMO.length; const away = Math.abs(S.scroll + S.origin[1] + (S.P.z || 0)) > 70 || CLIPS[DEMO[S.demo]].longe || c.longe; start(DEMO[S.demo], S.demo !== 0 && !away); if (away || !S.demo) S.veil = 1; } } else if (S.rest > 1.2) { S.rest = 0; start(S.nome); } } else S.rest = 0;
}

// ------------------------------------------------------------------------------------------------ drawing
// Whoever stands between him and the eye fades out whole, never cut in half.
const THINGS = DATA.things.map(q => ({ q, v: 1 })), hides = { o: new Float32Array(HIDES * 4), v: new Float32Array(HIDES) };
function clear(dt, eye) {
  const d = [S.at[0] - eye[0], S.at[2] - eye[2]], D = Math.hypot(d[0], d[1]) || 1, list = [];
  for (const o of THINGS) { const [x, z, r, y, w] = o.q, a = x - eye[0], b = z - S.scroll - eye[2], t = (a * d[0] + b * d[1]) / D, side = Math.abs(a * d[1] - b * d[0]) / D, hide = Math.hypot(a, b) < w + 40 || t > -w && t < D - 90 && side < w + 130 * Math.max(0, t) / D; o.v = S.snap || S.cutNow ? (hide ? 0 : 1) : clamp(o.v + (hide ? -1 : 1) * dt * 3.2, 0, 1); if (o.v < 0.999) list.push(o); }
  S.cutNow = false; list.sort((a, b) => a.v - b.v); hides.o.fill(0); list.slice(0, HIDES).forEach((o, i) => { hides.o.set([o.q[0], o.q[1], o.q[2], o.q[3]], i * 4); hides.v[i] = o.v; });
}
const FLAKES = Array.from({ length: 330 }, () => [Math.random(), Math.random(), Math.random(), rnd(0.6, 1.6)]);
function tomada(L, t) { // the camera of a scene: shots [[t0, from, to, t1]], each [yaw, pitch, dist, x, y, z]
  let q = L[0]; for (const s of L) if (t >= s[0]) q = s; const u = ease(q[0], q[3] || q[0] + 3, t); const r = q[1].map((a, i) => a + ((q[2] || q[1])[i] - a) * u); r.corta = q[4]; return r;
}
function draw(dt) {
  const k = Math.min(2, window.devicePixelRatio || 1), W = Math.round(cv.clientWidth * k), H = Math.round(cv.clientHeight * k); if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
  { const q = CLIPS[S.nome].fala, e = $('fala'); if (q) e.textContent = q[2]; e.style.opacity = q ? ease(q[0], q[0] + 0.25, S.t) * (1 - ease(q[1], q[1] + 0.5, S.t)) : 0; const v = CLIPS[S.nome].barra, w = $('barra'); w.style.opacity = v ? Array.isArray(v[0]) ? 1 : ease(v[0], v[0] + 0.8, S.t) : 0; if (v && Array.isArray(v[0])) { let i = 0; while (i + 1 < v.length && S.t >= v[i + 1][0]) i++; const a = v[i], b = v[i + 1] || a, u = b === a ? 0 : (S.t - a[0]) / (b[0] - a[0]), q = $('barravida').style; $('barranome').textContent = a[2]; q.width = 100 * (a[1] + (b[1] - a[1]) * ease(0, 1, u)) + '%'; q.background = a[3] || ''; } else if (v) { $('barravida').style.background = ''; $('barranome').textContent = v[1]; $('barravida').style.width = 100 * (v[2] || 1) * ease(v[0] + 0.3, v[0] + 1.6, S.t) + '%'; } }
  $('veu').style.opacity = ease(0, 1, S.veil || 0); if (!S.B) tick(1 / 120); const B = S.B, P = S.P; B.alvo = S.foe && S.boneco ? { r: M.rmul(M.ry(Math.atan2(-S.foe.at[0] + B.root.t[0], -S.foe.at[1] + B.root.t[2]) / rad), M.rx(-S.foe.r)), t: [S.foe.at[0], S.foe.y + Math.sin(S.foe.r * rad) * 2, S.foe.at[1]] } : NIL;
  Hang.bones(B, bones); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, texBones); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 3, Rig.count, gl.RGBA, gl.FLOAT, bones);
  const f = 1 - Math.exp(-dt * 5), go = S.goal; if (go) { S.yaw += (((go[0] - S.yaw + 540) % 360) - 180) * f * 0.6; S.pitch += (go[1] - S.pitch) * f * 0.6; S.dist += (go[2] - S.dist) * f * 0.6; }
  const tk = CLIPS[S.nome].tomada, tq = tk && S.goal && S.t >= tk[0][0] && tomada(tk, S.t); if (tq) { [S.yaw, S.pitch, S.dist] = tq; }
  const want = tq ? [tq[3], tq[4], tq[5] + (CLIPS[S.nome].segue ? 0 : 0)] : [B.root.t[0], (CLIPS[S.nome].mira || TM.alto) + 0.45 * Math.max(0, P.y || 0), B.root.t[2] + (CLIPS[S.nome].olha || 10)]; S.at = V.mix(S.at, want, S.snap || tq ? 1 : 1 - Math.exp(-dt * 6));
  const baixo = 0.06 * S.dist; const narrow = Math.max(1, 1.35 * cv.height / cv.width), ya = (S.yaw + S.drag[0]) * rad, pi = clamp(S.pitch + S.drag[1], -4, 80) * rad, D = S.dist * S.drag[2] * narrow, sk = S.shake, T = S.clock * 60; const at = V.add(V.sub(S.at, [0, baixo, 0]), [sk * 0.34 * Math.sin(T * 1.9), sk * 0.42 * Math.sin(T * 2.7 + 1), sk * 0.2 * Math.sin(T * 2.2)]);
  const eye = V.add(at, [Math.sin(ya) * Math.cos(pi) * D, Math.sin(pi) * D, Math.cos(ya) * Math.cos(pi) * D]); eye[1] = Math.max(9, eye[1]); S.eye = eye;
  const VP = X.mul(X.persp(44, cv.width / cv.height, 4, 7000), X.look(eye, at)), SM = X.mul(X.ortho(TM.sombra, 10, 1300), X.look(V.add(S.at, V.mul(LIGHT, 560)), S.at)), prim = 0, cor = [...B.fogo, S.cor * (1 - ease(0, 0.5, P.some || 0)) + 2.6 * (P.pv || 0)];
  const bind = p => { gl.useProgram(p.p); const u = p.u; u.uVP && gl.uniformMatrix4fv(u.uVP, false, VP); u.uSM && gl.uniformMatrix4fv(u.uSM, false, SM); u.uEye && gl.uniform3fv(u.uEye, eye); u.uL && gl.uniform3fv(u.uL, LIGHT); u.uFog && gl.uniform3fv(u.uFog, FOG); u.uFlash && gl.uniform4fv(u.uFlash, S.flash); u.uCor && gl.uniform4fv(u.uCor, cor); u.uPrim && gl.uniform1f(u.uPrim, prim); u.uBones && gl.uniform1i(u.uBones, 0); u.uPal && gl.uniform1i(u.uPal, 1); u.uSh && gl.uniform1i(u.uSh, 2); u.uSome && gl.uniform1f(u.uSome, P.some || 0); u.uMoon && gl.uniform3fv(u.uMoon, MOON); u.uScale && gl.uniform1f(u.uScale, 1); u.uGrao && gl.uniform2f(u.uGrao, DATA.half, DATA.escala || 1); u.uFar && gl.uniform1f(u.uFar, 4200); u.uNear && gl.uniform1f(u.uNear, 26); u.uTime && gl.uniform1f(u.uTime, S.clock); if (ARENA) ARENA.luzes(u); u.uMais && gl.uniform4f(u.uMais, P.ceu || 0, P.runa === undefined ? REST.runa || 0 : P.runa, P.mem || 0, S.clock); return u; };
  clear(dt, eye); if (ARENA) ARENA.antes();
  const th = DATA.towerN[0] * 4, tw = [-th, ARENA ? -DATA.arena.fundo : -32, -th - S.scroll], place = (u, vp) => { gl.uniform1f(u.uScale, 8); gl.uniform4f(u.uStatic, tw[0], tw[1], tw[2], 0); if (u.uOut) { gl.uniform4fv(u.uOut, hides.o); gl.uniform1fv(u.uSeen, hides.v); } gl.bindVertexArray(tower.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, tower.n); };
  gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, null); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, texPal); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, texBones);
  gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.depthMask(true); gl.bindFramebuffer(gl.FRAMEBUFFER, fbo); gl.viewport(0, 0, 2048, 2048); gl.clear(gl.DEPTH_BUFFER_BIT); let u = bind(pShadow); gl.uniformMatrix4fv(u.uVP, false, SM); gl.bindVertexArray(hero.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, hero.n); if (ARENA) ARENA.move(u, true); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, texSh); gl.activeTexture(gl.TEXTURE0); gl.viewport(0, 0, cv.width, cv.height); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  gl.depthMask(false); u = bind(pSky); gl.uniformMatrix4fv(u.uInv, false, X.inv(VP)); gl.bindVertexArray(vaoQuad); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.depthMask(true);
  u = bind(pGround); gl.uniform3fv(u.uAt, [S.at[0], 0, S.at[2]]); gl.uniform1f(u.uScroll, S.scroll); const pr = new Float32Array(PRINTS * 4), rg = new Float32Array(RINGS * 4); S.prints.forEach((q, n) => pr.set([q[0], q[1] - S.scroll, q[2], q[3] * (1 - prim)], n * 4)); S.rings.forEach((q, n) => rg.set([q.x, q.z, q.r, q.amp * Math.pow(1 - q.age / q.life, 1.5)], n * 4)); gl.uniform4fv(u.uPrint, pr); gl.uniform4fv(u.uRing, rg); const pc = new Float32Array(96); (S.pocas || []).slice(-24).forEach((q, n) => pc.set([q.x, q.z - S.scroll, q.r, q.k], n * 4)); gl.uniform4fv(u.uPoca, pc); gl.bindVertexArray(vaoQuad); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  u = bind(pVox); gl.uniform3f(u.uHide, S.at[0], S.at[2], (tq && !tq.corta ? 0 : Math.hypot(eye[0] - S.at[0], eye[2] - S.at[2]))); gl.uniform1f(u.uEyeGlow, P.eye === undefined ? 1 : Math.max(0, P.eye)); if (u.uFenda) gl.uniform3f(u.uFenda, P.fd1 || 0, P.fd2 || 0, P.fd3 || 0); gl.bindVertexArray(hero.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, hero.n); if (ARENA) ARENA.move(u);
  if (outro && B.outro) { const o = outro.o; B.outro(o.a); gl.bindTexture(gl.TEXTURE_2D, o.t); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 3, o.n, gl.RGBA, gl.FLOAT, o.a); gl.uniform2f(u.uGrao, DATA.outro.half, DATA.outro.escala); gl.bindVertexArray(outro.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, outro.n); gl.bindTexture(gl.TEXTURE_2D, texBones); }
  place(u); if (ARENA) ARENA.desenha(bind, eye);
  // what glows and what flies
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); const show = (list, round) => { let n = 0; for (const q of list) { if (n >= 1600) break; dots.a.set([...q.p, q.s, ...q.c, q.a], n++ * 8); } if (!n) return; const v = bind(pDot); gl.uniform1f(v.uH, cv.height / Math.tan(22 * rad) / 2); gl.uniform1f(v.uRound, round); gl.bindVertexArray(dots.vao); gl.bindBuffer(gl.ARRAY_BUFFER, dots.b); gl.bufferSubData(gl.ARRAY_BUFFER, 0, dots.a.subarray(0, n * 8)); gl.drawArrays(gl.POINTS, 0, n); };
  show(S.parts.filter(q => !q.soft).map(q => ({ p: q.p, s: q.s, c: q.c, a: q.a * (1 - q.age / q.life) })), 0);
  const soft = S.parts.filter(q => q.soft).map(q => ({ p: q.p, s: q.s * (1 + 2.2 * q.age / q.life), c: q.c, a: q.a * 1.25 * Math.min(1, q.age * 9) * (1 - q.age / q.life) })), e = Math.max(0, P.eye === undefined ? 1 : P.eye), faded = 1 - ease(0, 0.4, P.some || 0);
  const chaff = FLAKES.slice(0, 150).map(q => { const c = S.clock * q[3], w = (v, n) => ((v % n) + n) % n; return { p: [S.at[0] - 260 + w(q[0] * 520 + c * 17 + 9 * Math.sin(c * 1.3 + q[2] * 9), 520), w(q[1] * 190 + c * 3 + 5 * Math.sin(c * 0.9 + q[0] * 20), 190), S.at[2] - 260 + w(q[2] * 520 - c * 9, 520)], s: 0.9 * q[3], c: TM.flocos, a: 0.20 + 0.2 * Math.sin(c * 4 + q[2] * 40) }; }).filter(q => V.len(V.sub(q.p, eye)) > 60); show(chaff, 0);
  for (const [b, q] of DATA.olhos) soft.push({ p: M.at(B[b], q), s: 7 * (0.7 + 0.3 * e), c: TM.brilho, a: 0.26 * Math.min(e, 2.4) * faded });
  soft.push({ p: B.fogo, s: 2.2 * (Rig.raio || 12) + 9 * Math.min(S.cor, 7), c: TM.brilho, a: (TM.globos ? 0.4 : 1) * Math.min(0.55, 0.03 + 0.055 * S.cor) * Math.min(1, S.cor * 2) * faded });
  for (const q of B.luzes || []) soft.push({ p: q.p, s: q.s, c: q.c || TM.brilho, a: q.a * (q.fixo ? 1 : faded) });
  if (ARENA) ARENA.brilhos(soft);
  if (S.flash[3] > 0.05) soft.push({ p: S.flash.slice(0, 3), s: 60, c: [1.1, 0.72, 0.36], a: Math.min(0.55, S.flash[3] * 0.4) }); show(soft, 1);
  if (ARENA) ARENA.feixes(bind, eye);
  for (const q of B.raios || []) { // a line of light, seen from wherever it is seen
    const d = V.sub(q.b, q.a), s = V.mul(V.norm(V.cross(d, V.sub(eye, V.mix(q.a, q.b, 0.3)))), q.w * (1 + 0.14 * Math.sin(S.clock * 50))), n = 0, pts = [q.a, q.b], v = bind(pTrail), col = q.c || TM.brilho; gl.uniform1f(v.uHot, 1); gl.disable(gl.CULL_FACE); gl.bindVertexArray(strip.vao); gl.bindBuffer(gl.ARRAY_BUFFER, strip.b); gl.uniform3fv(v.uTom, V.mul(col, 2.2 * q.k));
    for (const k of [1, 0.35]) for (const z of [1, -1]) { let m = 0; for (const p of pts) { strip.a.set([...p, 1, 1, ...V.add(p, V.mul(s, k * z)), 1, 0], m); m += 10; } gl.bufferSubData(gl.ARRAY_BUFFER, 0, strip.a.subarray(0, m)); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); } gl.uniform3fv(v.uTom, V.mul(TM.brilho, 1.5));
  }
  for (const L of S.trails) if (L.length > 1) { let n = 0; for (const r of L) { const a = 1 - r.age / 0.18; strip.a.set([...r.a, a, 1, ...r.b, a, 0.05], n); n += 10; if (n >= 4490) break; } { const v = bind(pTrail); gl.uniform1f(v.uHot, S.hot ? 1 : 0); gl.uniform3fv(v.uTom, V.mul(TM.brilho, 1.5)); } gl.disable(gl.CULL_FACE); gl.bindVertexArray(strip.vao); gl.bindBuffer(gl.ARRAY_BUFFER, strip.b); gl.bufferSubData(gl.ARRAY_BUFFER, 0, strip.a.subarray(0, n)); gl.drawArrays(gl.TRIANGLE_STRIP, 0, n / 5); }
  gl.depthMask(true); gl.disable(gl.BLEND); gl.bindVertexArray(null);
}

// ------------------------------------------------------------------------------------------------ the page
const $ = i => document.getElementById(i), fmt = v => v.toFixed(1).replace('.', ',');
function label() { const c = CLIPS[S.nome]; $('nome').textContent = c.nome; $('texto').textContent = c.texto; $('aviso').textContent = (c.pesado ? 'Golpe pesado, derruba. ' : '') + (c.aviso ? 'Aviso antes do golpe: ' + fmt(c.aviso) + ' s' : c.aberto ? 'Ao alcance por ' + fmt(c.aberto[1] - c.aberto[0]) + ' s' : ''); for (const b of document.querySelectorAll('[data-g]')) b.setAttribute('aria-pressed', String(b.dataset.g === S.nome)); $('demo').setAttribute('aria-pressed', String(S.demo !== null)); $('tempo').max = c.dur; }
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
if (location.hash === '#foto') { parado = true; start(DEMO[0]); tick(1 / 120); } else { S.demo = 0; start(DEMO[0]); requestAnimationFrame(frame); }
