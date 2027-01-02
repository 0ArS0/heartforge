// What the last guardians share besides motor.js: how a movement is written down, and how one becomes another. Goes to the game with them.
// Each anim file brings REST, CLIPS and VOLTAS (the channels that go round).
'use strict';
function poses(dur, L, loop, home) { const H = { ...REST, ...(home || {}) }, o = {}; for (const [t, p] of L) for (const q in p) (o[q] = o[q] || []).push([t, p[q]]); if (home) for (const q in home) if (!o[q]) o[q] = [[0, home[q]]]; for (const q in o) { o[q].sort((a, b) => a[0] - b[0]); const r = H[q] || 0; if (!loop || o[q].length === 1) { if (o[q][0][0] > 0) o[q].unshift([0, loop ? o[q][0][1] : r]); if (o[q][o[q].length - 1][0] < dur) o[q].push([dur, loop ? o[q][0][1] : r]); } } return o; }
const add = (P, c, v) => { P[c] = (P[c] === undefined ? REST[c] || 0 : P[c]) + v; };
const shake = (t, a, b, f) => t > a && t < b ? Math.sin(t * f) * ease(a, a + 0.08, t) * (1 - ease(b - 0.1, b, t)) : 0;
function raw(name, t) { const c = CLIPS[name], P = { ...REST }; for (const q in c.c) P[q] = curve(c.c[q], t); if (c.f) c.f(t, P); return P; }
function pose(name, t) { // a foot that changes place leaves the ground
  const P = raw(name, t); if (CLIPS[name].chao) return P; const h = 1 / 60, Q = raw(name, Math.min(CLIPS[name].dur, t + h)), O = raw(name, Math.max(0, t - h)), d = (q, k) => ((Q[q] || 0) - (O[q] || 0) + (Q[k] || 0) - (O[k] || 0)) / (2 * h);
  for (const f of ['fL', 'fR']) { const v = Math.hypot(d(f + 'x', 'x'), d(f + 'z', 'z')); add(P, f + 'y', Math.min(8, 0.075 * Math.max(0, v - 6))); } return P;
}
// a sword has two ways of saying where it points (turn round and go over the top), and two edges: the one nearer to where it is going
const roda180 = v => ((v + 180) % 360 + 360) % 360 - 180;
function perto(a, b) { const d = (r, e) => Math.abs(roda180(r - b.rumo)) + Math.abs(e - b.el), alt = d(a.rumo + 180, 180 - a.el) < d(a.rumo, a.el) - 0.01, o = { ...a }; if (alt) { o.rumo = a.rumo + 180; o.el = 180 - a.el; } const ro = (a.ro || 0) + (alt ? 180 : 0), rb = b.ro || 0; o.ro = ro - 180 * Math.round((ro - rb) / 180); return o; }
function crossfade(a, b, w) { if (w <= 0) return a; if (w >= 1) return b; const o = {}; if (a.rumo !== undefined && a.el !== undefined && b.el !== undefined) a = perto(a, b); for (const q of new Set([...Object.keys(a), ...Object.keys(b)])) { if (/^l\d/.test(q)) { if (b[q] !== undefined) o[q] = b[q]; continue; } const d = REST[q] || 0; let x = a[q] === undefined ? d : a[q]; const y = b[q] === undefined ? d : b[q]; if (VOLTAS.includes(q)) x = y + (((x - y + 180) % 360) + 360) % 360 - 180; o[q] = q === 'sem' ? Math.max(x, y) : x + (y - x) * w; } return o; }
const pisa = crossfade;
function emenda(t, L) { let A = null; for (let i = 0; i < L.length && (!i || t >= L[i][0]); i++) { const [at, nome, de, passo, troca] = L[i], ate = i + 1 < L.length ? L[i + 1][0] + (L[i + 1][4] || 0.2) : 1e9, Q = raw(nome, clamp(de + (Math.min(t, ate) - at) * passo, 0, CLIPS[nome].dur)); A = A ? pisa(A, Q, ease(0, troca || 0.2, t - at)) : Q; } return A; }
