// First body of Vareth: the knight. Noble, exact, in no hurry. What he does with a sword longer than himself, until what he carries begins to show (fd1 fd2 fd3 = the cracks, queb = the shoulder that breaks).
'use strict';
const REST = { eye: 1, cor: 1.1, gL: 1, gR: 1, pw: 1, px: -7, py: 43, pz: 15, rumo: 12, el: 50, ro: 0, by: -2.5, bry: -10, cy: -8, hy: 16, fLz: 7, fLx: 1, fLg: 6, fRz: -7, fRx: -1.5, fRg: -32, tx: 2, cx: 3, hx: 1, eC: 0.30, aC: 0.30, eX: -1, aX: -1, eZ: -0.2, aZ: -0.2, eF: 8, aF: 8 };
const VOLTAS = ['gi', 'rumo'];
const W = (x, y, z, rumo, el, ro) => ({ px: x, py: y, pz: z, rumo, el, ro: ro || 0 });                                      // where the sword is
const Ee = (x, y, z) => ({ ex: x - 18, ey: y - 35.5, ez: z - 2, ew: 1 }), Dd = (x, y, z) => ({ ax: x + 18, ay: y - 35.5, az: z - 2, aw: 1 });      // his left wrist, his right one: from under his feet
const LADO = { gL: 0, ...W(-17, 39, 13, -24, -26.5, 0), ...Ee(18, 36, 3), by: -0.8, bry: -4, cy: -2, hy: 5, fLz: 2, fRz: -3, tx: 0, cx: 0 };                   // at rest: one hand, the point on the floor beside him
const OMBRO = { gL: 0, ...W(-16, 47, 13, 0, 121, 0), ...Ee(19, 36, 3), bry: 0, cy: 0, hy: 0, fLz: 0, fRz: 0, fRg: -8, fLg: 5, fRx: 0, fLx: 0 };                // the blade lying on his shoulder
const ARRASTA = { gL: 0, ...W(-20, 34, -3, -166, -22, 0), ...Ee(18, 36, 4), bry: 0, cy: -5, hy: 4, fLz: 0, fRz: 0, fRg: -8, fLg: 5, fRx: 0, fLx: 0 };            // dragged behind him
const idle = (P, t, a) => { P.ar = t; add(P, 'cx', 1.1 * a * Math.sin(t * 1.7)); add(P, 'hx', -1.0 * a * Math.sin(t * 1.7 - 0.5)); add(P, 'by', -0.45 * a * Math.sin(t * 1.7 + 0.4)); add(P, 'py', 0.5 * a * Math.sin(t * 1.7 - 0.3)); add(P, 'cz', 0.5 * a * Math.sin(t * 0.85)); };
const PASSO = { T: 1.24, duty: 0.62, L: 27, h: 5.5 }, CORRIDA = { T: 0.60, duty: 0.44, L: 38, h: 10 }, MARCHA = { T: 1.06, duty: 0.60, L: 31, h: 6 };
function anda(P, g, ph, k, peso) { // two feet: one carries everything while the other goes
  const go = (o, f) => { const q = ((ph - o) % 1 + 1) % 1; let z, y = 0, p = 0; if (q < g.duty) { const u = q / g.duty; z = g.L * (0.5 - u); p = -14 * (1 - ease(0, 0.16, u)) + 30 * ease(0.70, 1, u); } else { const u = (q - g.duty) / (1 - g.duty); z = g.L * (ease(0, 1, u) - 0.5); y = g.h * Math.sin(Math.PI * Math.pow(u, 0.85)); p = 30 * (1 - ease(0, 0.45, u)) - 14 * ease(0.55, 1, u); } add(P, f + 'z', k * (z + 1)); add(P, f + 'y', k * y); add(P, f + 'p', k * p); };
  go(0, 'fL'); go(0.5, 'fR'); const c = (n, a) => Math.cos(n * Math.PI * (ph - a)), m = peso || 1;
  add(P, 'by', k * (-1.6 - 1.25 * m * c(4, 0.07))); add(P, 'bx', k * 2.0 * m * c(2, 0.30)); add(P, 'brz', k * -2.0 * m * c(2, 0.30)); add(P, 'bry', k * 7 * c(2, 0.02)); add(P, 'cy', k * -11 * c(2, 0.04)); add(P, 'cz', k * 2.0 * m * c(2, 0.36)); add(P, 'cx', k * 1.8 * m * c(4, 0.16)); add(P, 'hx', k * -1.5 * m * c(4, 0.24)); add(P, 'hy', k * 4 * c(2, 0.04));
}
const passos = (g, n, a) => Array.from({ length: n }, (_, i) => [[(i + 0.02) * g.T, 'passo', a, 'L'], [(i + 0.52) * g.T, 'passo', a, 'R']]).flat();
const vai = u => { const a = 0.22; u = clamp(u, 0, 1); return (u < a ? u * u / (2 * a) : u < 1 - a ? u - a / 2 : 1 - a - (1 - u) * (1 - u) / (2 * a)) / (1 - a); };      // gathers speed, goes, brakes
function volta(P, deg, T, t) { // he turns on one foot, then on the other: the one that carries him does not slide
  const u1 = ease(T[0], T[1], t), u2 = ease(T[1], T[2], t), a = deg / 2, pe = k => [Rig.piv['ft' + k][0] + (P['f' + k + 'x'] || 0), 0, Rig.piv['ft' + k][2] + (P['f' + k + 'z'] || 0)], pR = pe('R'), pL = pe('L'); P.gi = a * (u1 + u2);
  let c = V.sub(pR, M.rv(M.ry(a * u1), pR)); if (u2 > 0) { const foot = V.add(c, M.rv(M.ry(a), pL)); c = V.sub(foot, M.rv(M.ry(a * (1 + u2)), pL)); } P.x = (P.x || 0) + c[0]; P.z = (P.z || 0) + c[2]; add(P, 'fLy', 6 * Math.sin(Math.PI * u1) * (u1 < 1 ? 1 : 0)); add(P, 'fRy', 6 * Math.sin(Math.PI * u2) * (u2 < 1 ? 1 : 0));
}
const DIST = g => g.L / g.duty, treme = (P, a) => { add(P, 'bx', 0.5 * a); add(P, 'cz', 0.8 * a); add(P, 'hz', 0.9 * a); };

const CLIPS = {
  vigilia: {
    nome: 'O Primeiro Forjado', texto: 'Ele espera com a ponta no chão, como quem já ganhou e não tem para quem contar.', dur: 7.4, loop: true, cam: [30, 3, 168],
    c: poses(7.4, [[0, { ...LADO, hx: 3 }], [2.6, { ...LADO, hx: 2, hy: 6 }], [3.5, { ...LADO, hy: -16, hx: -3, eye: 1.5 }], [4.9, { ...LADO, hy: -18, hx: -2, eye: 1.5 }], [5.9, { ...LADO, hy: 8, hx: 4 }], [7.4, { ...LADO, hx: 3 }]], true),
    f: (t, P) => { const w = 2 * Math.PI / 7.4; P.ar = t; add(P, 'cx', 1.2 * Math.sin(w * 2 * t)); add(P, 'by', -0.5 * Math.sin(w * 2 * t + 0.4)); add(P, 'ey', 0.8 * Math.sin(w * 2 * t - 0.4)); add(P, 'cz', 0.6 * Math.sin(w * t)); }, ev: [[4.0, 'suspira', 0.5]]
  },
  passo: {
    nome: 'Passo', texto: 'Devagar, a lâmina no ombro. Cada passo é dado até o fim.', dur: PASSO.T * 4, loop: true, chao: DIST(PASSO) / PASSO.T, cam: [42, 4, 172],
    c: poses(PASSO.T * 4, [[0, { ...OMBRO, tx: 2, cx: 2 }]], true), f: (t, P) => { const ph = t / PASSO.T; P.ar = t; anda(P, PASSO, ph, 1); const w = Math.cos(2 * Math.PI * (ph - 0.02)); add(P, 'ez', 9 * w); add(P, 'ey', 2 - 1.5 * w); add(P, 'py', -0.6 * Math.cos(4 * Math.PI * (ph - 0.12))); add(P, 'el', 1.5 * Math.cos(4 * Math.PI * (ph - 0.2))); }, ev: passos(PASSO, 4, 1)
  },
  marcha: {
    nome: 'Marcha do Conquistador', texto: 'Três cortes. Ele não para de andar para dar nenhum deles.', dur: 4.3, aviso: 0.62, lugar: 'frente', cam: [-46, 7, 210], alvo: [4, 74], empurra: [0.7, 0, 0.5], olha: 20,
    c: poses(4.3, [
      [0.30, { ...W(-15, 56, 4, -60, 62, 20), cy: -26, bry: -14, hy: 30, eye: 1.8 }], [0.58, { ...W(-17, 62, -3, -112, 44, 38), cy: -38, tx: 0, cx: -2, hy: 38 }], [0.64, { ...W(-16, 62, 0, -104, 40, 44), cy: -36 }],
      [0.76, { ...W(4, 44, 27, 22, -8, 52), cy: 10, bry: 0, tx: 9, cx: 9, hy: -2 }], [0.86, { ...W(14, 39, 18, 96, -14, 56), cy: 30, bry: 10, tx: 9, cx: 8, hy: -22 }], [1.05, { ...W(16, 40, 10, 128, -8, 60), cy: 38, bry: 12, hy: -28 }],
      [1.42, { ...W(15, 50, 6, 138, 14, 92), cy: 40, bry: 12, tx: 4, cx: 3, hy: -32 }], [1.50, { ...W(14, 50, 9, 132, 12, 92), cy: 37 }], [1.62, { ...W(-2, 50, 28, 0, 3, 90), cy: -4, bry: 0, tx: 7, cx: 6, hy: 0 }], [1.72, { ...W(-16, 50, 17, -92, 5, 88), cy: -32, bry: -12, hy: 26 }], [1.92, { ...W(-17, 52, 8, -126, 14, 84), cy: -38, hy: 32 }],
      [2.40, { ...W(-9, 78, 11, -40, 118, 6), cy: -14, bry: -4, tx: -7, cx: -10, hy: 14, hx: 2, by: -1 }], [2.60, { ...W(-9, 80, 9, -20, 134, 0), cy: -8, tx: -9, cx: -12 }], [2.66, { ...W(-8, 80, 12, -12, 128, 0) }],
      [2.79, { ...W(0, 40, 31, 2, -6, 0), cy: 2, tx: 18, cx: 15, hy: 0, hx: -14, by: -7 }], [2.86, { ...W(1, 31, 31, 3, -19, 0), tx: 20, cx: 17, by: -9 }], [3.15, { ...W(1, 31, 31, 3, -19, 0), tx: 19, cx: 16, by: -8 }], [3.8, { ...W(-4, 41, 18, 10, 30, 0), tx: 5, cx: 5, hx: 0 }]]),
    f: (t, P) => { P.ar = t; const D = DIST(MARCHA), z = P.z = 2.6 * D * vai((t - 0.05) / 2.95), w = ease(0, 0.3, t) * (1 - ease(2.8, 3.1, t)); for (const q of ['fLz', 'fRz', 'fLx', 'fRx']) P[q] = (P[q] || 0) * (1 - 0.8 * w); anda(P, MARCHA, z / D, w); idle(P, t, 0.3); },
    ev: [[0.45, 'passo', 1.1, 'R'], [0.66, 'zune', 1], [0.78, 'golpe', 0.9, 0.05], [0.95, 'passo', 1.2, 'L'], [1.42, 'passo', 1.2, 'R'], [1.52, 'zune', 1], [1.63, 'golpe', 0.9, 0.05], [1.95, 'passo', 1.2, 'L'], [2.45, 'passo', 1.3, 'R'], [2.68, 'zune', 1.2], [2.85, 'crava', 1.2], [2.855, 'golpe', 1.1, 0.09], [3.0, 'passo', 1.2, 'L']], rastro: [0.64, 0.92], rastro2: [1.50, 1.80], rastro3: [2.66, 2.88]
  },
  execucao: {
    nome: 'Execução Imperial', texto: 'A lâmina sobe inteira, e espera. É a espera que mata, o resto é só peso.', dur: 3.9, aviso: 1.25, lugar: 'frente', cam: [-62, 5, 205], alvo: [0, 92], empurra: [0, 0, 1], alto: 1.5, pesado: 1, olha: 25,
    c: poses(3.9, [[0.35, { ...W(-9, 52, 15, 0, 70, 0), bry: -14, cy: -14, fLz: 4, by: -4, hy: 22, eye: 1.8 }], [0.85, { ...W(-9, 80, 11, 0, 112, 0), tx: -6, cx: -9, by: 0, bz: -4, cy: -6, hx: 4, hy: 10, fLz: 10, fLp: -16 }], [1.16, { ...W(-9, 83, 8, 0, 136, 0), tx: -9, cx: -13, by: 0.5, bz: -6, hx: 8, eye: 3, cor: 2 }], [1.25, { ...W(-9, 83, 9, 0, 133, 0), fLz: 12, fLy: 7, fLp: -10 }],
      [1.37, { ...W(-2, 46, 32, 0, 6, 0), tx: 20, cx: 16, bz: 8, by: -9, hx: -16, cy: 2, bry: -4, hy: 2, fLz: 27, fLy: 0, fLp: 0 }], [1.43, { ...W(0, 28, 33, 0, -19.5, 0), jL: 30, tx: 26, cx: 20, bz: 11, by: -14, hx: -22, fLz: 27, fRp: 24, fRz: -12 }], [1.56, { ...W(0, 29, 33, 0, -18.5, 0), by: -13 }], [2.35, { ...W(0, 28, 33, 0, -19.5, 0), jL: 30, tx: 24, cx: 19, bz: 10, by: -13, hx: -18, fLz: 27, fRp: 24, fRz: -12 }],
      [2.75, { ...W(-3, 35, 28, 2, -8, 0), tx: 12, cx: 10, bz: 6, by: -7, hx: -6, fRp: 8 }], [3.3, { ...W(-7, 42, 17, 10, 42, 0), fLz: 14, bz: 2, tx: 3, cx: 4 }]]),
    f: (t, P) => { idle(P, t, 0.3); treme(P, shake(t, 0.95, 1.26, 36)); treme(P, 0.8 * shake(t, 2.38, 2.7, 34)); }, ev: [[0.5, 'suspira', 0.8], [1.27, 'zune', 1.5], [1.38, 'passo', 1.4, 'L'], [1.43, 'racha', 1.6], [1.435, 'golpe', 1.4, 0.15], [2.55, 'risca', 0.8]], rastro: [1.26, 1.45]
  },
  retaliacao: {
    nome: 'Retaliação', texto: 'Ele para, e deixa você bater. Quem bate duas vezes recebe as duas de volta.', dur: 4.2, aviso: 1.6, lugar: 'perto', cam: [-38, 5, 180], alvo: [0, 60], empurra: [-0.5, 0, 0.9], pesado: 1,
    c: poses(4.2, [[0.45, { ...W(-2, 47, 20, 78, 52, 90), by: -7, tx: 3, cx: 2, bry: 4, cy: 8, hy: -4, hx: 6, fLz: 9, fRz: -9, eye: 2.2, hL: 0 }], [1.55, { ...W(-2, 48, 20, 78, 54, 90), by: -7.5, hx: 7, eye: 2.8 }],
      [1.62, { ...W(-4, 49, 15, 84, 60, 90), by: -8, bz: -4, tx: -2, cx: -2, hx: 4 }], [1.95, { ...W(-2, 48, 20, 78, 54, 90), by: -7.5, bz: 0 }], [2.02, { ...W(-5, 50, 14, 86, 62, 90), by: -8, bz: -5, tx: -3, cx: -3 }],
      [2.28, { ...W(-16, 53, 2, -128, 22, 88), cy: -40, bry: -24, ty: -8, hy: 46, by: -8, bz: -3, tx: 4, cx: 4, eye: 3.4, cor: 2.4 }], [2.36, { ...W(-16, 53, 5, -120, 18, 89), fLz: 12, fLy: 4 }],
      [2.47, { ...W(0, 48, 32, 2, 0, 90), cy: 6, bry: 2, ty: 2, hy: -2, bz: 10, by: -10, tx: 9, cx: 7, fLz: 25, fLy: 0 }], [2.56, { ...W(17, 47, 18, 98, 2, 90), cy: 36, bry: 16, ty: 8, hy: -30 }], [2.82, { ...W(18, 48, 8, 134, 8, 90), cy: 44, bry: 18, hy: -36, bz: 11, by: -9, fLz: 25 }], [3.3, { ...W(10, 45, 17, 74, 34, 60), cy: 18, bry: 4, hy: -10, bz: 7, by: -5, fLz: 18 }], [3.8, { ...W(-5, 43, 16, 16, 48, 6), bz: 2 }]]),
    f: (t, P) => { idle(P, t, 0.35); }, ev: [[1.56, 'apara', 1], [1.96, 'apara', 1.2], [2.3, 'brilho', 0.6], [2.38, 'zune', 1.4], [2.46, 'passo', 1.3, 'L'], [2.475, 'golpe', 1.4, 0.13]], rastro: [2.36, 2.66]
  },
  ombro: {
    nome: 'Ombro de Ferro', texto: 'Ele abaixa a cabeça atrás da ombreira e corre. Não desvia de parede, por que desviaria de você?', dur: 3.5, aviso: 0.72, lugar: 'longe', cam: [-60, 6, 250], alvo: [-5, 196], empurra: [-0.15, 0, 1], alto: 1.5, pesado: 1, olha: 70,
    c: poses(3.5, [[0.35, { gL: 0, ...W(-20, 38, -6, -150, -14, 0), ...Ee(16, 44, 12), by: -8, bz: -6, tx: 8, cx: 8, cy: 14, bry: 8, hy: -14, eye: 2 }], [0.66, { ...W(-21, 38, -12, -154, -10, 0), ...Ee(12, 50, 21), by: -12, bz: -9, tx: 14, cx: 12, cy: 34, bry: 18, hy: -40, hx: 8, fRp: 16 }], [0.80, { bz: 2, by: -8, tx: 18, cx: 12, cy: 40, bry: 20, hy: -48 }],
      [1.52, { gL: 0, ...W(-21, 40, -14, -158, -8, 0), ...Ee(10, 50, 22), bz: 3, by: -8, tx: 19, cx: 12, cy: 42, bry: 22, hy: -52, hx: 8 }], [1.60, { bz: 9, by: -6, tx: 22, cx: 10, cy: 48, bry: 26, cz: -8 }], [1.86, { bz: 8, by: -13, tx: 12, cx: 8, cy: 26, bry: 12, hy: -28, ...W(-22, 36, -4, -142, -16, 0), ...Ee(22, 40, 6), fLz: 22, fRz: -16, fRp: 10 }], [2.3, { by: -8, bz: 4, tx: 6, cx: 6, cy: 0, bry: -4, hy: 4, fLz: 14, fRz: -10 }], [2.75, { gL: 0, ...W(-15, 40, 6, -70, -4, 0), ...Ee(8, 42, 14) }], [3.05, { gL: 1 }]]),
    f: (t, P) => { P.ar = t; const D = DIST(CORRIDA), z = P.z = 156 * vai((t - 0.66) / 1.06), w = ease(0.62, 0.76, t) * (1 - ease(1.60, 1.78, t)); if (w > 0) { for (const q of ['fLz', 'fRz', 'fRx', 'fLx']) P[q] = (P[q] || 0) * (1 - w); anda(P, CORRIDA, z / D + 0.5, w, 0.8); } idle(P, t, 0.3); },
    ev: [[0.5, 'risca', 0.6], [0.72, 'passo', 1.2, 'R'], [0.95, 'passo', 1.3, 'L'], [1.13, 'passo', 1.3, 'R'], [1.32, 'passo', 1.4, 'L'], [1.5, 'passo', 1.4, 'R'], [1.57, 'golpe', 1.6, 0.13], [1.8, 'pisa', 0.7, 'L'], [1.95, 'risca', 0.8]]
  },
  ascendente: {
    nome: 'Corte Ascendente', texto: 'A espada vem arrastando atrás dele. Quando o barulho para, ela já está subindo.', dur: 3.6, aviso: 1.1, lugar: 'longe', cam: [56, 5, 225], alvo: [0, 128], empurra: [0, 0, 0.35], alto: 2.3, pesado: 1, olha: 50,
    c: poses(3.6, [[0.40, { ...W(-19, 33, -4, -160, -20, 20), gL: 0, ...Ee(12, 40, 14), by: -6, tx: 9, cx: 8, cy: -24, bry: -14, hy: 32, eye: 2 }], [1.02, { ...W(-19, 33, -4, -164, -20, 40), gL: 0, ...Ee(4, 42, 18), by: -8, tx: 13, cx: 11, cy: -30, bry: -16, hy: 40 }], [1.10, { ...W(-18, 32, 1, -140, -19, 50), gL: 0.5, by: -12 }],
      [1.20, { ...W(-6, 32, 26, -50, -16, 46), gL: 1, by: -14, tx: 14, cx: 10, cy: -6, bry: -4, hy: 10, fLz: 16 }], [1.28, { ...W(2, 44, 32, -4, 14, 16), by: -6, tx: 4, cx: 0, cy: 8, bry: 4, hy: -2 }], [1.38, { ...W(7, 72, 21, 14, 78, 4), by: 1, tx: -8, cx: -12, cy: 16, bry: 8, hx: -6, fRp: 24 }], [1.56, { ...W(8, 80, 11, 20, 112, 2), by: 2, tx: -11, cx: -15, cy: 20, fRp: 30 }], [1.9, { ...W(8, 79, 12, 18, 106, 2), by: 0, tx: -8, cx: -12, cy: 18 }], [2.5, { ...W(-1, 58, 18, 6, 72, 0), tx: 0, cx: 0, cy: 2, fRp: 0 }], [3.1, { ...W(-7, 43, 15, 12, 50, 0) }]]),
    f: (t, P) => { P.ar = t; const D = DIST(MARCHA), z = P.z = 78 * vai((t - 0.25) / 1.0), w = ease(0.22, 0.4, t) * (1 - ease(1.1, 1.26, t)); if (w > 0) { for (const q of ['fLz', 'fRz', 'fRx', 'fLx']) P[q] = (P[q] || 0) * (1 - w); anda(P, MARCHA, z / D, w); } idle(P, t, 0.3); },
    ev: [[0.35, 'risca', 0.8], [0.62, 'passo', 1.2, 'R'], [0.9, 'passo', 1.2, 'L'], [1.12, 'zune', 1.3], [1.2, 'racha', 0.6], [1.27, 'golpe', 1.3, 0.10], [2.9, 'passo', 0.7, 'R']], rastro: [1.08, 1.5]
  },
  duelista: {
    nome: 'Passo do Duelista', texto: 'Você acertou o lugar onde ele estava.', dur: 2.9, aviso: 0.50, lugar: 'frente', cam: [-20, 7, 205], alvo: [-26, 78], empurra: [-0.9, 0, 0.5],
    c: poses(2.9, [[0.22, { by: -9, bx: -3, tx: 5, cx: 4, brz: -5, ...W(-10, 42, 12, 24, 58, 0), eye: 2.2 }], [0.34, { by: -6, bx: 5, brz: 6, cz: -6, tx: 3, ...W(-13, 48, 6, -20, 70, 20), fLy: 5, fLx: 12 }], [0.50, { by: -11, bx: 2, brz: 2, cz: -2, fLx: 9, fLy: 0, fRx: 4, ...W(-16, 56, -2, -98, 40, 60), cy: -36, bry: -22, hy: 46 }], [0.60, { ...W(-16, 57, 0, -100, 36, 66), cy: -38, fRx: -3 }],
      [0.71, { ...W(-2, 48, 30, -10, -2, 72), cy: 0, bry: -4, hy: 0, tx: 12, cx: 10, by: -12, fLx: 6, fLz: 16 }], [0.80, { ...W(15, 42, 20, 84, -10, 74), cy: 30, bry: 12, hy: -26 }], [1.02, { ...W(17, 43, 9, 124, -4, 74), cy: 40, bry: 14, hy: -34 }],
      [1.20, { ...W(16, 48, 8, 128, 6, 98), cy: 42 }], [1.34, { ...W(0, 53, 31, 6, 2, 96), cy: 4, bry: 0, hy: 0, tx: 8, cx: 6, by: -7 }], [1.44, { ...W(-15, 54, 17, -84, 4, 92), cy: -30, bry: -12, hy: 26 }], [1.68, { ...W(-16, 55, 8, -116, 12, 86), cy: -36, hy: 30, by: -4 }], [2.3, { ...W(-8, 45, 15, -8, 46, 10), cy: -10, by: -3, fLx: 1, fLz: 8 }]]),
    f: (t, P) => { P.ar = t; P.x = 46 * ease(0.20, 0.52, t); P.z = -6 * ease(0.2, 0.5, t) + 22 * ease(0.55, 0.78, t); add(P, 'y', 3.4 * Math.sin(Math.PI * clamp((t - 0.24) / 0.26, 0, 1))); idle(P, t, 0.3); },
    ev: [[0.24, 'zune', 0.7], [0.51, 'pisa', 0.6, 'R'], [0.62, 'zune', 1.1], [0.72, 'golpe', 1, 0.06], [0.78, 'passo', 1.1, 'L'], [1.24, 'zune', 1], [1.35, 'golpe', 1, 0.06]], rastro: [0.58, 0.88], rastro2: [1.22, 1.52]
  },
  ruina: {
    nome: 'Ruína dos Reis', texto: 'Cinco blocos de aço não deviam sair do chão.', dur: 4.5, aviso: 1.45, lugar: 'longe', cam: [-58, 3, 270], alvo: [0, 196], empurra: [0, 0, 1], alto: 1.7, pesado: 1, olha: 75,
    c: poses(4.5, [[0.40, { ...W(-18, 36, 2, -140, -16, 0), by: -13, bz: -3, tx: 17, cx: 14, hx: -18, cy: -12, bry: -6, hy: 14, eye: 2.4 }], [0.72, { ...W(-19, 34, -2, -150, -18, 0), by: -16, tx: 20, cx: 16, hx: -24, fLp: 8, fRp: 8 }], [0.84, { by: 0, tx: 0, cx: -6, fLp: 46, fRp: 46, ...W(-12, 66, 10, -60, 80, 0) }], [1.05, { ...W(-9, 83, 9, -6, 132, 0), by: 0, tx: -10, cx: -15, hx: 4, fLy: 10, fLz: 12, fLp: 20, fRy: 15, fRz: -14, fRp: 44, cor: 2.2, eye: 3 }], [1.38, { ...W(-9, 84, 7, 0, 142, 0), tx: -12, cx: -17, hx: 10, fLy: 12, fLz: 14, fRy: 16, fRz: -12, fRp: 36 }], [1.45, { ...W(-9, 84, 9, 0, 134, 0) }],
      [1.58, { ...W(0, 30, 33, 0, -18, 0), jL: 34, by: -17, bz: 8, tx: 24, cx: 19, hx: -24, fLy: 0, fLz: 22, fLp: 0, fRy: 0, fRz: -14, fRp: 30, cy: 0, bry: 0, hy: 0 }], [1.72, { ...W(0, 29, 33, 0, -18, 0), by: -18 }], [2.6, { ...W(0, 28, 33, 0, -19.5, 0), jL: 34, by: -17, bz: 8, tx: 23, cx: 18, hx: -18, fLz: 22, fRz: -14, fRp: 30 }], [3.1, { ...W(-3, 35, 28, 2, -8, 0), by: -9, bz: 5, tx: 12, cx: 10, hx: -6, fRp: 8 }], [3.8, { ...W(-7, 42, 16, 10, 44, 0), fLz: 12, bz: 2 }]]),
    f: (t, P) => { P.ar = t; const u = clamp((t - 0.80) / 0.76, 0, 1); P.y = 62 * 4 * u * (1 - u) * (u < 0.5 ? 1 : 1); P.z = 104 * (u < 1 ? u : 1); idle(P, t, 0.2); treme(P, 0.8 * shake(t, 2.62, 3.0, 34)); },
    ev: [[0.5, 'suspira', 1], [0.80, 'pisa', 0.8, 'L'], [0.82, 'zune', 0.9], [1.46, 'zune', 1.6], [1.565, 'racha', 2.1], [1.57, 'pisa', 1.2, 'L'], [1.575, 'golpe', 1.6, 0.17], [2.9, 'risca', 0.8]], rastro: [1.44, 1.60]
  },
  sentenca: {
    nome: 'Sentença', texto: 'Ficar atrás dele é uma resposta que ele já ouviu.', dur: 3.6, aviso: 0.55, lugar: 'costas', cam: [128, 7, 205], alvo: [-8, -66], empurra: [-0.6, 0, -0.8], pesado: 1, olha: -20,
    c: poses(3.6, [[0.20, { hy: -62, cy: -10, eye: 2.4 }], [0.50, { ...W(-19, 46, 14, 176, -4, 0), gL: 0, ...Ee(12, 44, 15), cy: 6, tx: -2, hy: -74, by: -5 }], [0.56, { ...W(-19, 46, 15, 176, -4, 0) }], [0.66, { ...W(-20, 44, -13, 180, -5, 0), cy: -26, bry: -16, tx: -8, cx: -5, by: -9, bz: -8, hy: -70 }], [0.92, { ...W(-20, 44, -11, 180, -5, 0), cy: -25 }],
      [1.18, { gL: 1, ...W(-15, 47, 6, 242, 4, 88), cy: -30, bry: -14, tx: 4, cx: 4, hy: -40, bz: 0, by: -10 }], [1.50, { ...W(-15, 46, 10, 256, 0, 90), cy: -34, hy: -28, by: -12, tx: 8, cx: 6 }], [1.72, { ...W(0, 45, 31, 364, -1, 90), cy: 4, hy: -8 }], [1.84, { ...W(16, 45, 18, 454, 0, 90), cy: 32, bry: 12, hy: -26 }], [2.1, { ...W(17, 46, 9, 486, 6, 90), cy: 40, bry: 14, hy: -34, by: -8 }], [2.9, { ...W(-4, 44, 16, 380, 46, 10), cy: -4, bry: -8, hy: 12 }], [3.6, { rumo: 372 }]]),
    f: (t, P) => { P.ar = t; volta(P, -180, [1.02, 1.42, 1.86], t); idle(P, t, 0.3); },
    ev: [[0.3, 'suspira', 0.5], [0.58, 'zune', 1], [0.65, 'golpe', 0.9, 0.09], [1.3, 'passo', 1.1, 'L'], [1.56, 'zune', 1.4], [1.72, 'golpe', 1.3, 0.12], [1.84, 'passo', 1.2, 'R']], rastro: [0.56, 0.72], rastro2: [1.40, 1.94]
  },
  comando: {
    nome: 'Comando da Forja', texto: 'Ele ergue a mão vazia. Atrás dele, a montanha obedece.', dur: 5.2, aviso: 1.9, lugar: 'volta', cam: [24, 5, 300], alvo: [34, 84], empurra: [0.3, 0, 1], alto: 1.4, pesado: 1, olha: -40, mira: 74,
    c: poses(5.2, [[0.45, { ...LADO, ...Ee(20, 34, 12), eye: 1.6 }], [1.15, { ...LADO, ...Ee(20, 78, 17), eC: 0.05, eX: 0, eY: 0.4, eZ: 1, eN: 1, eA: 1, cy: 12, cx: -6, tx: -3, hx: -10, hy: 0, cor: 2.2, eye: 2.6 }], [1.78, { ...LADO, ...Ee(21, 82, 14), eC: 0.0, eX: 0, eY: 0.5, eZ: 1, eN: 1, eA: 1, cy: 14, cx: -8, tx: -4, hx: -12, cor: 3, eye: 3 }], [1.92, { ...LADO, ...Ee(20, 52, 27), eC: 1, eO: 0.4, eX: 0, eY: -1, eZ: 0.2, eN: 1, eA: 0, cy: -2, cx: 8, tx: 5, hx: -4, by: -4, cor: 3.4, eye: 3 }], [2.9, { ...LADO, ...Ee(20, 50, 26), eC: 0.9, eY: -1, eN: 1, cy: -2, cx: 6, tx: 4, by: -3, cor: 2 }], [3.8, { ...LADO }], [4.9, { ...LADO, gL: 0 }]], false, LADO),
    f: (t, P) => { idle(P, t, 0.4); treme(P, 0.5 * shake(t, 1.0, 1.8, 30)); P.para = ease(0.2, 0.7, t) * (1 - ease(1.86, 1.9, t)); },
    ev: [[1.0, 'brilho', 0.6], [1.95, 'martelada', 1.6], [2.35, 'golpe', 1.2, 0.05]]
  }
};
Object.assign(CLIPS, {
  racha: {
    nome: 'O que a armadura segura', texto: 'Noventa: ela racha, e há luz dentro. Oitenta: a fera do ombro cai. Setenta: as juntas sangram fogo.', dur: 9.6, cam: [34, 4, 165], fase: 1,
    c: poses(9.6, [[0.5, { eye: 1.4 }], [0.60, { cx: -10, tx: -7, cy: 8, bz: -5, hx: -10, hy: 30, cor: 2.6, fd1: 0 }], [0.75, { fd1: 1.2, bz: -7, by: -5 }], [1.3, { cx: 4, tx: 3, bz: -3, by: -4, cy: -8, hy: 16, hx: 4, cor: 1.4 }], [2.3, { cx: 3, tx: 2, fd1: 0.9, hx: 1, hy: 16 }],
      [2.42, { cz: -13, cy: -24, tz: -6, bx: -5, hz: -10, hy: 34, cx: -4, cor: 3, fd2: 0 }], [2.7, { cz: -9, cy: -20, bx: -6, by: -7, fd2: 1.1 }], [3.4, { cz: 5, cy: 2, bx: 0, by: -5, hy: -34, hx: 12, hz: 4, cor: 1.6 }], [4.3, { cz: 4, cy: 0, hy: -32, hx: 14 }],
      [5.0, { gL: 1, cz: 0, cy: -8, hy: 14, hx: 12, cx: 10, tx: 8, by: -6 }], [5.2, { gL: 1 }], [5.5, { gL: 0, ...LADO, cx: 11, tx: 8, hx: 14, by: -5, ...Ee(13, 50, 15), eC: 0.15, eX: -1, eY: 0.2, eZ: -0.8, eN: 1 }], [6.9, { ...LADO, cx: 12, tx: 9, hx: 15, by: -5.5, ...Ee(13, 51, 14.5), eC: 0.2, fd3: 0 }], [7.3, { fd3: 1.1, cor: 3, cx: -4, tx: -3, hx: -12 }], [8.2, { ...LADO, cx: 3, tx: 2, hx: 0, by: -2, fd1: 1.1, fd2: 1.1, fd3: 1, cor: 2 }], [9.6, { ...LADO, fd1: 1, fd2: 1, fd3: 1, cor: 1.8 }]]),
    f: (t, P) => { P.ar = t; idle(P, t, 0.4); P.queb = Math.max(0, t - 2.42); const w = ease(4.8, 5.6, t) * (1 - ease(7.0, 7.3, t)), b = Math.sin(t * 5.4); add(P, 'cx', 3.2 * w * b); add(P, 'by', -1.0 * w * b); add(P, 'hx', -2.4 * w * Math.sin(t * 5.4 - 0.6)); add(P, 'el', 0.9 * w * Math.sin(t * 47) * ease(4.9, 5.4, t)); add(P, 'rumo', 0.8 * w * Math.sin(t * 39 + 1)); },
    ev: [[0.56, 'golpe', 1, 0.1], [0.62, 'estala', 1], [2.40, 'golpe', 1.3, 0.12], [2.43, 'quebra', 1], [5.1, 'suspira', 1], [5.9, 'suspira', 1], [6.8, 'suspira', 1], [7.25, 'estala', 1.3], [7.3, 'brilho', 1]]
  },
  cede: {
    nome: 'Não consegue', texto: 'Ele se afasta, crava a espada e tenta fechar o peito com as próprias mãos.', dur: 9.0, cam: [26, 3, 160], fase: 1,
    c: poses(9.0, [[0.10, { cx: -12, tx: -8, hx: -12, bz: -5, cor: 4, eye: 2 }], [0.7, { ...W(-15, 42, 10, -40, 20, 0), gL: 0, ...Ee(14, 50, 14), cx: 12, tx: 10, by: -6, hx: 12, cor: 2.6 }], [1.9, { ...W(-15, 44, 9, -30, 10, 0), ...Ee(9, 54, 15), cx: 14, tx: 11, hx: 14, by: -6 }],
      [2.25, { gL: 0, ...W(-14, 86, 20, 0, -60, 0), cx: -4, tx: -3, hx: -4, by: -1, ...Ee(20, 40, 8) }], [2.32, { ...W(-14, 87, 20, 0, -66, 0) }], [2.46, { ...W(-13, 62, 27, 0, -80, 0), cx: 14, tx: 12, by: -9, hx: -2, finca: 1 }], [3.0, { ...W(-13, 62, 27, 0, -80, 0), cx: 13, tx: 12, gR: 1, finca: 1 }], [3.2, { gR: 0, ...W(-13, 62, 27, 0, -80, 0) }],
      [3.7, { gR: 0, ...Ee(6, 53, 16), ...Dd(-7, 50, 16), eC: 0.25, aC: 0.25, eX: -0.6, aX: -0.6, eY: 0.2, aY: 0.2, eZ: -1, aZ: -1, eN: 1, aN: 1, cx: 18, tx: 16, by: -11, hx: 20, cor: 3.4, eye: 1.2 }], [5.4, { ...Ee(5, 54, 15), ...Dd(-6, 51, 15), eC: 0.35, aC: 0.35, cx: 24, tx: 20, by: -17, hx: 24, cor: 5, fLz: 15, fRz: -14, fRp: 30, eye: 0.6 }], [6.9, { ...Ee(5, 54, 15), ...Dd(-6, 51, 15), cx: 27, tx: 22, by: -19, hx: 26, cor: 6.5, eye: 0.3 }],
      [7.15, { ...Ee(34, 66, -4), ...Dd(-36, 62, -4), eC: 0.02, aC: 0.02, eA: 1, aA: 1, eX: 0.2, aX: 0.2, eZ: 1, aZ: 1, cx: -22, tx: -16, by: -6, hx: -34, cor: 9, eye: 4, eN: 1, aN: 1, fRp: 8 }], [9.0, { ...Ee(35, 68, -5), ...Dd(-37, 65, -5), cx: -24, tx: -17, by: -5, hx: -38, cor: 9, eye: 4, gL: 0, gR: 0, ...W(-13, 62, 27, 0, -80, 0), finca: 1, fLz: 15, fRz: -14, fd1: 1, fd2: 1, fd3: 1 }]]),
    f: (t, P) => { P.ar = t; P.fd1 = P.fd2 = P.fd3 = 1 + 1.6 * ease(5, 7.2, t); P.semOmb = 1; P.z = -34 * ease(0.1, 1.3, t); const z = P.z / 24; add(P, 'fLy', 4 * Math.max(0, Math.sin(6.28 * z)) * (1 - ease(1.2, 1.4, t))); add(P, 'fRy', 4 * Math.max(0, -Math.sin(6.28 * z)) * (1 - ease(1.2, 1.4, t))); const a = shake(t, 3.7, 7.1, 40) * ease(3.7, 6.8, t); treme(P, 1.4 * a); add(P, 'by', 0.6 * a); treme(P, 1.5 * shake(t, 7.2, 9, 44)); P.treme = ease(5, 7.2, t); },
    ev: [[0.05, 'golpe', 1.3, 0.14], [0.5, 'passo', 1, 'R'], [1.0, 'passo', 1, 'L'], [2.46, 'crava', 1.4], [3.9, 'suspira', 1], [4.8, 'suspira', 1], [5.6, 'estala', 1], [6.3, 'estala', 1.3], [6.8, 'estala', 1.5], [7.12, 'estoura', 1.6]]
  }
});
Rig.resto = function (B, P, g, root, turn) { // the beast on his shoulder: where it is once it has come off, and what was under it
  const q = g('queb'), est = this.estado || 0; B.carneL = NIL; if (g('semOmb') > 0.5 || (est >= 2 && !q)) { B.carneL = B.ombL; B.ombL = NIL; } else if (q > 0) {
    B.carneL = B.ombL; let p = [18, 66, 2], v = [34, 95, 16], t = q, r = 0; const chao = 6.5; for (let i = 0; i < 5; i++) { const T = (v[1] + Math.sqrt(v[1] * v[1] + 2 * 420 * (p[1] - chao))) / 420; r += Math.min(t, T) * (260 * Math.pow(0.5, i)); if (t < T) { p = [p[0] + v[0] * t, p[1] + v[1] * t - 210 * t * t, p[2] + v[2] * t]; break; } p = [p[0] + v[0] * T, chao, p[2] + v[2] * T]; t -= T; v = [v[0] * 0.62, v[1] * 0 + (420 * T - v[1]) * 0.34, v[2] * 0.62]; if (i === 4) break; }
    const R = M.rmul(turn, M.rot(-r * 0.6, 24, -r)), at = M.at(root, p); B.ombL = { r: R, t: V.sub(at, M.rv(R, [this.piv.ombL[0] + 3, this.piv.ombL[1] + 2, this.piv.ombL[2] + 1])) };
  }
  if (est && P.fd1 === undefined) { P.fd1 = est >= 1 ? 1 : 0; P.fd2 = est >= 2 ? 1 : 0; P.fd3 = est >= 3 ? 1 : 0; }
};
const DEMO = ['vigilia', 'passo', 'marcha', 'execucao', 'retaliacao', 'ombro', 'ascendente', 'duelista', 'ruina', 'sentenca', 'comando', 'racha', 'cede'];
