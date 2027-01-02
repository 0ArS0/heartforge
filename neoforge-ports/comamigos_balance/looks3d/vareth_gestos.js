// What the first two bodies of Vareth share: how he breathes, walks, turns, and how a thing that came off him falls. Loaded after vareth_corpo.js, before the anim file.
'use strict';
const W = (x, y, z, rumo, el, ro) => ({ px: x, py: y, pz: z, rumo, el, ro: ro || 0 });                                      // where the sword is
const idle = (P, t, a) => { P.ar = t; add(P, 'cx', 1.1 * a * Math.sin(t * 1.7)); add(P, 'hx', -1.0 * a * Math.sin(t * 1.7 - 0.5)); add(P, 'by', -0.45 * a * Math.sin(t * 1.7 + 0.4)); add(P, 'py', 0.5 * a * Math.sin(t * 1.7 - 0.3)); add(P, 'cz', 0.5 * a * Math.sin(t * 0.85)); };
const PASSO = { T: 1.72, duty: 0.64, L: 32, h: 6 }, CORRIDA = { T: 0.64, duty: 0.44, L: 43, h: 11 }, MARCHA = { T: 1.34, duty: 0.62, L: 34, h: 7 };
function anda(P, g, ph, k, peso) { // two feet: one carries everything while the other goes
  const go = (o, f) => { const q = ((ph - o) % 1 + 1) % 1; let z, y = 0, p = 0; if (q < g.duty) { const u = q / g.duty; z = g.L * (0.5 - u); p = -14 * (1 - ease(0, 0.16, u)) + 30 * ease(0.70, 1, u); } else { const u = (q - g.duty) / (1 - g.duty); z = g.L * (ease(0, 1, u) - 0.5); y = g.h * Math.sin(Math.PI * Math.pow(u, 0.85)); p = 30 * (1 - ease(0, 0.45, u)) - 14 * ease(0.55, 1, u); } add(P, f + 'z', k * (z + 1)); add(P, f + 'y', k * y); add(P, f + 'p', k * p); };
  go(0, 'fL'); go(0.5, 'fR'); const c = (n, a) => Math.cos(n * Math.PI * (ph - a)), m = peso || 1;
  add(P, 'by', k * (-1.6 - 1.25 * m * c(4, 0.07))); add(P, 'bx', k * 2.0 * m * c(2, 0.30)); add(P, 'brz', k * -2.0 * m * c(2, 0.30)); add(P, 'bry', k * 7 * c(2, 0.02)); add(P, 'cy', k * -11 * c(2, 0.04)); add(P, 'cz', k * 2.0 * m * c(2, 0.36)); add(P, 'cx', k * 1.8 * m * c(4, 0.16)); add(P, 'hx', k * -1.5 * m * c(4, 0.24)); add(P, 'hy', k * 4 * c(2, 0.04));
}
// He comes, and stops: N whole steps and the one that closes. Every foot lands on one place of the floor and stays there until it leaves it.
const CHEGA = { T: 2.0, duty: 0.64, L: 37, h: 6 }, chegaD = (g, N) => DIST(g) * N / 2;                                     // how far N steps take him
function chega(P, g, N, u, k) { // u: 0..1 of the way, already with its start and its brake
  const D = DIST(g), ph = g.duty / 2 + N / 2 * u, b = D * ph, land = n => n <= 0 ? g.L / 2 : D * Math.min(n, N) / 2 + g.L / 2, sai = n => n > N ? N / 2 + 0.06 : Math.max(g.duty / 2, n / 2 - (1 - g.duty)), toca = n => n > N ? N / 2 + g.duty / 2 - 0.03 : n / 2;
  for (const [f, o] of [['fL', 0], ['fR', 1]]) { let n = o; while (n <= N + 1 && ph >= sai(n)) n += 2; n -= 2; const q = n < 1 ? 1 : clamp((ph - sai(n)) / (toca(n) - sai(n)), 0, 1); let z, y = 0, p = 0; const na = land(n), da = land(n - 2), v = clamp((ph - n / 2) / g.duty, 0, 1);
    if (q >= 1) { z = na; p = (n < 1 || n > N ? 0 : -14 * (1 - ease(0, 0.16, v))) + 30 * ease(0.70, 1, v); } else { z = da + (na - da) * ease(0, 1, q); y = g.h * Math.sin(Math.PI * Math.pow(q, 0.85)); p = (n > 2 ? 30 : 30 * ease(0, 0.2, q)) * (1 - ease(0, 0.45, q)) - (n > N ? 0 : 14 * ease(0.55, 1, q)); }
    add(P, f + 'z', z - b); add(P, f + 'y', y); add(P, f + 'p', p); }
  const c = (n, a) => Math.cos(n * Math.PI * (ph - a)), w = ease(g.duty / 2, 0.6, ph) * (1 - ease(N / 2 - 0.1, N / 2 + g.duty / 2, ph)) * (k || 1);
  add(P, 'by', w * (-1.8 - 1.5 * c(4, 0.07))); add(P, 'bx', w * 1.9 * c(2, 0.30)); add(P, 'brz', w * -1.5 * c(2, 0.30)); add(P, 'bry', w * 2.5 * c(2, 0.02)); add(P, 'cy', w * -3 * c(2, 0.04)); add(P, 'cz', w * 1.5 * c(2, 0.36)); add(P, 'cx', w * 1.6 * c(4, 0.16)); add(P, 'hx', w * -1.4 * c(4, 0.24)); return w * c(2, 0);
}
const quando = (f, x, a, b) => { for (let i = 0; i < 40; i++) { const m = (a + b) / 2; if (f(m) < x) a = m; else b = m; } return (a + b) / 2; };      // the moment a thing that only grows gets to x
const pisadas = (g, N, t0, T, a) => Array.from({ length: N + 1 }, (_, i) => [quando(t => g.duty / 2 + N / 2 * vai((t - t0) / T), i < N ? (i + 1) / 2 + 0.01 : N / 2 + g.duty / 2 - 0.02, t0, t0 + T), i < N ? 'passo' : 'pisa', i < N ? a : a * 0.5, i % 2 ? 'L' : 'R']);      // each step sounds when the foot is down
const passos = (g, n, a) => Array.from({ length: n }, (_, i) => [[(i + 0.02) * g.T, 'passo', a, 'L'], [(i + 0.52) * g.T, 'passo', a, 'R']]).flat();
const vai = u => { const a = 0.22; u = clamp(u, 0, 1); return (u < a ? u * u / (2 * a) : u < 1 - a ? u - a / 2 : 1 - a - (1 - u) * (1 - u) / (2 * a)) / (1 - a); };      // gathers speed, goes, brakes
function volta(P, deg, T, t) { // he turns on one foot, then on the other: the one that carries him does not slide
  const u1 = ease(T[0], T[1], t), u2 = ease(T[1], T[2], t), a = deg / 2, pe = k => [Rig.piv['ft' + k][0] + (P['f' + k + 'x'] || 0), 0, Rig.piv['ft' + k][2] + (P['f' + k + 'z'] || 0)], pR = pe('R'), pL = pe('L'); P.gi = a * (u1 + u2);
  let c = V.sub(pR, M.rv(M.ry(a * u1), pR)); if (u2 > 0) { const foot = V.add(c, M.rv(M.ry(a), pL)); c = V.sub(foot, M.rv(M.ry(a * (1 + u2)), pL)); } P.x = (P.x || 0) + c[0]; P.z = (P.z || 0) + c[2]; add(P, 'fLy', 6 * Math.sin(Math.PI * u1) * (u1 < 1 ? 1 : 0)); add(P, 'fRy', 6 * Math.sin(Math.PI * u2) * (u2 < 1 ? 1 : 0));
}
const DIST = g => g.L / g.duty, treme = (P, a) => { add(P, 'bx', 0.5 * a); add(P, 'cz', 0.8 * a); add(P, 'hz', 0.9 * a); };
function roda(P, a, T, t) { // he whirls: each part of the turn on the other foot, and the one that carries him does not slide
  const pe = k => [Rig.piv['ft' + k][0] + (P['f' + k + 'x'] || 0), 0, Rig.piv['ft' + k][2] + (P['f' + k + 'z'] || 0)]; let c = [0, 0, 0], g = 0;
  for (let i = 0; i + 1 < T.length; i++) { const u = clamp((t - T[i]) / (T[i + 1] - T[i]), 0, 1), k = i % 2 ? 'L' : 'R', o = i % 2 ? 'R' : 'L', q = pe(k); if (u <= 0) break; const foot = V.add(c, M.rv(M.ry(g), q)); g += a * u; c = V.sub(foot, M.rv(M.ry(g), q)); if (u < 1) add(P, 'f' + o + 'y', 8 * Math.sin(Math.PI * u)); }
  P.gi = (P.gi || 0) + g; P.x = (P.x || 0) + c[0]; P.z = (P.z || 0) + c[2];
}
function cai(p, v, t, chao, q, G) { // something loose: it flies, strikes the floor, leaves it with less each time. -> where, and how much it has turned
  let r = 0; for (let i = 0; i < 6; i++) { const T = (v[1] + Math.sqrt(Math.max(0, v[1] * v[1] + 2 * G * (p[1] - chao)))) / G; r += Math.min(t, T) * 300 * Math.pow(0.5, i); if (t < T) return { p: [p[0] + v[0] * t, p[1] + v[1] * t - G / 2 * t * t, p[2] + v[2] * t], r }; p = [p[0] + v[0] * T, chao, p[2] + v[2] * T]; t -= T; v = [v[0] * 0.6, (G * T - v[1]) * q, v[2] * 0.6]; } return { p, r };
}
