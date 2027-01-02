// How the Weight of the Sky moves. No drawing here: this file is what goes to the game (with motor.js).
// Space: px, x = his left, y up, z = where he looks. A pose is a bag of channels (all 0 at rest).
// First he holds it: both hands are on the star, it drives them, and every blow is a thing one does with the sky on one's back. Then he lets go, and it does not fall.
'use strict';
const REST = { eye: 1, cor: 1, gL: 1, gR: 1 };
const NIL = { r: [0, 0, 0, 0, 0, 0, 0, 0, 0], t: [0, -900, 0] };
const chance = n => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5; return s - Math.floor(s); };
const Rig = {
  load(d) {
    this.names = d.bones.map(b => b[0]); this.piv = {}; d.bones.forEach(b => { this.piv[b[0]] = b[2]; });
    this.softs = d.softs; this.count = d.bones.length + d.softs.reduce((a, s) => a + s.rows * s.cols, 0); this.solid = d.solid; this.astro = d.astro; this.raio = d.raio; this.casca = d.casca;
    const P = this.piv; this.limb = {}; for (const k of ['L', 'R']) { this.limb['a' + k] = Limb.make(P, 'up' + k, 'fo' + k, 'ha' + k); this.limb['l' + k] = Limb.make(P, 'th' + k, 'sh' + k, 'ft' + k, [k === 'L' ? 0.25 : -0.25, 0, 1]); }
    this.corpo = d.solid.filter(q => ['hips', 'belly', 'chest', 'head'].includes(q[0]));
  },
  out(B, C, R) { let w = null; for (const [b, p, q, r] of this.corpo) { const a = M.at(B[b], p), ab = V.sub(M.at(B[b], q), a), o = V.sub(C, V.add(a, V.mul(ab, clamp(V.dot(V.sub(C, a), ab) / (V.dot(ab, ab) || 1), 0, 1)))), l = V.len(o), d = r + R - l; if (d > 0.02 && (!w || d > w.d)) w = { d, n: V.mul(o, 1 / (l || 1)) }; } return w; },
  solve(P) {
    const B = {}, g = k => P[k] === undefined ? REST[k] || 0 : P[k], pv = this.piv, L = this.limb, joint = (up, name, x, y, z) => M.mul(up, M.about(pv[name], M.rot(x, y, z)));
    const turn = M.ry(g('gi')), root = B.root = { r: turn, t: [g('x'), g('y'), g('z')] }; let down = 0; const foot = {};
    for (const k of ['L', 'R']) { const f = 'f' + k, up = Math.max(0, g(f + 'y')), r = M.rmul(turn, M.rot(g(f + 'p'), g(f + 'g'), 0)), p = pv['ft' + k]; foot[k] = { r, firme: 1 - ease(1, 9, up), at: M.at(root, [p[0] + g(f + 'x'), p[1] + up + 5 * Math.abs(Math.sin(g(f + 'p') * rad)), p[2] + g(f + 'z')]) }; }
    let hips; for (let i = 0; i < 4; i++) { hips = M.mul(root, M.mul(M.move([g('bx'), g('by') - down, g('bz')]), M.about(pv.hips, M.rot(g('brx'), g('bry'), g('brz'))))); let most = 0; for (const k of ['L', 'R']) { const l = L['l' + k], H = M.at(hips, l.H), d = V.sub(foot[k].at, H), flat = Math.hypot(d[0], d[2]), reach = l.a + l.b - 0.3, e = Math.sqrt(Math.max(1, reach * reach - flat * flat)); most = Math.max(most, (-d[1] - e) * foot[k].firme); } if (most < 0.02) break; down += most; }    // he never leaves the ground with a foot he is standing on
    B.hips = hips; const belly = B.belly = joint(hips, 'belly', g('tx'), g('ty'), g('tz')), chest = B.chest = joint(belly, 'chest', g('cx'), g('cy'), g('cz')); B.neck = joint(chest, 'neck', g('nx'), g('ny'), g('nz')); B.head = joint(B.neck, 'head', g('hx'), g('hy'), g('hz')); B.heart = chest;
    for (const k of ['L', 'R']) { const l = L['l' + k], F = Limb.bend(B, l, M.at(hips, l.H), foot[k].at, M.rv(M.rmul(turn, M.ry(g('f' + k + 'g'))), l.pole), 0), r = foot[k].r; B['ft' + k] = { r, t: V.sub(F, M.rv(r, pv['ft' + k])) }; }
    // the star, and the hands on it
    const sw = clamp(g('sw'), 0, 1), ab = g('abre'), off = [g('sx'), g('sy'), g('sz')], rS = M.rmul(M.mix(chest.r, turn, sw), M.rot(g('srx'), g('sry'), g('srz'))), at0 = V.add(this.astro, off); let C = V.mix(M.at(chest, at0), M.at(root, at0), sw);
    const grip = { L: V.mul(V.sub(pv.haL, this.astro), 1 + 0.10 * ab), R: V.mul(V.sub(pv.haR, this.astro), 1 + 0.10 * ab) }, held = { L: clamp(g('gL'), 0, 1), R: clamp(g('gR'), 0, 1) }, R0 = this.raio, floor = root.t[1] * (g('y') < 0 ? 1 : 0) + R0 - 1 - g('funda');
    for (let i = 0; i < 7; i++) {
      for (const k of ['L', 'R']) if (held[k] > 0.5) { const l = L['a' + k], H = M.at(chest, l.H), d = V.sub(V.add(C, M.rv(rS, grip[k])), H), e = V.len(d), most = l.a + l.b - 0.6; if (e > most) C = V.sub(C, V.mul(d, (e - most) / e * 0.9)); }
      { const w = this.out(B, C, 33.5); if (w) C = V.add(C, V.mul(w.n, w.d)); } if (C[1] < floor) C[1] = floor;
    }
    B.star = { r: rS, t: V.sub(C, M.rv(rS, this.astro)) }; B.chains = g('sem') > 0.5 ? NIL : B.star; B.fogo = C;
    this.casca.forEach((d, i) => { const a = P.ar || 0, w = Math.min(1, ab) * 9, r = M.rmul(rS, M.rot(w * Math.sin(a * 1.1 + i * 2.1), w * Math.sin(a * 0.9 + i), w * Math.cos(a * 1.3 + i * 1.7))), q = V.add(C, M.rv(rS, V.mul(d, 15 * ab + (ab > 0 ? Math.min(1, ab) * 1.6 * Math.sin(a * 1.6 + i * 1.3) : 0)))), t = V.sub(q, M.rv(r, this.astro)); const low = V.add(q, M.rv(r, V.mul(d, R0 - 4)))[1]; if (low < 2 && !g('funda')) t[1] += 2 - low; B['casca' + i] = { r, t }; });
    for (let i = 0; i < 9; i++) { const n = 'lasca' + i, p = V.sub(pv[n], this.astro); if (P['l' + i + 'v'] !== undefined) { if (P['l' + i + 'v'] <= 0) { B[n] = NIL; continue; } const r = M.rot(g('l' + i + 'a'), 40 * i, g('l' + i + 'a') * 0.7), q = M.at(root, [g('l' + i + 'x'), g('l' + i + 'y'), g('l' + i + 'z')]); B[n] = { r, t: V.sub(q, M.rv(r, pv[n])) }; continue; } const r = M.rmul(turn, M.ry(14 * (P.ar || 0) + g('lg'))), q = V.add(C, M.rv(r, V.mul(p, 1 + 0.16 * ab))); q[1] = Math.max(q[1], 4); B[n] = { r, t: V.sub(q, M.rv(r, pv[n])) }; }
    for (const k of ['L', 'R']) {
      const l = L['a' + k], H = M.at(chest, l.H), q = k === 'L' ? 'e' : 'a', w = clamp(g(q + 'w'), 0, 1), rest = V.add(pv['ha' + k], [g(q + 'x'), g(q + 'y'), g(q + 'z')]), loose = V.mix(M.at(chest, rest), M.at(root, rest), w), h = held[k], s = k === 'L' ? 1 : -1;
      let to = V.mix(loose, V.add(C, M.rv(rS, grip[k])), h); const el = g('el' + k), low = V.norm([s * 0.50, -0.25, -0.80]), pole = M.rv(M.mix(chest.r, turn, 0.4 * (1 - h)), M.rv(M.rz(s * el), V.norm(V.mix(low, l.pole, h)))); if (h < 0.5) to[1] = Math.max(to[1], root.t[1] * (g('y') > 0 ? 0 : 1) + 8);
      const F = Limb.bend(B, l, H, to, pole, 3), fr = M.rmul(B['fo' + k].r, M.rot(g(q + 'F'), g(q + 'T') * s, g(q + 'S') * s)), r = M.mix(fr, rS, h); B['ha' + k] = { r, t: V.sub(F, M.rv(r, pv['ha' + k])) };
    }
    return B;
  },
  mede(B, P, t, { note, solid, test }) { // what only he can do wrong: the star through him, an arm through his chest, a hand that is not where it holds
    const C = B.fogo, R = 33; for (const [b, p, q, r] of solid) { const ab = V.sub(q, p), u = clamp(V.dot(V.sub(C, p), ab) / (V.dot(ab, ab) || 1), 0, 1), d = r + R - V.len(V.sub(C, V.add(p, V.mul(ab, u)))); if (d > (/^(up|fo)/.test(b) ? 9 : 4)) note('estrela x ' + b, d, t); }
    if (C[1] < R - 8) note('estrela no chão', R - 8 - C[1], t);
    for (const k of ['L', 'R']) { const e = M.at(B['fo' + k], this.piv['fo' + k]), h = M.at(B['ha' + k], this.piv['ha' + k]); test('antebraço ' + k, [0.35, 0.7, 1].map(q => V.mix(e, h, q)), ['hips', 'belly', 'chest', 'head', 'thL', 'thR', 'shL', 'shR'], 6, 3); if (h[1] < 7) note('mão ' + k + ' no chão', 7 - h[1], t); if (e[1] < 7) note('cotovelo ' + k + ' no chão', 7 - e[1], t); if ((P['g' + k] === undefined ? 1 : P['g' + k]) > 0.99) { const want = M.at(B.star, this.piv['ha' + k]), d = V.len(V.sub(want, h)); if (d > 2.5) note('mão ' + k + ' solta da estrela', d, t); } }
    for (const [b, p] of [['chest', [0, 84, 14]], ['head', [0, 96, 36]], ['hips', [0, 56, -16]]]) { const y = M.at(B[b], p)[1]; if (y < 0) note(b + ' no chão', -y, t); }
  },
  onde(kind, B, arg, x) { // where a thing happens
    const o = B.root, pe = k => { const p = M.at(B['ft' + k], [this.piv['ft' + k][0], 0, this.piv['ft' + k][2] + 4]); return [p[0], 0, p[2]]; };
    if (kind === 'passo' || kind === 'pisa') return pe(x || 'L'); if (kind === 'lasca') return M.at(o, [arg[0], 0, arg[1]]); if (['brado', 'suspira', 'geme'].includes(kind)) return M.at(B.head, [0, 106, 38]); if (kind === 'punho') return M.at(B['ha' + (x || 'R')], this.piv['ha' + (x || 'R')]);
    if (['desaba', 'rola', 'pousa'].includes(kind)) return [B.fogo[0], 0, B.fogo[2]]; if (['brilho', 'corrente', 'casca', 'zune', 'nova'].includes(kind)) return B.fogo; return M.at(B.chest, [0, 90, 14]);
  }
};
const Hang = {
  reset(B) { this.a = [0, 0, 0]; this.v = [0, 0, 0]; this.m = null; this.time = 0; this.chao(B); Nets.reset(B); Nets.step(B, 1 / 120, [0, 0, 0]); },
  chao(B) { Nets.floor = B.root.t[1] < -2 ? -1e4 : 0.8; },
  step(B, P, dt, wind) { // the head comes a little after the rest
    this.time += dt; const p = M.at(B.chest, Rig.piv.neck); let f = [0, 0, 0]; if (this.m) { const v = V.mul(V.sub(p, this.m.p), 1 / dt); if (this.m.v) { f = V.mul(V.sub(v, this.m.v), -1 / dt); const l = V.len(f); if (l > 2500) f = V.mul(f, 2500 / l); } this.sm = V.mix(this.sm || [0, 0, 0], f, 0.1); this.m = { p, v }; } else { this.m = { p }; this.sm = [0, 0, 0]; }
    const q = M.rv(M.rt(B.chest.r), this.sm), w = [q[2] * 1.0 + q[1] * 0.4, q[0] * 0.3, -q[0] * 0.8]; for (let i = 0; i < 3; i++) { this.v[i] = (this.v[i] + (w[i] * 0.10 - 240 * this.a[i]) * dt) * Math.exp(-9 * dt); this.a[i] = clamp(this.a[i] + this.v[i] * dt, -8, 8); }
    const c = M.at(B.neck, Rig.piv.head), t = M.rmul(M.rmul(B.chest.r, M.rot(...this.a)), M.rt(B.chest.r)); B.head = M.mul(M.about(c, t), B.head); this.chao(B); Nets.step(B, dt, wind);
  },
  bones(B, out) { Rig.names.forEach((n, i) => B[n] && pack(out, i, B[n])); Nets.put(B, (i, m) => pack(out, i, m)); }
};

// ------------------------------------------------------------------------------------------------ how a movement is written down
const SO = [0, 150, -11], HL = [33.6, 137.4, 10], HR = [-35.6, 141.5, 8.5];
const A = (x, y, z) => ({ sx: x - SO[0], sy: y - SO[1], sz: z - SO[2], sw: 1 }), E = (x, y, z) => ({ ex: x - HL[0], ey: y - HL[1], ez: z - HL[2], ew: 1 }), G = (x, y, z) => ({ ax: x - HR[0], ay: y - HR[1], az: z - HR[2], aw: 1 });      // the star's heart, his left wrist, his right one: measured from under his feet
const LIVRE = { sem: 1, gL: 0, gR: 0, abre: 0.5, ...A(0, 166, -50), ...E(47, 56, 16), ...G(-48, 57, 18), eF: 10, aF: 10, tx: -2, cx: -6, nx: -16, hx: -8, by: 1.5, eye: 1.6, cor: 2 };                                                       // standing straight, for the first time
function poses(dur, L, loop, home) { const H = { ...REST, ...(home || {}) }, o = {}; for (const [t, p] of L) for (const q in p) (o[q] = o[q] || []).push([t, p[q]]); if (home) for (const q in home) if (!o[q]) o[q] = [[0, home[q]]]; for (const q in o) { o[q].sort((a, b) => a[0] - b[0]); const r = H[q] || 0; if (!loop || o[q].length === 1) { if (o[q][0][0] > 0) o[q].unshift([0, loop ? o[q][0][1] : r]); if (o[q][o[q].length - 1][0] < dur) o[q].push([dur, loop ? o[q][0][1] : r]); } } return o; }
const add = (P, c, v) => { P[c] = (P[c] === undefined ? REST[c] || 0 : P[c]) + v; };
const shake = (t, a, b, f) => t > a && t < b ? Math.sin(t * f) * ease(a, a + 0.08, t) * (1 - ease(b - 0.1, b, t)) : 0;
const idle = (P, t, a) => { P.ar = t; add(P, 'cx', 1.1 * a * Math.sin(t * 1.5)); add(P, 'hx', -1.2 * a * Math.sin(t * 1.5 - 0.5)); add(P, 'by', -0.5 * a * Math.sin(t * 1.5 + 0.4)); add(P, 'srz', 0.8 * a * Math.sin(t * 0.9)); };
const flutua = (P, t) => { P.ar = t; add(P, 'sy', 3.5 * Math.sin(t * 1.5)); add(P, 'sx', 2.5 * Math.sin(t * 0.9)); P.sry = (P.sry || 0) + 22 * t; add(P, 'cx', 1.2 * Math.sin(t * 1.9)); add(P, 'hx', -1.2 * Math.sin(t * 1.9 - 0.5)); };
// two feet: one carries everything while the other goes
const PASSO = { T: 2.1, duty: 0.64, L: 38, h: 10 }, CORRIDA = { T: 0.96, duty: 0.52, L: 58, h: 14 }, ANDAR = { T: 1.35, duty: 0.60, L: 52, h: 12 }, DISPARA = { T: 0.72, duty: 0.46, L: 70, h: 17 };
function anda(P, g, ph, k, pesa) {
  const go = (o, f) => { const q = ((ph - o) % 1 + 1) % 1; let z, y = 0, p = 0; if (q < g.duty) { const u = q / g.duty; z = g.L * (0.5 - u); p = -10 * (1 - ease(0, 0.14, u)) + 26 * ease(0.74, 1, u); } else { const u = (q - g.duty) / (1 - g.duty); z = g.L * (ease(0, 1, u) - 0.5); y = g.h * Math.sin(Math.PI * Math.pow(u, 0.85)); p = 26 * (1 - ease(0, 0.5, u)) - 10 * ease(0.55, 1, u); } add(P, f + 'z', k * (z + (f === 'fL' ? -5 : 7))); add(P, f + 'y', k * y); add(P, f + 'p', k * p); };
  go(0, 'fL'); go(0.5, 'fR'); const side = Math.cos(2 * Math.PI * (ph - 0.30)), dip = Math.cos(4 * Math.PI * (ph - 0.07));
  add(P, 'by', k * (-2.5 - (pesa ? 2.4 : 1.6) * dip)); add(P, 'bx', k * (pesa ? 7 : 4) * side); add(P, 'brz', k * -(pesa ? 3.6 : 2.4) * side); add(P, 'bry', k * 8 * Math.cos(2 * Math.PI * (ph - 0.02))); add(P, 'cy', k * -11 * Math.cos(2 * Math.PI * (ph - 0.04))); add(P, 'cz', k * (pesa ? 4.5 : 2.5) * Math.cos(2 * Math.PI * (ph - 0.36))); add(P, 'cx', k * 2.2 * Math.cos(4 * Math.PI * (ph - 0.16))); add(P, 'hx', k * -2 * Math.cos(4 * Math.PI * (ph - 0.24))); add(P, 'hz', k * -2.5 * Math.cos(2 * Math.PI * (ph - 0.42)));
  if (pesa) { add(P, 'srz', k * -5 * Math.cos(2 * Math.PI * (ph - 0.44))); add(P, 'srx', k * 3 * Math.cos(4 * Math.PI * (ph - 0.30))); } else { const w = Math.cos(2 * Math.PI * (ph - 0.02)); add(P, 'ez', k * -20 * w); add(P, 'az', k * 20 * w); add(P, 'ey', k * (4 - 5 * w)); add(P, 'ay', k * (4 + 5 * w)); }
}
const vai = u => { const a = 0.22; u = clamp(u, 0, 1); return (u < a ? u * u / (2 * a) : u < 1 - a ? u - a / 2 : 1 - a - (1 - u) * (1 - u) / (2 * a)) / (1 - a); };       // it gathers speed, goes, and brakes
const EMPURRA = { T: 1, duty: 0.55, L: 64, h: 13 };      // the star goes round once, exactly: 232.5 px
const passos = (g, n, a) => Array.from({ length: n }, (_, i) => [[(i + 0.02) * g.T, 'passo', a, 'L'], [(i + 0.52) * g.T, 'passo', a, 'R']]).flat();

// ------------------------------------------------------------------------------------------------ what he does
// ev = what happens when; aviso = seconds of warning before it hurts
const CLIPS = {
  vigilia: {
    nome: 'Vigília', texto: 'Ele não está parado. Está segurando.', dur: 9, loop: true, cam: [28, 4, 330],
    c: poses(9, [[0, { by: -2, hx: 6, nx: 4, eye: 0.5, cor: 0.8 }], [3.6, { by: -5, tx: 3, cx: 3, hx: 9, nx: 5, sy: -2, eye: 0.4, cor: 0.8 }], [4.2, { by: -9, tx: 5, cx: 6, hx: 10, sy: -4, srz: -4, cor: 1.6 }], [5.0, { by: 1, tx: -1, cx: -2, hx: 0, sy: 4, srz: 0, cor: 1.1 }], [6.4, { hx: -6, nx: -12, hy: 14, eye: 1.6, by: -1, tx: 0, cx: 0, sy: 1, cor: 0.9 }], [7.6, { hx: -4, nx: -10, hy: 12, eye: 1.5 }], [9, { by: -2, hx: 6, hy: 0, nx: 4, tx: 0, cx: 0, sy: 0, eye: 0.5, cor: 0.8 }]], true),
    f: (t, P) => { const w = 2 * Math.PI / 9; P.ar = t; add(P, 'cx', 1.1 * Math.sin(w * 3 * t)); add(P, 'srx', 1.5 * Math.sin(w * 2 * t)); const a = shake(t, 3.9, 5.0, 38); add(P, 'bx', 0.8 * a); add(P, 'srz', 1.2 * a); }, ev: [[4.1, 'pedra', 0.6], [4.3, 'geme', 0.5], [5.0, 'corrente', 0.5]]
  },
  passo: {
    nome: 'Passo', texto: 'Cada passo foi decidido antes. Ele não pode errar nenhum.', dur: PASSO.T * 2, loop: true, chao: PASSO.L / (PASSO.duty * PASSO.T), cam: [46, 5, 330],
    c: poses(PASSO.T * 2, [[0, { tx: 4, cx: 3 }]], true), f: (t, P) => { P.ar = t; anda(P, PASSO, t / PASSO.T, 1, true); }, ev: passos(PASSO, 2, 1)
  },
  corrida: {
    nome: 'Correria', texto: 'Ele corre como quem está quase deixando cair.', dur: CORRIDA.T * 4, loop: true, chao: CORRIDA.L / (CORRIDA.duty * CORRIDA.T), cam: [54, 6, 345],
    c: poses(CORRIDA.T * 4, [[0, { tx: 10, cx: 9, nx: -12, hx: -10, sz: 6, eye: 1.8, cor: 1.6 }]], true), f: (t, P) => { P.ar = t; anda(P, CORRIDA, t / CORRIDA.T, 1, true); }, ev: passos(CORRIDA, 4, 1.3)
  },
  desafio: {
    nome: 'Desafio', texto: 'Ele ergue a estrela com os braços inteiros, para você ver o tamanho do que vai cair.', dur: 6.0, cam: [-24, 0, 350],
    c: poses(6.0, [[0.7, { hx: 4, nx: 2, eye: 0.5 }], [1.1, { hx: -8, nx: -14, eye: 2.4, cor: 1.4 }], [1.9, { by: -12, tx: 8, cx: 10, sy: -5, hx: -14 }], [2.9, { by: 3, tx: -5, cx: -7, sy: 24, sz: 4, hx: -14, nx: -18, cor: 2.6, eye: 3 }], [4.5, { by: 2, tx: -5, cx: -7, sy: 23, sz: 4, hx: -18, nx: -20, cor: 4.2, eye: 3.2 }], [5.1, { by: -7, tx: 5, cx: 6, sy: -4, sz: 0, hx: -4, nx: -6, cor: 2 }]]),
    f: (t, P) => { idle(P, t, 0.4); const a = shake(t, 2.9, 4.7, 34); add(P, 'srz', 1.6 * a); add(P, 'cz', 0.9 * a); add(P, 'hz', 1.5 * shake(t, 3.1, 4.6, 47)); }, ev: [[1.9, 'pedra', 0.7], [2.1, 'corrente', 1], [3.0, 'brado', 1.1], [3.1, 'brilho', 1], [5.1, 'baque', 0.8]]
  },
  chute: {
    nome: 'Pé na porta', texto: 'As mãos estão ocupadas. Os pés, não.', dur: 1.7, aviso: 0.44, lugar: 'frente', cam: [-44, 6, 290], alvo: [12, 82, 50], empurra: [0.2, 0, 1],
    c: poses(1.7, [[0.32, { fLy: 24, fLz: -4, fLx: -4, fLp: 12, bx: -9, bz: -5, brx: -5, brz: 3, tx: 5, cx: 5, hx: -8, eye: 2 }], [0.38, { fLy: 27, fLz: -4, bx: -10 }], [0.50, { fLy: 24, fLz: 60, fLx: -6, fLp: -24, bx: -9, bz: 5, brx: -9, tx: -2, cx: -3, sz: -4, hx: -12 }], [0.62, { fLy: 20, fLz: 58, fLp: -20 }], [0.98, { fLy: 0, fLz: 30, fLx: 0, fLp: 0, bx: 2, bz: 12, by: -7, brx: 2, tx: 7, cx: 7, sz: 3 }], [1.2, { fLz: 30, by: -5 }], [1.45, { fLy: 7, fLz: 12, by: -2 }]]),
    f: (t, P) => idle(P, t, 0.3), ev: [[0.47, 'golpe', 1, 0.07], [0.98, 'passo', 1.3, 'L'], [1.68, 'passo', 0.7, 'L']], rastro: [0.38, 0.56], quem: 'pe'
  },
  tapa: {
    nome: 'Uma mão só', texto: 'Ele a segura com um ombro por um instante. Um instante basta.', dur: 2.0, aviso: 0.50, lugar: 'frente', cam: [-34, 8, 300], alvo: [-6, 84, 60], empurra: [0.95, 0, 0.2],
    c: poses(2.0, [[0.20, { gR: 1 }], [0.30, { gR: 0, ...G(-60, 116, 2) }], [0.42, { ...G(-66, 92, -12), cy: -24, ty: -9, bry: -7, cz: 6, tx: 5, cx: 5, sx: 8, srz: -8, by: -6, hy: 26, aF: -20, eye: 2.2 }], [0.48, { ...G(-67, 88, -14), cy: -27 }], [0.60, { ...G(-28, 46, 66), cy: -2, ty: 2, bry: 2, tx: 15, cx: 17, hy: 4, by: -11, srz: -4, hx: -14 }], [0.70, { ...G(14, 50, 72), cy: 20, ty: 8, bry: 6, hy: -12 }], [0.88, { ...G(32, 56, 66), cy: 26, hy: -18, tx: 12, cx: 13, srz: 4 }], [1.06, { ...G(4, 66, 72) }], [1.25, { ...G(-20, 92, 46), cy: 4, ty: 0, bry: 0, tx: 5, cx: 5, by: -5 }], [1.55, { gR: 0, ...G(-37, 138, 14), sx: 2, srz: 2 }], [1.72, { gR: 1, sx: 0, srz: 0 }]]),
    f: (t, P) => idle(P, t, 0.3), ev: [[0.3, 'corrente', 0.5], [0.63, 'golpe', 1, 0.07], [1.7, 'pedra', 0.6]], rastro: [0.50, 0.80], quem: 'R'
  },
  reves: {
    nome: 'Vai e volta', texto: 'A mão passa, espera, e volta por onde você achou que era seguro.', dur: 3.0, aviso: 0.50, lugar: 'frente', cam: [-30, 9, 305], alvo: [2, 84, 60], empurra: [-0.95, 0, 0.2],
    c: poses(3.0, [[0.20, { gR: 1 }], [0.30, { gR: 0, ...G(-60, 116, 2) }], [0.42, { ...G(-66, 92, -12), cy: -24, ty: -9, bry: -7, cz: 6, tx: 5, cx: 5, sx: 8, srz: -8, by: -6, hy: 26, aF: -20, eye: 2.2 }], [0.48, { ...G(-67, 88, -14), cy: -27 }], [0.60, { ...G(-28, 46, 66), cy: -2, ty: 2, bry: 2, tx: 15, cx: 17, hy: 4, by: -11, srz: -4, hx: -14 }], [0.70, { ...G(14, 50, 72), cy: 20, ty: 8, bry: 6, hy: -12 }], [0.90, { ...G(33, 54, 68), cy: 28, ty: 10, hy: -18, tx: 13, cx: 14, srz: 4 }], [1.28, { ...G(34, 52, 68), cy: 31, ty: 11, hy: -22, by: -13, eye: 2.8 }], [1.40, { ...G(10, 48, 74), cy: 10, ty: 2, hy: 0, tx: 16, cx: 18 }], [1.50, { ...G(-36, 50, 62), cy: -12, ty: -5, hy: 16 }], [1.72, { ...G(-64, 72, 22), cy: -24, ty: -8, hy: 24, tx: 9, cx: 9, srz: -7 }], [2.2, { ...G(-54, 110, 20), cy: -6, ty: 0, bry: 0, tx: 4, cx: 4, by: -4, hy: 4 }], [2.55, { gR: 0, ...G(-37, 138, 14), sx: 2, srz: 2 }], [2.72, { gR: 1, sx: 0, srz: 0 }]]),
    f: (t, P) => idle(P, t, 0.3), ev: [[0.3, 'corrente', 0.5], [0.63, 'golpe', 1, 0.06], [1.44, 'golpe', 1.1, 0.08], [2.7, 'pedra', 0.6]], rastro: [0.50, 0.80], rastro2: [1.30, 1.62], quem: 'R'
  },
  pisao: {
    nome: 'Pisão', texto: 'O joelho sobe até a cintura, com uma cidade inteira de peso em cima do outro.', dur: 3.2, aviso: 1.10, lugar: 'volta', cam: [-52, 6, 335], alvo: [-22, 84, 60], empurra: [0.1, 0, 1], alto: 1.6, pesado: 1,
    c: poses(3.2, [[0.40, { bx: 6, by: -5, tx: 4, cx: 4, eye: 2 }], [0.85, { fRy: 30, fRz: 22, fRx: 4, fRp: 8, bx: 13, bz: -3, by: 1, brx: -7, brz: -7, tx: -3, cx: -5, sy: 8, srz: 6, hx: -10 }], [1.06, { fRy: 35, fRz: 24, bx: 13, brz: -8, sy: 9 }], [1.18, { fRy: 0, fRz: 30, fRx: 0, fRp: 0, bx: -4, bz: 14, by: -15, brx: 6, brz: 2, tx: 14, cx: 15, sy: -7, srz: -3, hx: -12, cor: 2.4 }], [1.34, { by: -10, sy: -2 }], [1.9, { fRz: 30, bx: -3, bz: 13, by: -10, tx: 9, cx: 9, sy: 0, cor: 1.4 }], [2.5, { fRy: 8, fRz: 14, bx: 5, bz: 5, by: -3, brx: 0, brz: -2, tx: 2, cx: 2 }], [2.8, { fRy: 0, fRz: 0, bx: 0 }]]),
    f: (t, P) => { idle(P, t, 0.3); add(P, 'bx', 0.6 * shake(t, 0.8, 1.1, 40)); }, ev: [[0.5, 'pedra', 0.6], [1.18, 'pisa', 1.4, 'R'], [1.185, 'golpe', 1.3, 0.12], [2.78, 'passo', 0.9, 'R']]
  },
  estrela: {
    nome: 'O céu no chão', texto: 'Ele para de segurar por um segundo, e escolhe onde.', dur: 4.6, aviso: 1.20, lugar: 'frente', cam: [-58, 7, 345], olha: 25, alvo: [0, 106, 46], empurra: [0, 0, 1], alto: 1.5, pesado: 1,
    c: poses(4.6, [[0.45, { by: -12, tx: 9, cx: 10, sy: -6, hx: -12, fRz: -6, eye: 2 }], [1.0, { by: 3, tx: -8, cx: -14, sy: 24, sz: -4, srx: -16, bz: -4, brx: -4, nx: -8, hx: 2, cor: 2.6 }], [1.14, { by: 3, cx: -16, srx: -20, sy: 24 }], [1.24, { srx: 60, ...A(0, 138, 46), cx: 4, tx: 4 }], [1.33, { srx: 176, ...A(0, 37, 78), by: -17, bz: -14, brx: 8, tx: 15, cx: 15, nx: -20, hx: -18, cor: 5, funda: 5 }], [1.5, { by: -14 }], [2.2, { srx: 176, ...A(0, 37, 78), by: -17, bz: -14, brx: 8, tx: 16, cx: 16, nx: -18, hx: -14, cor: 2.2, funda: 5 }], [2.9, { srx: 120, ...A(0, 64, 68), by: -15, tx: 13, cx: 13, funda: 0, cor: 1.6 }], [3.5, { srx: 40, ...A(0, 128, 34), by: -8, bz: -6, brx: 0, tx: 3, cx: 2, nx: -6, hx: -4 }], [4.0, { srx: 4, sx: 0, sy: 2, sz: 0, sw: 0, by: -4 }]]),
    f: (t, P) => { idle(P, t, 0.25); const a = shake(t, 2.2, 3.4, 36); add(P, 'cz', 1.2 * a); add(P, 'srz', 1.5 * a); }, ev: [[0.5, 'pedra', 0.8], [0.7, 'corrente', 1], [1.2, 'zune', 1], [1.33, 'desaba', 1.5], [1.335, 'golpe', 1.4, 0.15], [2.3, 'geme', 0.8], [2.9, 'pedra', 1], [4.0, 'corrente', 0.8]], rastro: [1.12, 1.34], quem: 'astro'
  },
  empurra: {
    nome: 'Empurrando o céu', texto: 'Ele a põe na sua frente e vai. Não há o que desviar do tamanho disso, só para onde.', dur: 5.0, aviso: 1.35, lugar: 'longe', cam: [-58, 12, 400], olha: 110, alvo: [6, 210, 70], empurra: [0.5, 0, 1], alto: 1.3, pesado: 1,
    c: poses(5.0, [[0.4, { by: -10, tx: 8, cx: 9, sy: -5, eye: 2 }], [0.9, { srx: 150, ...A(0, 52, 76), by: -14, bz: -12, tx: 13, cx: 13, hx: -18, nx: -14 }], [1.02, { srx: 176, ...A(0, 37, 78), by: -15, gL: 1, gR: 1 }], [1.12, { gL: 0, gR: 0, ...E(25, 62, 42), ...G(-25, 62, 42), by: -14, tx: 18, cx: 14, bz: -6 }], [1.35, { bz: -12, by: -17, cor: 2.4 }], [3.1, { srx: 176, ...A(0, 37, 78), gL: 0, gR: 0, ...E(25, 62, 42), ...G(-25, 62, 42), by: -14, bz: -4, tx: 20, cx: 14, hx: -20, nx: -14, cor: 3 }], [3.3, { gL: 1, gR: 1, bz: -14 }], [3.9, { srx: 90, ...A(0, 92, 62), by: -12, tx: 9, cx: 9 }], [4.3, { srx: 30, ...A(0, 134, 26), by: -8, tx: 3, cx: 2, bz: 0 }], [4.65, { srx: 3, sx: 0, sy: 2, sz: 0, sw: 0, hx: 0, nx: 0 }]]),
    f: (t, P) => { P.ar = t; const z = P.z = 232.5 * vai((t - 1.35) / 1.75), w = ease(1.1, 1.35, t) * (1 - ease(3.1, 3.4, t)); if (t < 3.3) P.srx += z / 37 / rad; anda(P, EMPURRA, z / (EMPURRA.L / EMPURRA.duty), w, true); },
    ev: [[0.4, 'corrente', 0.8], [1.02, 'desaba', 1], [1.4, 'rola', 1], [1.8, 'rola', 1.2], [2.0, 'golpe', 1.3, 0.05], [2.2, 'rola', 1.3], [2.6, 'rola', 1.2], [3.0, 'rola', 0.9], [3.4, 'geme', 0.8], [4.65, 'corrente', 0.9]], solto: true
  },
  lascas: {
    nome: 'O que se solta', texto: 'Ele sacode o que carrega. Os pedaços que nunca acabaram de cair acabam agora.', dur: 3.4, aviso: 1.0, lugar: 'longe', cam: [-36, 7, 380], olha: 60, alvo: [0, 168, 110], empurra: [0.2, 0, 0.9],
    c: poses(3.4, [[0.45, { by: -11, tx: 8, cx: 8, sy: -5, srz: 10, eye: 2, cor: 1.6 }], [0.80, { by: 2, tx: -5, cx: -9, sy: 18, srz: -12, srx: -14, cor: 2.6 }], [0.96, { by: -9, tx: 12, cx: 13, sy: -2, sz: 8, srx: 16, srz: 4, hx: -14, cor: 3.2 }], [1.3, { by: -6, tx: 9, cx: 9, srx: 8 }], [2.2, { by: -3, tx: 3, cx: 3, sy: 0, sz: 0, srx: 0, srz: 0, cor: 1.4 }]]),
    f: (t, P) => { idle(P, t, 0.3); P.lg = 260 * ease(0.1, 0.9, t) + 100 * ease(2.0, 3.3, t); voa(P, t, VOO); }, ev: [[0.5, 'corrente', 1], [0.84, 'pedra', 1], [0.95, 'zune', 1], [1.36, 'golpe', 0.9, 0.04]]
  },
  peso: {
    nome: 'O peso', texto: 'O chão deixa de puxar. Depois puxa tudo de uma vez.', dur: 4.6, aviso: 1.9, lugar: 'volta', cam: [-30, 10, 380], olha: 30, alvo: [10, 140, 60], empurra: [0, 0, 0.3], alto: 0.6, pesado: 1,
    c: poses(4.6, [[0.6, { by: -8, tx: 7, cx: 8, sy: -4, hx: -6, eye: 2, cor: 1.4 }], [1.3, { by: 3, tx: -5, cx: -8, sy: 24, hx: -18, nx: -18, cor: 3.4, eye: 3 }], [2.1, { by: 3, tx: -6, cx: -9, sy: 26, hx: -20, nx: -20, cor: 5 }], [2.24, { by: -20, tx: 16, cx: 18, sy: -8, hx: -6, nx: -4, cor: 6 }], [2.9, { by: -18, tx: 15, cx: 16, sy: -6, cor: 2.4 }], [3.7, { by: -5, tx: 4, cx: 4, sy: 0, hx: 0, nx: 0, cor: 1.4 }]]),
    f: (t, P) => { idle(P, t, 0.3); const a = shake(t, 1.0, 2.2, 42); add(P, 'srz', 1.8 * a); add(P, 'cz', 0.9 * a); P.lg = 200 * ease(0.8, 2.2, t); }, ev: [[0.6, 'corrente', 0.8], [0.8, 'ergue', 1.44], [1.2, 'geme', 1], [1.3, 'brilho', 0.7], [2.24, 'baque', 1.5], [2.245, 'golpe', 1.3, 0.12], [3.0, 'pedra', 0.8]]
  },
  quebra: {
    nome: 'De joelhos', texto: 'O joelho cede. A estrela desce até a nuca dele, e fica ali, respirando.', dur: 6.8, aberto: [1.1, 4.9], cam: [-42, 5, 320],
    c: poses(6.8, [[0.12, { cx: -10, tx: -6, cy: 8, hx: -14, by: 2, bz: -4, srz: 8, cor: 3, eye: 2.4 }], [0.6, { by: -12, fRz: -18, fRp: 30, cx: 8, tx: 8, brz: -5, srz: -10 }], [1.08, { by: -33, bz: -4, fRz: -34, fRp: 62, fLz: 12, brx: 10, brz: -4, tx: 14, cx: 16, hx: 16, nx: 6, sy: -6, sz: 2, srz: -7, eye: 0.4, cor: 3.2 }], [1.26, { by: -31 }], [4.7, { by: -32.5, bz: -4, fRz: -34, fRp: 62, fLz: 12, brx: 10, brz: -4, tx: 15, cx: 17, hx: 18, nx: 7, sy: -7, sz: 2, srz: -6, eye: 0.5, cor: 2.6 }], [5.4, { by: -18, tx: 8, cx: 8, hx: -8, nx: -8, srz: 3, eye: 2.4, fRz: -22, fRp: 30 }], [5.9, { by: 1, bz: 0, fRz: -6, fRp: 0, fRy: 6, fLz: 2, brx: 0, brz: 0, tx: -3, cx: -4, sy: 9, srz: 0, cor: 1.6 }], [6.2, { fRz: 0, fRy: 0 }]]),
    f: (t, P) => { const a = ease(1.3, 1.8, t) * (1 - ease(4.5, 5, t)), b = Math.sin(2 * Math.PI * (t - 1.3) / 1.7); P.ar = t; add(P, 'cx', -2.4 * a * b); add(P, 'sy', 1.4 * a * b); add(P, 'cor', 0.9 * a * b); add(P, 'srz', 1.2 * shake(t, 4.9, 5.9, 36)); }, ev: [[0.02, 'golpe', 1.2, 0.13], [0.06, 'pedra', 1], [1.08, 'baque', 1.3], [1.12, 'corrente', 1], [2.4, 'suspira', 0.8], [4.0, 'suspira', 0.8], [5.2, 'geme', 1], [6.2, 'passo', 1, 'R']]
  },
  larga: {
    nome: 'Largou', texto: 'Ninguém nunca perguntou o que aconteceria. Ele solta. Ela não cai.', dur: 13.6, cam: [-30, 4, 370], fase: 1, olha: 30,
    c: poses(13.6, [[0.12, { cx: -10, tx: -6, hx: -14, srz: 9, cor: 3, eye: 2.4 }], [0.9, { by: -33, bz: -4, fRz: -34, fRp: 62, fLz: 12, brx: 10, tx: 15, cx: 17, hx: 12, nx: 4, sy: -7, srz: -8, cor: 2.6, eye: 0.8 }], [2.0, { by: -33, tx: 16, cx: 18, hx: 14 }], [3.0, { by: -22, fRp: 44, tx: 7, cx: 6, sy: 7, srz: 6, hx: -14, nx: -12, cor: 3.4, eye: 2 }], [3.7, { by: -20, tx: 6, cx: 5, sy: 9, srz: -5, hx: -18, cor: 3.8 }],
      [3.85, { gL: 1, gR: 1, sw: 0, sx: 0, sy: 9, sz: 0, srx: 0 }], [4.0, { gL: 0, gR: 0, by: -24, tx: 16, cx: 14, ...E(52, 92, 40), ...G(-52, 92, 40), hx: -6, nx: 0 }], [4.02, { srx: 20, ...A(0, 138, 30) }], [4.34, { srx: 120, ...A(0, 37, 92), by: -33, bz: -12, cor: 5, tx: 14, cx: 12 }], [4.5, { ...A(0, 45, 98), srx: 138 }], [4.68, { ...A(0, 37, 104), srx: 156, cor: 2, funda: 3 }],
      [5.6, { ...E(24, 72, 40), ...G(-24, 72, 40), eF: -50, aF: -50, eT: 60, aT: 60, hx: 12, nx: 8, tx: 12, cx: 12, eye: 1.2, cor: 1 }], [7.0, { ...E(22, 74, 40), ...G(-22, 74, 40), eF: -60, aF: -60, eT: 80, aT: 80, hx: 14, nx: 8, by: -33, bz: -12, tx: 12, cx: 12, eye: 1.4, cor: 0.7, fRz: -34, fRp: 62, fLz: 12, brx: 10 }], [8.2, { by: -10, bz: -4, fRz: -14, fRp: 16, fLz: 6, brx: 2, tx: 2, cx: 0, hx: -4, nx: -8, ...E(44, 62, 26), ...G(-44, 62, 26), eF: 0, aF: 0, eT: 0, aT: 0 }], [9.0, { by: 2, bz: -2, fRz: 0, fRp: 0, fLz: 0, brx: -3, tx: -9, cx: -14, hx: -12, nx: -20, ...E(56, 62, -4), ...G(-57, 62, -2), eye: 1.8, ...A(0, 38, 104), srx: 158, cor: 1.2, funda: 0 }],
      [10.1, { ...A(0, 96, 100), srx: 200, cor: 2.6, sem: 0, abre: 0, hx: -8 }], [10.9, { ...A(0, 196, 40), srx: 262, cor: 3.6, hx: -24, nx: -24 }], [11.5, { ...A(0, 186, -46), srx: 322, sem: 0, abre: 0.02 }], [11.56, { sem: 1 }], [11.75, { abre: 1.7, cor: 7, tx: -10, cx: -16, hx: -22, nx: -22, ...E(66, 88, 8), ...G(-67, 88, 10), eF: -30, aF: -30, eye: 3.6, by: 0 }], [12.7, { abre: 1.2, cor: 5, srx: 356, ...A(0, 172, -50), ...E(64, 84, 8), ...G(-65, 84, 10), tx: -8, cx: -13, hx: -18, eye: 3.2 }], [13.6, { ...LIVRE, srx: 360, eT: 0, aT: 0 }]]),
    f: (t, P) => { P.ar = t; const a = shake(t, 2.0, 3.84, 37) * ease(2, 3.6, t); add(P, 'srz', 2.2 * a); add(P, 'cz', 1.4 * a); add(P, 'ex', 0.5 * shake(t, 5.4, 7.2, 23)); add(P, 'hz', 2 * shake(t, 11.7, 12.9, 47)); add(P, 'srz', 2.5 * shake(t, 9.2, 10.2, 41)); if (t > 11.6) { const k = ease(11.6, 13.6, t); add(P, 'sy', 3.5 * k * Math.sin(t * 1.5)); } },
    ev: [[0.02, 'golpe', 1.2, 0.12], [0.9, 'baque', 1.2], [1.0, 'corrente', 1], [2.2, 'geme', 1], [3.0, 'pedra', 1], [3.4, 'geme', 1.1], [4.34, 'desaba', 1.6], [4.68, 'desaba', 0.7], [5.8, 'suspira', 0.8], [7.4, 'pedra', 0.6], [8.3, 'passo', 0.8, 'R'], [9.0, 'passo', 1, 'L'], [9.3, 'pedra', 0.8], [10.2, 'zune', 1], [11.54, 'corrente', 1.4], [11.58, 'casca', 1.4], [11.6, 'nova', 1.2], [11.75, 'brado', 1.4]], solto: true
  },
  solto: {
    nome: 'De pé', texto: 'Ele é mais alto do que parecia. Ninguém vivo o tinha visto sem ela em cima.', dur: 7, loop: true, fase: 2, cam: [26, 1, 400],
    c: poses(7, [[0, { ...LIVRE }], [2.4, { hy: 16, hz: -3, cy: 5 }], [3.4, { hy: -14, hz: 4, cy: -5 }], [5, { hy: -12, hz: 3, cy: -4 }], [7, { hy: 0, hz: 0, cy: 0 }]], true, LIVRE), f: (t, P) => { const w = 2 * Math.PI / 7; P.ar = t; P.sry = 360 / 7 * t; add(P, 'sy', 4 * Math.sin(w * 2 * t)); add(P, 'sx', 3 * Math.sin(w * t)); add(P, 'cx', 1.8 * Math.sin(w * 3 * t)); add(P, 'by', 0.8 * Math.sin(w * 3 * t + 0.5)); add(P, 'ey', 1.5 * Math.sin(w * 3 * t)); add(P, 'ay', 1.5 * Math.sin(w * 3 * t)); }, ev: [[1, 'suspira', 0.6], [3.4, 'suspira', 0.5], [5.7, 'suspira', 0.6]]
  },
  andar: {
    nome: 'Andar', texto: 'Ele anda como quem está aprendendo de novo, e aprende rápido.', dur: ANDAR.T * 3, loop: true, fase: 2, chao: ANDAR.L / (ANDAR.duty * ANDAR.T), cam: [46, 3, 395],
    c: poses(ANDAR.T * 3, [[0, { ...LIVRE, tx: 2, cx: 0 }]], true, LIVRE), f: (t, P) => { P.ar = t; P.sry = 360 / (ANDAR.T * 3) * t; anda(P, ANDAR, t / ANDAR.T, 1); add(P, 'sy', 3 * Math.cos(4 * Math.PI * (t / ANDAR.T - 0.3))); }, ev: passos(ANDAR, 3, 1)
  },
  dispara: {
    nome: 'Disparada', texto: 'Sem o peso, não há nada que o segure.', dur: DISPARA.T * 4, loop: true, fase: 2, chao: DISPARA.L / (DISPARA.duty * DISPARA.T), cam: [40, 4, 395],
    c: poses(DISPARA.T * 4, [[0, { ...LIVRE, tx: 14, cx: 10, nx: -22, hx: -16, bz: -2, ...A(0, 160, -64), ...E(52, 74, 34), ...G(-53, 74, 34), eye: 2.6, cor: 2.8 }]], true, LIVRE), f: (t, P) => { P.ar = t; P.sry = 360 / (DISPARA.T * 4) * t; anda(P, DISPARA, t / DISPARA.T, 1.15); }, ev: passos(DISPARA, 4, 1.3)
  },
  soco: {
    nome: 'Punho', texto: 'Séculos sem usar esta mão.', dur: 1.45, aviso: 0.34, lugar: 'frente', fase: 2, cam: [-42, 6, 330], alvo: [-8, 92, 40], empurra: [0.1, 0, 1],
    c: poses(1.45, [[0.26, { ...G(-52, 92, 0), ...E(40, 74, 34), cy: -26, ty: -10, bry: -8, tx: 4, cx: 2, hy: 30, by: -5, bz: -6, fLz: 10, fLy: 4, eye: 2.4 }], [0.32, { ...G(-53, 92, -3), cy: -29 }], [0.43, { ...G(-10, 42, 92), ...E(50, 64, 4), cy: 20, ty: 9, bry: 8, tx: 16, cx: 18, hy: -14, by: -13, bz: 12, fLz: 24, fLy: 0, hx: -18, aF: -14 }], [0.60, { ...G(-10, 42, 90), cy: 20, tx: 16, cx: 17, by: -13, bz: 12, fLz: 24 }], [1.0, { ...G(-40, 62, 40), cy: 2, ty: 0, bry: 0, tx: 4, cx: 2, by: -5, bz: 5, fLz: 12 }]], false, LIVRE), f: (t, P) => flutua(P, t), ev: [[0.41, 'golpe', 1, 0.08], [0.42, 'passo', 1, 'L']], rastro: [0.32, 0.48], quem: 'R'
  },
  tres: {
    nome: 'Três vezes', texto: 'Direita, esquerda, e as costas da mão para quem ficou.', dur: 2.9, aviso: 0.34, lugar: 'frente', fase: 2, cam: [-34, 8, 335], alvo: [0, 88, 50], empurra: [0.9, 0, 0.5],
    c: poses(2.9, [[0.26, { ...G(-52, 92, 0), ...E(40, 74, 34), cy: -26, ty: -10, bry: -8, tx: 4, cx: 2, hy: 30, by: -5, bz: -6, fLz: 10, fLy: 4, eye: 2.4 }], [0.32, { ...G(-53, 92, -3), cy: -29 }], [0.43, { ...G(-10, 42, 92), ...E(56, 78, -12), cy: 20, ty: 9, bry: 8, tx: 16, cx: 18, hy: -14, by: -13, bz: 10, fLz: 22, fLy: 0, hx: -18 }], [0.66, { ...G(-34, 58, 50), ...E(60, 82, -18), cy: 28, ty: 11, hy: -24, fRz: 6, fRy: 5 }], [0.82, { ...E(4, 42, 92), ...G(-54, 72, 2), cy: -20, ty: -9, bry: -8, tx: 17, cx: 19, hy: 14, fRz: 30, fRy: 0, bz: 18 }], [1.10, { ...E(-28, 48, 74), ...G(-50, 66, 16), cy: -30, ty: -11, hy: 24, tx: 15, cx: 15 }], [1.30, { ...E(-30, 48, 72), cy: -32 }], [1.44, { ...E(18, 46, 86), cy: -2, ty: 0, bry: 0, hy: 0, tx: 16, cx: 18 }], [1.54, { ...E(62, 56, 52), cy: 18, ty: 8, hy: -16 }], [1.8, { ...E(70, 70, 10), cy: 24, hy: -18, tx: 9, cx: 9 }], [2.3, { ...E(50, 60, 20), ...G(-48, 58, 20), cy: 2, ty: 0, tx: 1, cx: 0, hy: 0, by: -4, bz: 6, fLz: 10, fRz: 14, fRy: 5 }]], false, LIVRE), f: (t, P) => flutua(P, t), ev: [[0.41, 'golpe', 0.9, 0.05], [0.42, 'passo', 1, 'L'], [0.80, 'golpe', 0.9, 0.05], [0.81, 'passo', 1, 'R'], [1.47, 'golpe', 1.1, 0.08]], rastro: [0.32, 0.48], rastro2: [0.70, 0.90], rastro3: [1.34, 1.66], quem: 'R', quem2: 'L', quem3: 'L'
  },
  martelo: {
    nome: 'As duas mãos', texto: 'É o gesto de quem segurava o céu. Só que ao contrário.', dur: 3.0, aviso: 0.80, lugar: 'frente', fase: 2, cam: [-56, 6, 340], alvo: [0, 96, 30], empurra: [0, 0, 0.8], alto: 1.5, pesado: 1,
    c: poses(3.0, [[0.50, { ...E(18, 160, 6), ...G(-18, 160, 6), tx: -8, cx: -14, by: 3, bz: -5, hx: -4, nx: -14, eye: 3, cor: 3 }], [0.76, { ...E(16, 162, -4), ...G(-16, 162, -4), tx: -10, cx: -18, by: 3 }], [0.84, { ...E(15, 132, 60), ...G(-15, 132, 60), tx: 6, cx: 6 }], [0.92, { ...E(14, 14, 78), ...G(-14, 14, 78), tx: 27, cx: 28, by: -24, bz: -14, brx: 16, hx: -22, nx: -20, fLz: 10, fRz: -8 }], [1.06, { by: -20 }], [1.6, { ...E(14, 14, 77), ...G(-14, 14, 77), tx: 27, cx: 28, by: -23, bz: -14, brx: 16 }], [2.2, { ...E(40, 50, 40), ...G(-40, 50, 40), tx: 8, cx: 8, by: -8, brx: 2, bz: -4 }]], false, LIVRE),
    f: (t, P) => { flutua(P, t); add(P, 'cx', 1.6 * shake(t, 1.1, 1.6, 30)); }, ev: [[0.5, 'geme', 0.8], [0.92, 'punho', 1.4], [0.925, 'baque', 1.4], [0.93, 'golpe', 1.3, 0.13]], rastro: [0.77, 0.94], quem: 'R'
  },
  orbita: {
    nome: 'Órbita', texto: 'Ele abre os braços, e ela dá a volta. Rente ao chão.', dur: 3.9, aviso: 1.05, lugar: 'volta', fase: 2, cam: [-26, 22, 430], alvo: [14, 100, 110], empurra: [-0.9, 0, 0.3], alto: 1.4, pesado: 1,
    c: poses(3.9, [[0.55, { ...E(64, 100, 4), ...G(-64, 100, 4), eF: -30, aF: -30, tx: -4, cx: -8, by: -4, hx: -6, eye: 2.6, cor: 3 }], [1.0, { by: -12, tx: 6, cx: 6, ...E(58, 84, 24), ...G(-60, 76, -10), cy: -18, fLx: 6, fRx: -6 }], [2.3, { by: -11, cy: 24, ...E(64, 86, -14), ...G(-62, 94, 6), fLx: 6, fRx: -6 }], [2.7, { cy: 10, by: -6 }], [3.2, { cy: 0, by: -1, fLx: 0, fRx: 0 }]], false, LIVRE),
    f: (t, P) => { P.ar = t; const u = ease(0.55, 1.05, t) * (1 - ease(2.45, 3.1, t)), a = (180 + 30 * ease(0.5, 1.0, t) + 480 * curve(GIRA, t)) * rad, R = 50 + 46 * u; P.sx = R * Math.sin(a) * (u > 0 ? 1 : 1) - SO[0]; P.sz = R * Math.cos(a) - SO[2]; P.sy = 166 - 126 * u - SO[1]; P.sw = 1; if (t > 2.5) { const k = ease(2.9, 3.7, t); P.sx = P.sx * (1 - k); P.sz = P.sz * (1 - k) + (-50 - SO[2]) * k; } P.abre = 0.5 - 0.35 * u; P.sry = 900 * curve(GIRA, t) + 22 * t; },
    ev: [[0.6, 'pedra', 0.8], [0.95, 'zune', 1.1], [1.32, 'rola', 1.2], [1.46, 'golpe', 1.3, 0.09], [1.7, 'rola', 1.2], [2.1, 'rola', 1.1]], rastro: [1.05, 2.4], quem: 'astro'
  },
  cometa: {
    nome: 'Cometa', texto: 'Ele aponta. Ela vai.', dur: 4.2, aviso: 1.35, lugar: 'longe', fase: 2, cam: [-40, 10, 470], olha: 95, alvo: [4, 222, 60], empurra: [0.2, 0, 1], alto: 1.6, pesado: 1,
    c: poses(4.2, [[0.5, { ...G(-40, 150, -6), ...E(50, 70, 14), cy: -18, ty: -6, tx: -4, cx: -8, hx: -10, eye: 2.8, cor: 3, ...A(0, 196, -40) }], [1.1, { ...G(-36, 160, -10), cy: -22, ...A(0, 232, -24), cor: 5, abre: 0.1, hx: -14 }], [1.24, { ...G(-10, 104, 62), cy: 14, ty: 6, tx: 10, cx: 12, hy: -4, hx: -16, by: -6, fLz: 14, ...A(0, 190, 80) }], [1.42, { ...A(0, 38, 206), cor: 7, abre: 0.0 }], [1.56, { ...A(0, 36, 212), abre: 1.9 }], [2.2, { ...G(-12, 100, 60), cy: 12, tx: 8, cx: 9, by: -5, fLz: 14, ...A(0, 38, 212), abre: 1.6, cor: 3 }], [2.7, { ...A(0, 90, 150), abre: 0.7, ...G(-34, 110, 30), cy: 0, ty: 0, tx: 0, cx: 0 }], [3.3, { ...A(0, 190, 10), cor: 2, ...G(-50, 80, 20), hx: -18, fLz: 4, by: 0 }]], false, LIVRE),
    f: (t, P) => { P.ar = t; P.sry = 22 * t + 500 * ease(0.9, 1.5, t); P.srx = 300 * ease(1.1, 1.5, t) + 60 * ease(2.3, 3.6, t); }, ev: [[0.5, 'brilho', 0.6], [1.1, 'geme', 1], [1.22, 'zune', 1.3], [1.42, 'desaba', 1.7], [1.425, 'golpe', 1.4, 0.14], [1.44, 'nova', 0.9], [2.4, 'pedra', 1]], rastro: [1.14, 1.44], quem: 'astro', solto: false
  },
  chuva: {
    nome: 'Chuva de pedra', texto: 'Nove pedaços sobem. Você conta quantos voltaram.', dur: 4.4, aviso: 1.3, lugar: 'longe', fase: 2, cam: [-32, 14, 460], olha: 70, alvo: [0, 120, 110], empurra: [0.3, 0, 0.8],
    c: poses(4.4, [[0.5, { ...E(54, 130, 30), ...G(-54, 130, 30), eF: -40, aF: -40, tx: -6, cx: -10, hx: -20, eye: 3, cor: 3.4, by: 2 }], [1.0, { ...E(56, 146, 22), ...G(-56, 146, 22), tx: -8, cx: -12, cor: 4.4 }], [1.2, { ...E(52, 64, 50), ...G(-52, 64, 50), eF: 0, aF: 0, tx: 8, cx: 9, by: -6, hx: -14 }], [3.0, { ...E(54, 62, 44), ...G(-54, 62, 44), tx: 5, cx: 5, by: -4, cor: 2.6 }], [3.7, { by: 0 }]], false, LIVRE),
    f: (t, P) => { flutua(P, t); voa(P, t, CHUVA); }, ev: [[0.5, 'geme', 0.9], [0.7, 'pedra', 1], [1.18, 'zune', 1], [1.66, 'golpe', 0.9, 0.04]]
  },
  poco: {
    nome: 'O fundo', texto: 'A luz dobra para dentro. O que é leve vai primeiro.', dur: 5.4, aviso: 2.5, lugar: 'volta', fase: 2, cam: [-34, 8, 440], olha: 50, alvo: [16, 190, 30], empurra: [0.3, 0, 1], alto: 1.7, pesado: 1,
    c: poses(5.4, [[0.6, { ...E(40, 84, 50), ...G(-40, 84, 50), eF: -30, aF: -30, tx: 2, cx: 2, by: -5, hx: -12, ...A(0, 120, 70), cor: 1.4, abre: 0.2, eye: 2.4 }], [0.9, { ...A(0, 78, 88), abre: 0.0, cor: 0.3 }], [2.4, { ...E(34, 86, 54), ...G(-34, 86, 54), tx: 4, cx: 4, by: -7, ...A(0, 76, 88), abre: -0.14, cor: 0.15, eye: 3 }], [2.52, { ...E(66, 92, 6), ...G(-66, 92, 6), tx: -8, cx: -14, by: -2, bz: -6, abre: 3.0, cor: 9, hx: -22 }], [2.9, { abre: 2.6, cor: 5, ...A(0, 78, 88) }], [3.5, { ...A(0, 186, 84) }], [3.7, { abre: 0.9, cor: 2.4, ...A(0, 200, 50), tx: 0, cx: -2, bz: 0, ...E(54, 74, 14), ...G(-54, 74, 14) }], [4.3, { ...A(0, 196, -20), eF: 0, aF: 0 }]], false, LIVRE),
    f: (t, P) => { P.ar = t; P.sry = 22 * t + 700 * Math.pow(clamp((t - 0.6) / 1.9, 0, 1), 2); add(P, 'sy', 2 * shake(t, 1.6, 2.5, 50)); add(P, 'cz', 1.1 * shake(t, 1.6, 2.5, 40)); }, ev: [[0.6, 'pedra', 0.6], [0.95, 'puxa', 0.7], [1.3, 'puxa', 0.8], [1.65, 'puxa', 1], [2.0, 'puxa', 1.1], [2.3, 'puxa', 1.2], [2.5, 'nova', 1.6], [2.51, 'casca', 1.3], [2.52, 'golpe', 1.4, 0.14], [2.56, 'brado', 0.9]]
  },
  furia: {
    nome: 'Fúria', texto: 'Ele bate com uma, com a outra, com as duas. A estrela vem atrás, e fecha a conta.', dur: 6.4, aviso: 0.34, lugar: 'frente', fase: 2, cam: [-38, 10, 400], alvo: [0, 90, 50], empurra: [0, 0, 0.7], alto: 1.4, pesado: 1, c: {},
    f: (t, P) => { Object.assign(P, emenda(t, [[0, 'tres', 0, 1], [1.72, 'martelo', 0.22, 1.05, 0.24], [3.0, 'orbita', 0.5, 1.08, 0.35]])); }, ev: [[0.41, 'golpe', 0.9, 0.04], [0.42, 'passo', 1, 'L'], [0.80, 'golpe', 0.9, 0.04], [0.81, 'passo', 1, 'R'], [1.47, 'golpe', 1, 0.05], [2.39, 'punho', 1.4], [2.395, 'baque', 1.3], [2.4, 'golpe', 1.2, 0.1], [3.4, 'zune', 1.1], [3.76, 'rola', 1.2], [3.89, 'golpe', 1.3, 0.1], [4.1, 'rola', 1.2], [4.5, 'rola', 1]], rastro: [0.32, 0.48], rastro2: [0.70, 0.90], rastro3: [1.34, 1.66], quem: 'R', quem2: 'L', quem3: 'L'
  },
  quebra2: {
    nome: 'Sem chão', texto: 'Ela apaga por um momento. Ele olha para trás, com medo de que caia.', dur: 5.8, fase: 2, cam: [30, 3, 360], aberto: [0.95, 4.1],
    c: poses(5.8, [[0.12, { cx: -14, tx: -8, cy: -12, hx: -20, by: 0, bz: -6, cor: 4, eye: 2.4 }], [0.6, { by: -18, fRz: -24, fRp: 36, tx: 14, cx: 14, hx: 4, ...E(44, 40, 40), ...G(-50, 50, 20), ...A(6, 120, -56), cor: 0.9, abre: 0.25 }], [0.95, { by: -33, bz: -6, fRz: -36, fRp: 62, fLz: 12, brx: 14, tx: 22, cx: 20, ...E(40, 12, 46), ...G(-46, 30, 26), hx: 8, nx: 0, ...A(8, 96, -62), cor: 0.5, abre: 0.05, eye: 0.6 }], [2.6, { hy: -34, hx: -6, nx: -10, eye: 1.2, ...A(6, 92, -62), cor: 0.4 }], [4.0, { by: -33, hy: -30, tx: 22, cx: 20, ...A(8, 96, -62), cor: 0.6 }], [4.5, { hy: 0, hx: -14, cor: 2.6, eye: 2.6, ...A(0, 140, -54), abre: 0.8, by: -26 }], [5.2, { by: -2, bz: -2, fRz: -4, fRp: 0, fLz: 2, brx: 0, tx: 0, cx: -4, ...E(50, 62, 14), ...G(-50, 62, 14) }]], false, LIVRE),
    f: (t, P) => { P.ar = t; P.sry = 10 * t; const a = ease(1, 1.5, t) * (1 - ease(3.8, 4.3, t)), b = Math.sin(2 * Math.PI * t / 1.5); add(P, 'cx', -2 * a * b); add(P, 'sy', 2 * a * b); }, ev: [[0.02, 'golpe', 1.2, 0.13], [0.06, 'pedra', 1], [0.95, 'baque', 1.1], [2.2, 'suspira', 0.8], [3.6, 'suspira', 0.8], [4.5, 'brilho', 0.7], [5.1, 'passo', 1, 'R']]
  },
  queda: {
    nome: 'Posta no chão', texto: 'Ela cai de verdade, enfim. E ele, que podia deixar, corre para pegar. Depois a põe no chão, devagar. Era só isso.', dur: 17, fase: 2, cam: [34, 3, 380], fim: 1, olha: 24,
    c: poses(17, [[0.12, { cx: -14, tx: -8, cy: -10, hx: -20, bz: -6, cor: 5, eye: 2.4 }], [0.8, { by: -12, tx: 8, cx: 8, hx: 4, bz: -2, cor: 3, abre: 1.2, ...A(0, 196, -20), ...E(44, 60, 30), ...G(-44, 60, 30) }], [1.7, { ...A(0, 206, 26), abre: 0.4, cor: 1.2, hx: -26, nx: -22, tx: -2, cx: -6, by: -4, eye: 2 }], [2.0, { ...A(0, 204, 34), abre: 0.1, cor: 0.8, ...E(38, 128, 40), ...G(-38, 128, 40), gL: 0, gR: 0 }], [2.45, { ...A(0, 128, 44), abre: 0, ...E(32, 92, 42), ...G(-33, 92, 42), by: -10, fLz: 12, tx: 0, cx: -2 }], [2.62, { ...A(0, 92, 62), ...E(30, 58, 52), ...G(-30, 58, 52), by: -24, fLz: 14, fRz: -22, fRp: 34, tx: 4, cx: 4, hx: -4, nx: -10, cor: 2 }], [3.0, { ...A(0, 84, 62), ...E(30, 50, 52), ...G(-30, 50, 52), by: -33, fRz: -36, fRp: 62, bz: -6, brx: 6 }], [3.4, { ...A(0, 88, 62), ...E(30, 54, 52), ...G(-30, 54, 52), by: -32, cor: 1.4 }], [5.6, { ...A(0, 86, 62), ...E(30, 52, 52), ...G(-30, 52, 52), by: -33, hx: 6, nx: 0, eye: 1.4, cor: 1.6 }], [8.2, { ...A(0, 37, 70), ...E(33, 24, 54), ...G(-33, 24, 54), by: -34, bz: -8, brx: 16, tx: 18, cx: 16, hx: -2, nx: -8, cor: 1.4, funda: 0 }], [9.2, { ...E(33, 24, 54), ...G(-33, 24, 54), cor: 1.2 }], [10.2, { ...E(26, 66, 42), ...G(-27, 66, 42), tx: 16, cx: 18, hx: 10, nx: 6, eye: 1 }], [12.0, { ...E(25, 67, 43), ...G(-26, 67, 43), tx: 17, cx: 20, hx: 16, nx: 10, by: -34, bz: -7, brx: 16, eye: 0.4, cor: 0.7, fRz: -36, fRp: 62, fLz: 14 }], [13.4, { eye: 0, cor: 0, ...A(0, 37, 70) }], [17, { ...A(0, 37, 70), abre: 0, ...E(25, 67, 43), ...G(-26, 67, 43), tx: 17, cx: 20, hx: 17, nx: 10, by: -34, bz: -7, brx: 16, eye: 0, cor: 0, fRz: -36, fRp: 62, fLz: 14 }]], false, LIVRE),
    f: (t, P) => { P.ar = Math.min(t, 12); P.sry = 22 * Math.min(t, 2.6); P.lg = -14 * Math.min(t, 12) * ease(9, 12, t); const a = shake(t, 3.0, 8.0, 31); add(P, 'sx', 0.5 * a); add(P, 'cz', 0.7 * a); add(P, 'cx', -1.5 * ease(3, 4, t) * (1 - ease(11, 12.5, t)) * Math.sin(2 * Math.PI * t / 2.1)); P.some = 0; },
    ev: [[0.02, 'golpe', 1.2, 0.13], [0.06, 'casca', 0.8], [1.7, 'suspira', 1], [2.1, 'zune', 0.8], [2.62, 'baque', 1.2], [2.64, 'pedra', 1.2], [3.6, 'geme', 0.9], [5.6, 'suspira', 0.8], [7.0, 'geme', 0.6], [8.2, 'pousa', 1], [10.4, 'pedra', 0.5], [11.6, 'suspira', 0.9], [13.4, 'pedra', 0.8], [14.2, 'pedra', 0.5]]
  }
};
const GIRA = [[1.02, 0], [1.25, 0.14], [2.2, 0.90], [2.6, 1], [3.9, 1]];
// who flies, when it leaves, when it lands, where
const VOO = [[3, 0.94, 1.30, 4, 150], [6, 0.97, 1.42, -34, 166], [8, 1.0, 1.52, 38, 172], [2, 1.03, 1.64, 14, 192], [7, 1.06, 1.76, -16, 204]], CHUVA = Array.from({ length: 9 }, (_, i) => [i, 0.55 + 0.05 * i, 1.55 + 0.17 * ((i * 4) % 9), Math.round(74 * Math.sin(i * 2.4) * (0.35 + 0.65 * i / 8)), Math.round(122 + 62 * Math.cos(i * 2.4) * (0.35 + 0.65 * i / 8))]);
function voa(P, t, L) { for (const [i, t0, t1, x, z] of L) { if (t < t0) continue; const u = (t - t0) / (t1 - t0), q = 'l' + i, from = [0, 150 + 26 * Math.sin(i * 1.7), 24], high = L === CHUVA; P[q + 'v'] = u < 1 ? 1 : 0; if (high) { const k = ease(0, 0.55, u), d = clamp((u - 0.62) / 0.38, 0, 1); P[q + 'x'] = from[0] + (x - from[0]) * k; P[q + 'z'] = from[2] + (z - from[2]) * k; P[q + 'y'] = from[1] + (250 - from[1]) * k - 246 * d * d; } else { P[q + 'x'] = from[0] + (x - from[0]) * u; P[q + 'z'] = from[2] + (z - from[2]) * u; P[q + 'y'] = from[1] * (1 - u) + 4 * u + 90 * u * (1 - u); } P[q + 'a'] = 540 * u; } }
for (const [n, L] of [['lascas', VOO], ['chuva', CHUVA]]) { CLIPS[n].ev.push(...L.map(([, , t, x, z]) => [t, 'lasca', [x, z], 1])); CLIPS[n].ev.sort((a, b) => a[0] - b[0]); }
const DEMO = ['vigilia', 'desafio', 'passo', 'chute', 'tapa', 'reves', 'pisao', 'estrela', 'corrida', 'empurra', 'lascas', 'peso', 'quebra', 'larga', 'solto', 'andar', 'soco', 'tres', 'martelo', 'dispara', 'orbita', 'cometa', 'chuva', 'poco', 'furia', 'quebra2', 'queda'];

function raw(name, t) { const c = CLIPS[name], P = { ...REST }; for (const q in c.c) P[q] = curve(c.c[q], t); if (c.f) c.f(t, P); return P; }
function pose(name, t) { // a foot that changes place leaves the ground
  const P = raw(name, t); if (CLIPS[name].chao) return P; const h = 1 / 60, Q = raw(name, Math.min(CLIPS[name].dur, t + h)), O = raw(name, Math.max(0, t - h)), d = (q, k) => ((Q[q] || 0) - (O[q] || 0) + (Q[k] || 0) - (O[k] || 0)) / (2 * h);
  for (const f of ['fL', 'fR']) { const v = Math.hypot(d(f + 'x', 'x'), d(f + 'z', 'z')); add(P, f + 'y', Math.min(8, 0.075 * Math.max(0, v - 6))); } return P;
}
const VOLTAS = ['sry', 'srx', 'lg', 'gi'];
function crossfade(a, b, w) { if (w <= 0) return a; if (w >= 1) return b; const o = {}; for (const q of new Set([...Object.keys(a), ...Object.keys(b)])) { if (/^l\d/.test(q)) { if (b[q] !== undefined) o[q] = b[q]; continue; } const d = REST[q] || 0; let x = a[q] === undefined ? d : a[q]; const y = b[q] === undefined ? d : b[q]; if (VOLTAS.includes(q)) x = y + (((x - y + 180) % 360) + 360) % 360 - 180; o[q] = q === 'sem' ? Math.max(x, y) : x + (y - x) * w; } return o; }
const pisa = crossfade;
function emenda(t, L) { let A = null; for (let i = 0; i < L.length && (!i || t >= L[i][0]); i++) { const [at, nome, de, passo, troca] = L[i], ate = i + 1 < L.length ? L[i + 1][0] + (L[i + 1][4] || 0.2) : 1e9, Q = raw(nome, clamp(de + (Math.min(t, ate) - at) * passo, 0, CLIPS[nome].dur)); A = A ? pisa(A, Q, ease(0, troca || 0.2, t - at)) : Q; } return A; }
