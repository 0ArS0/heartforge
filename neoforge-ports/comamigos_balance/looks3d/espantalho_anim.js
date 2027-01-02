// How the Warden of the Harvest moves. No drawing here: this file is what goes to the game (with motor.js).
// Space: px, x = his left, y up, z = where he looks. A pose is a bag of channels (all 0 at rest).
// He was made to hang on a post, not to walk: one leg is the post, sharpened, and it stabs the ground; the other is a root, and it drags. He holds still like a thing,
// and what moves, moves all at once. The scythe is told where its shaft points and where its blade goes; the hand that holds it follows.
'use strict';
const REST = { eye: 1, cor: 1, sP: 90, sR: 180 };
const Rig = {
  load(d) {
    this.names = d.bones.map(b => b[0]); this.ix = {}; this.piv = {}; d.bones.forEach((b, i) => { this.ix[b[0]] = i; this.piv[b[0]] = b[2]; });
    this.softs = d.softs; this.count = d.bones.length + d.softs.reduce((a, s) => a + s.rows * s.cols, 0); this.solid = d.solid; this.grip = d.grip;
    const P = this.piv; this.tip = [-10.5, 0, -1];
    this.limb = { R: Limb.make(P, 'thR', 'shR', this.tip, [-0.22, 0, 1]), L: Limb.make(P, 'thL', 'shL', 'ftL', [0.24, 0, 1]), aL: Limb.make(P, 'upL', 'foL', 'haL'), aR: Limb.make(P, 'upR', 'foR', 'haR') };
    this.hand = M.rt(this.held(d.shaft, V.norm(V.sub(P.haR, P.foR)), [0, 0, 1]));                            // his right hand as it was sculpted, round the shaft
    this.blade = [[-44, 138 - 4 - 25, 5.5], [-36, 138 - 4 - 13, 4.5], [-22, 138 - 4 + 3, 2.5], [-8, 138 - 4 + 3, 1]]; this.shaft = [[0, 9, 0], [0, 166, 0]]; this.claws = [[20, -32, 3], [9, -38, 12], [-6, -37, 14], [-18, -29, 9]].map(q => V.add(P.haL, q));
  },
  // how deep the worst of these points is inside him, and which way is out
  inside(B, who, pts, k) { let w = null; for (const [b, p, q, r] of this.solid) if (who.includes(b)) { const a = M.at(B[b], p), ab = V.sub(M.at(B[b], q), a), n = V.dot(ab, ab) || 1; for (const x of pts) { const o = V.sub(x, V.add(a, V.mul(ab, clamp(V.dot(V.sub(x, a), ab) / n, 0, 1)))), l = V.len(o), d = r + k - l; if (d > 0.05 && (!w || d > w.d)) w = { d, n: V.mul(o, 1 / (l || 1)) }; } } return w; },
  held(shaft, fore, side) { const y = V.norm(shaft), z = V.add(fore, V.mul(side, 0.45)); return M.basis(y, V.cross(y, V.norm(V.sub(z, V.mul(y, V.dot(z, y)))))); },
  // where the shaft points (yaw to his left, pitch up) and where the blade goes: 0 = to his left, 180 = to his right, 270 = down
  aim(Y, P, R) { const a = Y * rad, b = P * rad, r = R * rad, s = [Math.sin(a) * Math.cos(b), Math.sin(b), Math.cos(a) * Math.cos(b)], h = [Math.cos(a), 0, -Math.sin(a)], u = [-Math.sin(a) * Math.sin(b), Math.cos(b), -Math.cos(a) * Math.sin(b)]; return M.basis(s, V.mul(V.add(V.mul(h, Math.cos(r)), V.mul(u, Math.sin(r))), -1)); },
  solve(P) {
    const B = {}, g = k => P[k] === undefined ? REST[k] || 0 : P[k], pv = this.piv, L = this.limb, joint = (up, name, x, y, z) => M.mul(up, M.about(pv[name], M.rot(x, y, z)));
    const root = B.root = { r: I3, t: [g('x'), g('y'), g('z')] }, turn = M.ry(g('bry')), b = M.mul(root, M.mul({ r: turn, t: [0, 0, 0] }, M.move([g('bx'), g('by'), g('bz')])));
    const hips = B.hips = joint(b, 'hips', g('brx'), 0, g('brz')), belly = B.belly = joint(hips, 'belly', g('tx'), g('ty'), g('tz')), chest = B.chest = joint(belly, 'chest', g('cx'), g('cy'), g('cz'));
    B.neck = joint(chest, 'neck', g('nx'), g('ny'), g('nz')); B.head = joint(B.neck, 'head', g('hx'), g('hy'), g('hz')); B.crop = chest; B.heart = chest;
    for (const k of ['R', 'L']) {
      const l = L[k], rest = k === 'R' ? this.tip : pv.ftL, own = M.ry(g(k + 'r')), to = V.add(V.add(M.rv(own, rest), [g(k + 'x'), g(k + 'y'), g(k + 'z')]), root.t), pole = M.rv(M.mix(own, hips.r, 0.5), M.rv(M.rz(g(k + 'e') * (k === 'L' ? 1 : -1)), l.pole));
      const F = Limb.bend(B, l, M.at(hips, l.H), to, pole, 4); if (k === 'L') { const r = M.rmul(own, M.rx(g('Lp'))); B.ftL = { r, t: V.sub(F, M.rv(r, rest)) }; }
    }
    const ground = { r: turn, t: root.t }, arm = (k, rest, off, w, el) => { const l = L['a' + k], to = V.mix(M.at(chest, V.add(rest, off)), M.at(ground, V.add(rest, off)), w), pole = M.rv(M.mix(chest.r, turn, w), M.rv(M.rz((k === 'L' ? 1 : -1) * el), l.pole)); return [l, M.at(chest, l.H), to, pole]; };
    { // the left hand, with its four sickles
      let el = g('elL'); const push = [0, 0, 0];
      for (let i = 0; i < 6; i++) {
        const [l, H, to, pole] = arm('L', pv.haL, [g('ex'), g('ey'), g('ez')], clamp(g('ew'), 0, 1), el), F = Limb.bend(B, l, H, V.add(to, push), pole, 3.5), r = M.rmul(B.foL.r, M.rot(g('eF'), g('eT'), g('eS'))); B.haL = { r, t: V.sub(F, M.rv(r, pv.haL)) };
        const e = M.at(B.foL, pv.foL); let clear = true; if (g('y') < -1) break;
        const a = this.inside(B, ['chest', 'belly'], [0.25, 0.5, 0.75, 1].map(q => V.mix(e, F, q)), 3.6), b = this.inside(B, ['head'], this.claws.flatMap(q => [M.at(B.haL, q), M.at(B.haL, V.mix(q, pv.haL, 0.45))]), 2);
        if (a) { el += 3.0 * a.d; for (let j = 0; j < 3; j++) push[j] += 0.7 * a.d * a.n[j]; clear = false; } if (b) { for (let j = 0; j < 3; j++) push[j] += 0.8 * b.d * b.n[j]; clear = false; } if (clear) break;
      }
    }
    { // the right one holds the scythe: first where the shaft goes, then the hand round it
      const [l, H, to, pole] = arm('R', this.grip, [g('ax'), g('ay'), g('az')], clamp(g('aw'), 0, 1), g('elR') + g('ve')), fly = clamp(g('voa'), 0, 1), sc = M.rmul(turn, M.rmul(M.rot(g('va'), g('vb'), g('vc')), this.aim(g('sY'), g('sP'), g('sR')))), off = V.sub(this.grip, pv.haR), side = M.rv(sc, [0, 0, 1]), free = M.rv(turn, [g('vx'), g('vy'), g('vz')]); for (let i = 0; i < 3; i++) to[i] += free[i]; let fore = V.norm(V.sub(to, M.at(chest, pv.foR))), r, F;
      const sv = M.rv(sc, [0, 1, 0])[1], dip = 1.2 - (to[1] + Math.min(sv * -53, sv * 104)); if (dip > 0 && !(g('y') < -1) && fly < 0.5) to[1] += dip;                      // the shaft stands on the ground, it does not go in
      for (let i = 0; i < 2; i++) { r = M.rmul(this.held(M.rv(sc, [0, 1, 0]), fore, side), this.hand); F = Limb.bend(B, l, H, V.sub(to, M.rv(r, off)), pole, 3.5); fore = V.norm(V.sub(F, M.at(B.foR, pv.foR))); }
      if (fly > 0) r = M.mix(r, M.rmul(B.foR.r, M.rx(-30)), fly); B.haR = { r, t: V.sub(F, M.rv(r, pv.haR)) };
      const held = M.at(B.haR, this.grip), q = pv.scythe; B.scythe = { r: sc, t: V.sub(held, M.rv(sc, q)) };
      if (fly > 0) { const f = this.aim(g('fY'), g('fP'), g('fR')), mid = [0, 96, 0], t = V.sub(V.add(root.t, [g('fx'), g('fy'), g('fz')]), M.rv(f, mid)), rr = M.mix(sc, f, fly); B.scythe = { r: rr, t: V.sub(V.mix(held, M.at({ r: f, t }, q), fly), M.rv(rr, q)) }; }
    }
    const gi = g('gi'); if (gi) { const c = V.add(root.t, [this.tip[0] + g('Rx'), 0, this.tip[2] + g('Rz')]), S = M.about(c, M.ry(gi)); for (const n in B) if (n !== 'scythe' || !(g('voa') > 0.5)) B[n] = M.mul(S, B[n]); }      // round his own post
    if (P.cai) { const w = clamp(P.cai, 0, 1), p = pv.heart, to = V.add(root.t, [g('qx') || 12, 7, g('qz') || 26]), r = M.mix(chest.r, M.rot(70, 20, 30), ease(0, 1, w)), from = M.at(B.chest, p), at = V.mix(from, to, w); at[1] = Math.max(to[1], from[1] + (to[1] - from[1]) * w * w); B.heart = { r, t: V.sub(at, M.rv(r, p)) }; }
    B.fogo = M.at(B.heart, pv.heart); return B;
  }
};

// the crows: on his shoulders until he has use for them
const NIL = { r: [0, 0, 0, 0, 0, 0, 0, 0, 0], t: [0, -60, 0] }, N_CROWS = 5;
const chance = n => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5; return s - Math.floor(s); };
const Corvos = {
  perch(i) { return Rig.piv['crow' + i]; },
  put(B, clip, t) {
    for (let i = 0; i < N_CROWS; i++) {
      const q = clip.corvos ? clip.corvos(i, t, B) : null, gone = clip.fase === 2 || q === 0;
      B['crow' + i] = q || gone ? NIL : M.mul(B.chest, M.about(this.perch(i), M.rot(this.nod(i, t), this.look(i, t), 0))); for (const n of ['voo', 'asaL', 'asaR']) B[n + i] = NIL;
      if (q) { const d = V.norm(q.f), side = V.norm(V.cross([0, 1, 0], d)), r0 = M.cols(side, V.cross(d, side), d), r = M.rmul(r0, M.rz(q.roll || 0)), b = { r, t: V.sub(q.p, M.rv(r, Rig.piv['voo' + i])) }; B['voo' + i] = b; for (const [n, s] of [['asaL', 1], ['asaR', -1]]) B[n + i] = M.mul(b, M.about(Rig.piv[n + i], M.rz(s * q.w))); }
    }
  },
  look(i, t) { const s = t * 1.1 + i * 0.37, n = Math.floor(s), a = chance(n + i * 31) * 80 - 40, b = chance(n + 1 + i * 31) * 80 - 40; return a + (b - a) * ease(0.86, 0.96, s - n); },
  nod(i, t) { const s = t * 0.7 + i * 0.61, n = Math.floor(s), f = s - n; return chance(n * 3 + i * 17) > 0.6 ? 26 * ease(0.3, 0.38, f) * (1 - ease(0.46, 0.54, f)) : 0; },
  // along a list of places [second, x, y, z], from his feet: where it is, where it looks, how it beats its wings
  along(i, t, L, B) { const at = u => [1, 2, 3].map(k => curve(L[k - 1], u)), T = L[0]; if (t <= T[0][0] || t >= T[T.length - 1][0]) return null; const w = V.add(at(t), B.root.t), v = V.sub(at(t + 0.03), at(t - 0.03)), down = clamp(-v[1] / (V.len(v) + 0.01), -1, 1), beat = Math.sin(t * (24 + 3 * i) + i * 2); return { p: w, f: [v[0], v[1] * 0.6, v[2] + 1e-4], w: down > 0.45 ? 14 + 5 * beat : 6 + 40 * beat, roll: 0 }; }
};
const path = L => [1, 2, 3].map(k => L.map(q => [q[0], q[k]]));

const Hang = {
  spring() { return { a: [0, 0, 0], v: [0, 0, 0] }; },
  reset(B) { this.h = this.spring(); this.c = this.spring(); this.last = this.v = null; this.sm = [0, 0, 0]; this.time = 0; Nets.floor = Math.min(0.8, 0.8 + B.root.t[1]); Nets.reset(B); Nets.step(B, 1 / 120, [0, 0, 0]); },
  sway(s, o, f, k, c, most, dt) { const q = [o[1] * f[2] - o[2] * f[1], o[2] * f[0] * 0.5, -o[1] * f[0]]; for (let i = 0; i < 3; i++) { s.v[i] += (q[i] * 0.16 - k * s.a[i]) * dt; s.v[i] *= Math.exp(-c * dt); s.a[i] += s.v[i] * dt; if (Math.abs(s.a[i]) > most) { s.a[i] = Math.sign(s.a[i]) * most; s.v[i] *= -0.2; } } return s.a; },
  step(B, P, dt, wind) { // the head is a sack on a rope and the crop is grass: both arrive late
    this.time += dt; const p = M.at(B.chest, [0, 96, 4]); let acc = [0, 0, 0]; if (this.last) { const v = V.mul(V.sub(p, this.last), 1 / dt); if (this.v) { acc = V.mul(V.sub(v, this.v), -1 / dt); const l = V.len(acc); if (l > 3000) acc = V.mul(acc, 3000 / l); } this.v = v; } this.last = p; this.sm = V.mix(this.sm, acc, 0.14); const f = M.rv(M.rt(B.chest.r), this.sm), T = this.time;
    const h = this.sway(this.h, [0, 8, 7], f, 210, 7, 17, dt), c = this.sway(this.c, [0, 15, -4], f, 330, 6, 20, dt), w = 1.3 * Math.sin(T * 1.9) + 0.8 * Math.sin(T * 3.3), on = (m, at, r) => M.mul(M.about(M.at(m, at), M.rmul(M.rmul(B.chest.r, r), M.rt(B.chest.r))), m);
    B.head = on(B.head, Rig.piv.head, M.rot(h[0], h[1], h[2])); B.crop = on(B.chest, Rig.piv.crop, M.rot(c[0] + w, c[1], c[2] + 0.7 * w)); Nets.floor = Math.min(0.8, 0.8 + B.root.t[1]); Nets.step(B, dt, wind);
  },
  bones(B, out) { Rig.names.forEach((n, i) => B[n] && pack(out, i, B[n])); Nets.put(B, (i, m) => pack(out, i, m)); }
};

// ------------------------------------------------------------------------------------------------ how a movement is written down
// A list of poses: [second, {channels}]. What a pose does not mention keeps going from the one before to the one after; at both ends everything is at rest.
const KEEP = { eye: 1, cor: 1 };
function poses(dur, L, loop) { const o = {}; for (const [t, p] of L) for (const q in p) (o[q] = o[q] || []).push([t, p[q]]); for (const q in o) { o[q].sort((a, b) => a[0] - b[0]); if (!loop || o[q].length === 1) { if (o[q][0][0] > 0) o[q].unshift([0, loop ? o[q][0][1] : REST[q] || 0]); if (o[q][o[q].length - 1][0] < dur) o[q].push([dur, loop ? o[q][0][1] : REST[q] || 0]); } } return o; }
const G = (x, y, z) => ({ ax: x + 37, ay: y - 53, az: z - 18, aw: 1 }), W = (Y, P, R) => ({ sY: Y, sP: P, sR: R }), E = (x, y, z) => ({ ex: x - 36, ey: y - 49, ez: z - 9, ew: 1 });      // the grip, the scythe, the left wrist: from under his feet
// The feet: [which, when it leaves, when it lands, where (x, z from rest), how high, how hard]. Where he himself goes (z) is taken off, so what is planted stays planted.
function feet(c, t, P) {
  const z = P.solto ? 0 : P.z || 0; for (const k of ['R', 'L']) {
    let x = 0, Z = 0, y = 0, p = 0; for (const [l, t0, t1, nx, nz, h] of c.pes || []) if (l === k && t > t0) { const s = clamp((t - t0) / (t1 - t0), 0, 1), e = ease(0, 1, Math.pow(s, 0.8)); if (s < 1) { y = h * Math.pow(Math.sin(Math.PI * Math.pow(s, k === 'R' ? 1.25 : 0.9)), 0.8); p = k === 'L' ? 30 * Math.sin(Math.PI * s) * (1 - 1.4 * s) : 0; } x = x + (nx - x) * e; Z = Z + (nz - Z) * e; }
    P[k + 'x'] = (P[k + 'x'] || 0) + x; P[k + 'z'] = (P[k + 'z'] || 0) + Z - z; P[k + 'y'] = (P[k + 'y'] || 0) + y; if (k === 'L') P.Lp = (P.Lp || 0) + p;
  }
}
const add = (P, c, v) => { P[c] = (P[c] || 0) + v; };
const shake = (t, a, b, f) => t > a && t < b ? Math.sin(t * f) * ease(a, a + 0.08, t) * (1 - ease(b - 0.1, b, t)) : 0;
const fall = q => { q = (q % 1 + 1) % 1; return q < 0.10 ? ease(0, 0.10, q) : 1 - ease(0.16, 0.92, q); };                     // 0 up, 1 all his weight down

// ------------------------------------------------------------------------------------------------ his walk
const PASSO = { T: 1.56, duty: 0.60, L: 36 }, CORRIDA = { T: 0.70, duty: 0.36, L: 42 };
function legs(P, g, ph, hR, hL, k) {
  for (const [l, off, h] of [['R', 0, hR], ['L', 0.5, hL]]) {
    const q = ((ph - off) % 1 + 1) % 1; let z, y = 0, p = 0;
    if (q < g.duty) { z = g.L * (0.5 - q / g.duty); if (l === 'L') p = 26 * ease(0.72, 1, q / g.duty); if (l === 'L' && p) y = p * 0.06; }
    else { const s = (q - g.duty) / (1 - g.duty); z = g.L * (ease(0, 1, l === 'R' ? Math.pow(s, 0.75) : s) - 0.5); y = h * (l === 'R' ? Math.pow(Math.sin(Math.PI * Math.pow(s, 1.5)), 0.85) : Math.sin(Math.PI * Math.pow(s, 0.8))) + (l === 'L' ? 1.5 * (1 - ease(0, 0.4, s)) : 0); p = l === 'L' ? 26 * (1 - ease(0, 0.5, s)) - 10 * ease(0.5, 0.9, s) * (1 - ease(0.92, 1, s)) : 0; }
    add(P, l + 'z', z * k); add(P, l + 'y', Math.max(0, y) * k); if (l === 'L') add(P, 'Lp', p * k);
  }
}
function walk(P, ph) { // over the post as over a stilt, then down onto the root
  const r = fall(ph), l = fall(ph + 0.5), up = Math.sin(Math.PI * clamp(((ph % 1 + 1) % 1) / 0.6, 0, 1)); legs(P, PASSO, ph, 17, 5, 1);
  add(P, 'by', -4 + 4.5 * up - 3.5 * r - 6.5 * l); add(P, 'bx', -6 * wave(ph, 0.27)); add(P, 'brz', 5.5 * wave(ph, 0.24)); add(P, 'bry', 7 * wave(ph, 0.0)); add(P, 'brx', 2 + 3 * l); add(P, 'tz', -5 * wave(ph, 0.30)); add(P, 'ty', -4 * wave(ph, 0.04)); add(P, 'tx', 5 + 4 * l); add(P, 'cz', -4.5 * wave(ph, 0.36)); add(P, 'cy', -8 * wave(ph, 0.09)); add(P, 'cx', 5 + 5 * fall(ph + 0.43));
  add(P, 'nx', -4 + 3 * fall(ph + 0.4)); add(P, 'hz', 7 * wave(ph, 0.44)); add(P, 'hx', -6 + 6 * fall(ph + 0.38)); add(P, 'hy', 3 * wave(ph, 0.1));
}
function run(P, ph) { // bent double, the scythe ploughing behind him
  const r = fall(ph), l = fall(ph + 0.5); legs(P, CORRIDA, ph, 20, 13, 1);
  add(P, 'by', -13 + 5 * wave(2 * ph, 0.42) - 2 * l); add(P, 'bx', -4 * wave(ph, 0.2)); add(P, 'brz', 5 * wave(ph, 0.2)); add(P, 'bry', 9 * wave(ph, 0.98)); add(P, 'brx', 12 + 2 * r); add(P, 'tx', 16 + 3 * wave(2 * ph, 0.1)); add(P, 'ty', -6 * wave(ph, 0.04)); add(P, 'cx', 15 + 4 * wave(2 * ph, 0.16)); add(P, 'cy', -11 * wave(ph, 0.08)); add(P, 'cz', -4 * wave(ph, 0.3));
  add(P, 'nx', -16); add(P, 'hx', -22 + 6 * wave(2 * ph, 0.24)); add(P, 'hz', 10 * wave(ph, 0.36));
}
const limp = (P, t, a) => { add(P, 'cz', 0.9 * a * Math.sin(t * 1.25)); add(P, 'brz', 0.7 * a * Math.sin(t * 1.25 + 0.5)); add(P, 'hz', 2.2 * a * Math.sin(t * 1.25 - 0.9)); };    // the wind moves him, he does not

// ------------------------------------------------------------------------------------------------ what he does
// ev = what happens when; aviso = seconds of warning before it hurts
const CLIPS = {
  vigilia: {
    nome: 'Vigília', texto: 'Um espantalho, e nada mais. Até você perceber que ele estava olhando para o outro lado.', dur: 10, loop: true, cam: [28, 4, 250],
    c: poses(10, [[0, { hx: 20, hy: 0, hz: 4, nx: 7, cx: 3, eye: 0.35, cor: 0.6, ...E(37, 46, 6), ...G(-37, 52, 17), ...W(0, 90, 180) }], [3.4, { hx: 20, hy: 2, hz: 5, nx: 7, eye: 0.35, cor: 0.6 }], [3.52, { hx: 6, hy: 26, hz: 24, nx: 2, eye: 1.7, cor: 1.3 }], [5.9, { hx: 6, hy: 26, hz: 25, nx: 2, eye: 1.7, cor: 1.2 }], [6.0, { hx: 2, hy: -24, hz: -14, nx: 0, eye: 1.9 }], [8.2, { hx: 3, hy: -24, hz: -15, nx: 0, eye: 1.5, cor: 1.1 }], [9.1, { hx: 21, hy: -3, hz: 2, nx: 7, eye: 0.4, cor: 0.6 }], [10, { hx: 20, hy: 0, hz: 4, nx: 7, cx: 3, eye: 0.35, cor: 0.6 }]], true),
    f: (t, P) => { const w = 2 * Math.PI / 10; add(P, 'cz', 1.4 * Math.sin(w * 2 * t)); add(P, 'brz', 1.0 * Math.sin(w * 2 * t + 0.5)); add(P, 'cx', 0.8 * Math.sin(w * 3 * t)); }, ev: [[3.5, 'estala', 0.7], [5.98, 'estala', 0.6]]
  },
  passo: {
    nome: 'Passo', texto: 'A estaca crava, a raiz arrasta. Você ouve as panelas antes de ver quem vem.', dur: PASSO.T * 2, loop: true, chao: PASSO.L / (PASSO.duty * PASSO.T), cam: [44, 5, 250],
    c: poses(PASSO.T * 2, [[0, { ...W(0, 86, 196), elR: 8 }]], true), f: (t, P) => { const ph = t / PASSO.T; walk(P, ph); add(P, 'az', 7 * wave(ph, 0.55)); add(P, 'ay', 3 - 2.5 * fall(ph)); add(P, 'sP', -5 * wave(ph, 0.6)); add(P, 'ez', -13 * wave(ph, 0.08)); add(P, 'ey', 2 + 2 * fall(ph + 0.4)); add(P, 'eF', -12 - 12 * wave(ph, 0.16)); },
    ev: [0, 1].flatMap(n => [[(n + 0.01) * PASSO.T, 'estaca', 0.9], [(n + 0.51) * PASSO.T, 'raiz', 1]])
  },
  corrida: {
    nome: 'Corrida', texto: 'Dobrado para a frente, a foice abrindo um sulco atrás dele. O trigo não faz barulho quando ele passa.', dur: CORRIDA.T * 4, loop: true, chao: CORRIDA.L / (CORRIDA.duty * CORRIDA.T), cam: [58, 6, 265],
    c: poses(CORRIDA.T * 4, [[0, { ...G(-44, 46, -8), ...W(14, 201, 130), ...E(44, 58, -18), eF: 30, eye: 1.7 }]], true), f: (t, P) => { const ph = t / CORRIDA.T; run(P, ph); add(P, 'sP', 2 * wave(2 * ph, 0.5)); add(P, 'ay', -3 * wave(2 * ph, 0.5)); add(P, 'ez', -9 * wave(ph, 0.1)); add(P, 'ey', 5 * wave(2 * ph, 0.5)); },
    ev: [0, 1, 2, 3].flatMap(n => [[(n + 0.01) * CORRIDA.T, 'estaca', 1.1], [(n + 0.51) * CORRIDA.T, 'raiz', 1.1]]), ara: true
  },
  desafio: {
    nome: 'Desafio', texto: 'Os corvos sabem primeiro. Depois ele abre os braços, como no dia em que o puseram ali.', dur: 6.0, cam: [-20, 1, 285],
    c: poses(6.0, [[0, { hx: 20, hz: 4, nx: 7, eye: 0.3, cor: 0.6 }], [0.55, { hx: 20, hz: 4, nx: 7, by: 0, eye: 0.3, cor: 0.6 }], [0.64, { hx: -4, hz: 27, hy: 10, nx: 0, eye: 2.6, cor: 2 }], [1.25, { hx: -3, hz: 29, hy: 10, tx: 3, cx: 4, by: -3, bx: 0 }], [1.42, { hz: -22, hy: -8, hx: -6 }],
      [1.7, { hz: -23, by: -12, tx: 12, cx: 16, cy: -12, bry: -14, ...G(-52, 44, 2), ...W(-60, 176, 120), ...E(30, 60, 24) }], [2.25, { by: -13, tx: 13, cx: 18, cy: -16, bry: -18, hz: -12, hx: -14, ...G(-56, 44, -4), ...W(-70, 190, 130) }], [2.62, { by: 2, bz: 0, tx: -6, cx: -14, cy: 0, bry: 0, hx: -18, hz: 0, nx: -8, ...G(-66, 98, 4), ...W(-88, 66, 330), ...E(66, 100, 4), eS: 62, eye: 3, cor: 3.2 }], [2.8, { tx: -8, cx: -18, nx: -12, hx: -24 }],
      [4.1, { by: 2, tx: -7, cx: -16, hx: -22, hz: 0, nx: -11, ...G(-67, 99, 3), ...W(-88, 62, 330), ...E(67, 101, 3), eS: 62, eye: 2.8, cor: 2.8 }], [4.45, { by: -12, bz: 6, tx: 14, cx: 18, nx: 2, hx: -18, hz: 9, ...G(-44, 48, 26), ...W(-30, 38, 200), ...E(44, 52, 34), eS: 20, eF: -35 }], [4.9, { by: -10, bz: 4, tx: 10, cx: 13, hx: -12, hz: 12, eye: 1.9, cor: 1.4 }]]),
    f: (t, P) => { const a = shake(t, 2.66, 4.15, 47); add(P, 'hz', 3 * a); add(P, 'hx', 2 * shake(t, 2.66, 4.15, 39)); add(P, 'cz', 1.2 * shake(t, 2.66, 4.15, 41)); add(P, 'sP', 1.5 * a); add(P, 'eS', 4 * shake(t, 2.66, 4.15, 44)); add(P, 'cz', 3 * shake(t, 0.64, 1.3, 52)); limp(P, t, 1 - ease(0.3, 0.6, t)); },
    pes: [['L', 1.45, 1.72, 7, 2, 7], ['R', 2.28, 2.6, -5, 4, 12], ['R', 4.2, 4.44, -4, 12, 14], ['L', 4.9, 5.2, 0, 0, 6], ['R', 5.3, 5.6, 0, 0, 10]],
    corvos: (i, t, B) => { const a = i * 1.257 + 0.6, p = Corvos.perch(i), r = 78 + 9 * i; return Corvos.along(i, t, DESAFIO[i] || (DESAFIO[i] = path([[0.66 + 0.05 * i, p[0], p[1], p[2]], [0.95 + 0.05 * i, p[0] * 1.7, p[1] + 34, p[2] - 24], ...[0, 1, 2, 3, 4, 5, 6].map(n => [1.35 + 0.5 * n + 0.03 * i, r * Math.sin(a + n * 0.95), 158 + 9 * Math.sin(n * 2 + i), r * Math.cos(a + n * 0.95) - 20]), [5.15 + 0.06 * i, p[0] * 1.3, p[1] + 16, p[2] + 10], [5.5 + 0.07 * i, p[0], p[1] - 6, p[2] + 3]])), B); },
    ev: [[0.62, 'estala', 1.2], [0.68, 'revoada', 1], [1.4, 'estala', 0.8], [1.72, 'raiz', 1], [1.9, 'ara'], [2.1, 'ara'], [2.3, 'ara'], [2.6, 'estaca', 1], [2.66, 'brado', 1], [4.44, 'estaca', 1.2], [5.2, 'raiz', 0.7], [5.6, 'estaca', 0.8]]
  },
  rastelo: {
    nome: 'Rastelo', texto: 'Quase sem aviso. Quatro foices no lugar dos dedos, e o braço chega mais longe do que parece.', dur: 1.45, aviso: 0.36, lugar: 'frente', cam: [-36, 6, 225], alvo: [4, 70, 60], empurra: [-0.7, 0, 0.45], mao: true,
    c: poses(1.45, [[0.27, { bry: 16, ty: 8, cy: 22, cx: 4, tx: 4, by: -8, bx: 4, bz: -4, hy: -28, hz: 10, ...E(66, 82, 4), elL: 30, eS: 40, eF: -14, ...G(-46, 56, 10), ...W(-20, 80, 190), eye: 2.2 }], [0.33, { cy: 25, eS: 46 }], [0.43, { bry: -6, ty: -4, cy: -8, cx: 16, tx: 14, by: -19, bz: 10, bx: 0, hy: 4, hz: -6, ...E(28, 34, 50), eS: 14, eF: -38, elL: 20 }], [0.50, { bry: -16, ty: -10, cy: -24, cx: 15, tx: 14, by: -19, bz: 11, hy: 22, ...E(-12, 29, 44), eS: -14, eF: -34 }], [0.64, { cy: -28, bry: -18, ...E(-24, 33, 34), eS: -22, eF: -20 }], [0.95, { by: -7, cx: 8, tx: 7, hx: -6 }]]),
    f: () => {}, pes: [['L', 0.20, 0.42, 3, 15, 9], ['L', 0.95, 1.2, 0, 0, 5]], ev: [[0.37, 'corte', 0.9], [0.42, 'raiz', 1], [0.46, 'golpe', 0.9, 0.06], [0.50, 'lamina', 0.6], [1.2, 'raiz', 0.5]], rastro: [0.36, 0.60]
  },
  estocada: {
    nome: 'Estaca', texto: 'Levanta a perna que não é perna e crava. Para quem achou que embaixo dele era seguro.', dur: 1.5, aviso: 0.40, lugar: 'frente', cam: [-58, 5, 220], alvo: [-8, 52, 50], empurra: [0, 0, 0.9], pe: true,
    c: poses(1.5, [[0.30, { bx: 7, by: -4, bz: -7, brx: -10, tx: -4, cx: -6, cy: -10, hx: 10, hz: -14, Rx: 3, Ry: 36, Rz: 12, Re: 10, ...G(-50, 64, 2), ...W(-40, 74, 200), ...E(46, 62, 20), eS: 26 }], [0.37, { Ry: 38, Rz: 9, bz: -8 }], [0.45, { bx: 0, by: -19, bz: 12, brx: 8, tx: 14, cx: 14, cy: 8, hx: -4, hz: 8, Rx: 2, Ry: 0, Rz: 48, Re: 0 }], [0.72, { by: -18, bz: 12, tx: 15, cx: 15, Ry: 0, Rz: 48, Rx: 2 }], [0.95, { bx: 4, by: -8, bz: 2, tx: 4, cx: 4, Ry: 12, Rz: 26 }], [1.15, { by: -6, Ry: 0, Rz: 0, Rx: 0 }]]),
    f: (t, P) => { add(P, 'bz', 0.8 * shake(t, 0.46, 0.7, 60)); add(P, 'cx', 1.2 * shake(t, 0.46, 0.7, 55)); }, ev: [[0.28, 'estala', 0.5], [0.45, 'crava', 1, 0.07], [0.455, 'golpe', 0.9, 0.02], [0.78, 'arranca', 0.5], [1.15, 'estaca', 0.7]], rastro: [0.37, 0.47]
  },
  cabo: {
    nome: 'Cabo', texto: 'A foice fica para trás. O que vem é a outra ponta, de ferro, no seu peito.', dur: 1.35, aviso: 0.34, lugar: 'frente', cam: [-62, 6, 235], alvo: [-10, 92, 30], empurra: [0, 0, 1], ponta: true,
    c: poses(1.35, [[0.26, { bry: -14, cy: -20, ty: -8, by: -8, bz: -7, tx: 4, cx: 4, hy: 30, ...G(-42, 62, -14), ...W(0, 168, 180), elR: 20, ...E(28, 62, 34), eF: -20, eye: 2 }], [0.32, { bz: -9, ...G(-43, 62, -17) }], [0.40, { bry: 10, cy: 20, ty: 8, by: -18, bz: 14, tx: 14, cx: 16, hy: -24, ...G(-26, 46, 52), ...W(3, 153, 180), ...E(50, 58, -8) }], [0.54, { bz: 13, cy: 19, ...G(-26, 46, 50), ...W(3, 153, 180) }], [0.85, { by: -7, tx: 6, cx: 6 }]]),
    f: () => {}, pes: [['L', 0.18, 0.40, 2, 20, 9], ['L', 0.85, 1.1, 0, 0, 5]], ev: [[0.35, 'corte', 0.7], [0.40, 'raiz', 1], [0.405, 'golpe', 0.9, 0.06], [1.1, 'raiz', 0.5]], rastro: [0.33, 0.44]
  },
  ceifa: {
    nome: 'Ceifa', texto: 'O gesto de quem passou a vida no campo. O que fica de pé na frente dele, cai.', dur: 2.5, aviso: 0.82, lugar: 'frente', cam: [-30, 12, 290], alvo: [-4, 102, 110], empurra: [0.95, 0, 0.1],
    c: poses(2.5, [[0.46, { bry: -20, ty: -10, cy: -24, tx: 8, cx: 8, by: -10, bx: -4, bz: -5, hy: 40, hx: -8, hz: -8, ...G(-62, 58, 4), ...W(-104, 10, 352), ...E(30, 62, 34), eF: -20, eye: 2 }], [0.76, { bry: -24, cy: -28, hy: 44, by: -12, ...G(-62, 56, 0), ...W(-116, 6, 356) }], [0.90, { bry: 2, ty: 0, cy: 2, tx: 16, cx: 15, by: -16, bx: 0, bz: 7, hy: 0, hx: -14, ...G(-36, 42, 46), ...W(-12, -13, 360), ...E(50, 62, 2), eF: 0 }], [1.00, { bry: 18, ty: 10, cy: 24, by: -15, bz: 8, hy: -26, ...G(-2, 44, 52), ...W(56, -11, 360), ...E(46, 66, -16) }], [1.16, { bry: 23, ty: 12, cy: 30, cx: 12, hy: -40, ...G(12, 50, 46), ...W(92, -2, 366), ...E(44, 66, -20) }], [1.55, { bry: 20, cy: 26, by: -11, hy: -36, ...G(12, 52, 44), ...W(94, 4, 366), ...E(44, 64, -18) }]]),
    f: () => {}, pes: [['L', 0.66, 0.90, 4, 20, 9], ['R', 1.62, 1.86, -2, 6, 12], ['L', 1.95, 2.2, 0, 0, 6], ['R', 2.22, 2.42, 0, 0, 6]], ev: [[0.84, 'zune', 1], [0.90, 'raiz', 1.1], [0.91, 'golpe', 1.05, 0.085], [0.92, 'ceifa'], [1.86, 'estaca', 0.8], [2.2, 'raiz', 0.5]], rastro: [0.79, 1.14]
  },
  reves: {
    nome: 'Ceifa e revés', texto: 'A foice vai, para, e você respira. Era para isso que ele esperava.', dur: 3.5, aviso: 0.62, lugar: 'frente', cam: [-30, 12, 290], alvo: [6, 104, 110], empurra: [-0.95, 0, 0.1],
    f: (t, P) => { Object.assign(P, emenda(t, [[0, 'ceifa', 0.12, 1], [1.02, 'ceifa', 1.14, 0.02]])); const w = t > 1.02 ? 1 : 0; if (w) { const u = poseDe(REVES, t); for (const q in u) P[q] = u[q]; } },
    pes: [], ev: [[0.72, 'zune', 1], [0.78, 'raiz', 1.1], [0.79, 'ceifa'], [1.66, 'estaca', 1.1], [1.64, 'zune', 1.1], [1.71, 'golpe', 1.1, 0.09], [1.73, 'ceifa'], [2.8, 'raiz', 0.6], [3.1, 'estaca', 0.6]], rastro: [0.67, 1.0], rastro2: [1.56, 1.9]
  },
  debulha: {
    nome: 'Debulha', texto: 'A foice sobe até sumir atrás do chapéu. Ela desce, entra na terra, e volta trazendo quem estiver no caminho.', dur: 3.9, aviso: 1.14, lugar: 'frente', cam: [-64, 8, 300], alvo: [-32, 110, 40], empurra: [0, 0, 0.3], alto: 1.5, pesado: 1,
    c: poses(3.9, [[0.5, { by: -4, tx: -4, cx: -6, cy: -8, hx: -10, ...G(-40, 92, 18), ...W(0, 112, 262), ...E(40, 66, 30), eF: -30, eye: 2 }], [0.98, { by: 2, bz: -4, tx: -9, cx: -15, cy: -10, hx: -2, nx: -4, ...G(-38, 118, 4), ...W(0, 146, 270), ...E(44, 78, 30) }], [1.10, { bz: -5, cx: -17, ...G(-38, 119, 1), ...W(0, 152, 270) }], [1.20, { by: -8, bz: 4, tx: 8, cx: 8, hx: -10, ...G(-36, 96, 44), ...W(0, 72, 270) }], [1.28, { by: -23, bz: 13, tx: 22, cx: 23, cy: 4, hx: -24, nx: -8, ...G(-34, 46, 56), ...W(0, -14, 270), ...E(54, 62, -14), eF: 0 }], [1.98, { by: -22, bz: 11, tx: 22, cx: 24, cy: 4, hx: -18, hz: 10, ...G(-34, 46, 55), ...W(0, -14, 270), ...E(52, 60, -10) }],
      [2.10, { by: -18, bz: -2, tx: 8, cx: 6, cy: -12, ...G(-38, 54, 26), ...W(-2, -6, 274) }], [2.24, { by: -12, bz: -12, brx: -5, tx: -2, cx: -6, cy: -18, hx: 4, hz: -8, ...G(-44, 60, -2), ...W(-8, 12, 280) }], [2.6, { by: -11, bz: -8, brx: -2, tx: 2, cx: 2, ...G(-44, 58, 4), ...W(-8, 30, 260) }]]),
    f: (t, P) => { add(P, 'sP', 1.2 * shake(t, 0.62, 1.1, 44)); add(P, 'bz', 1.6 * shake(t, 1.45, 2.0, 30)); add(P, 'cx', 1.8 * shake(t, 1.45, 2.0, 30)); add(P, 'hz', 5 * shake(t, 1.45, 2.05, 26)); },
    pes: [['R', 0.35, 0.66, -4, -8, 10], ['L', 1.04, 1.27, 5, 24, 12], ['R', 2.5, 2.76, -2, 4, 12], ['L', 2.95, 3.25, 0, 0, 7], ['R', 3.35, 3.6, 0, 0, 7]], ev: [[0.66, 'estaca', 0.8], [1.18, 'zune', 1.2], [1.28, 'enterra', 1.3, 0.12], [1.285, 'golpe', 1.3, 0.02], [2.08, 'arranca', 1.3], [2.1, 'puxa', 1], [2.76, 'estaca', 0.9], [3.25, 'raiz', 0.6], [3.6, 'estaca', 0.6]], rastro: [1.13, 1.30]
  },
  roda: {
    nome: 'Colheita', texto: 'Gira em cima da própria estaca, com a foice rente ao chão. Recuar é o que ele quer. Pule.', dur: 4.1, aviso: 1.30, lugar: 'volta', cam: [-34, 20, 360], alvo: [20, 96, 120], empurra: [0.9, 0, 0.3], alto: 1.3, pesado: 1,
    c: poses(4.1, [[0.6, { by: -15, bx: -6, bry: -22, ty: -12, cy: -26, tx: 10, cx: 10, hy: 42, hx: -10, ...G(-58, 46, 2), ...W(-104, -2, 356), ...E(40, 66, 32), eF: -20 }], [1.20, { by: -19, bx: -8, bry: -26, cy: -30, hy: 46, gi: -16, ...G(-60, 44, -2), ...W(-112, -6, 358), ...E(44, 70, 30), eye: 2.6, cor: 2 }], [1.34, { gi: 24, by: -17, bx: -10, bry: -4, ty: 0, cy: -4, tx: 12, cx: 10, hy: 10, ...G(-44, 38, 42), ...W(-24, -12, 360), ...E(56, 74, -14), eS: 30, Lx: 12, Ly: 15, Lz: -14, Lp: 20 }], [2.02, { gi: 346, by: -16, bx: -10, ...G(-42, 38, 44), ...W(-18, -12, 360), ...E(58, 76, -16), eS: 34, Lx: 14, Ly: 16, Lz: -16, Lp: 24, hy: 8 }], [2.30, { gi: 372, by: -19, bry: 10, cy: 14, hy: -16, Ly: 0, Lp: 0, Lx: 8, Lz: 6, ...G(-10, 44, 50), ...W(44, -8, 362), ...E(50, 66, -14), eS: 10 }], [2.62, { gi: 360, by: -17, bry: 14, cy: 20, hy: -24, Ly: 0, Lx: 8, Lz: 6, ...G(4, 48, 48), ...W(74, 0, 364) }], [3.05, { gi: 360, by: -11 }]]),
    f: (t, P) => { if (t > 3.05) P.gi = 360; if (t > 3.9) P.gi = 360; add(P, 'sP', 1.0 * shake(t, 0.7, 1.2, 46)); add(P, 'by', 0.7 * shake(t, 0.7, 1.2, 50)); },
    pes: [], ev: [[0.5, 'estala', 0.8], [1.24, 'crava', 0.6], [1.30, 'zune', 1.2], [1.48, 'golpe', 1.25, 0.08], [1.5, 'ceifa'], [1.70, 'zune', 1.1], [1.75, 'ceifa'], [2.0, 'zune', 0.9], [2.28, 'raiz', 1.3], [3.5, 'raiz', 0.6]], rastro: [1.24, 2.35], volta: true
  },
  lanca: {
    nome: 'Foice ao vento', texto: 'De longe. Ele larga a foice, e ela vai sozinha. Conte até dois antes de se levantar.', dur: 3.7, aviso: 0.98, lugar: 'longe', cam: [-42, 13, 380], olha: 60, alvo: [4, 196, 70], empurra: [0.6, 0, 0.8],
    c: poses(3.7, [[0.5, { bry: -22, ty: -12, cy: -26, tx: 4, cx: 2, by: -9, bz: -8, hy: 46, hx: -8, ...G(-64, 72, -2), ...W(-116, 14, 358), ...E(18, 70, 44), eF: -40 }], [0.86, { bry: -27, cy: -32, bz: -10, hy: 52, ...G(-64, 72, -6), ...W(-132, 12, 360), ...E(16, 72, 46) }], [0.93, { ...G(-62, 62, 34), ...W(-70, 8, 360), ...E(40, 66, 30) }], [1.00, { bry: 8, ty: 4, cy: 10, tx: 15, cx: 16, by: -14, bz: 12, hy: -4, hx: -14, ...G(-34, 58, 58), ...W(-8, 2, 360), ...E(54, 62, -10), eF: 0 }], [1.14, { bry: 20, ty: 10, cy: 24, hy: -26, ...G(0, 56, 54) }], [1.6, { bry: 6, cy: 6, ty: 2, tx: 8, cx: 8, by: -10, bz: 5, hy: -6, hx: -6, hz: 14, ...G(-30, 66, 44), ...E(48, 54, 10) }], [2.28, { bry: -4, cy: -10, tx: 2, cx: 0, by: -8, bz: 2, hy: 10, hz: -8, ...G(-48, 78, 36), ...W(-20, 4, 360) }], [2.42, { bry: -20, cy: -26, ty: -10, by: -13, bz: -8, hy: 34, ...G(-60, 62, 4), ...W(-96, 8, 360) }], [2.75, { bry: -18, cy: -20, by: -10, hy: 30, ...G(-58, 60, 6), ...W(-100, 20, 340) }]]),
    f: (t, P) => { const u = clamp((t - 1.0) / 1.30, 0, 1), s = Math.sin(Math.PI * Math.pow(u, 0.92)); P.voa = ease(0.98, 1.02, t) * (1 - ease(2.27, 2.33, t)); P.fx = -28 - 20 * u + 52 * Math.sin(Math.PI * u) * (1 - 0.3 * u); P.fz = 86 - 24 * u + 168 * s; P.fy = 58 - 38 * ease(0, 0.28, u) + 48 * ease(0.74, 1, u); P.fY = -4 + 1424 * u; P.fP = 2 - 2 * Math.sin(Math.PI * u) + 2 * u; P.fR = 360; },
    pes: [['L', 0.74, 1.0, 4, 20, 10], ['L', 1.7, 1.95, 2, 4, 6], ['R', 2.34, 2.56, -5, -8, 10], ['L', 2.95, 3.2, 0, 0, 5], ['R', 3.3, 3.5, 0, 0, 6]], ev: [[0.94, 'zune', 1.2], [1.0, 'raiz', 1.1], [1.02, 'solta', 1], [1.25, 'gira', 1], [1.46, 'golpe', 1.0, 0.04], [1.5, 'gira', 1], [1.75, 'gira', 1], [2.0, 'gira', 1], [2.3, 'pega', 1], [2.56, 'estaca', 1], [3.2, 'raiz', 0.5]], voa: [1.0, 2.3]
  },
  corvos: {
    nome: 'Corvos', texto: 'Ele aponta. Não parece grande coisa, até o bando fechar as asas.', dur: 4.6, aviso: 1.35, lugar: 'longe', cam: [-38, 8, 350], olha: 50, alvo: [0, 150, 120], empurra: [0.2, 0, 0.9],
    c: poses(4.6, [[0.42, { by: -3, tx: -3, cx: -8, cy: 14, hx: -8, hz: 12, ...E(48, 118, 14), eS: 18, eF: -10, elL: -20, ...G(-46, 50, 4), ...W(-20, 84, 190), eye: 2.4, cor: 1.8 }], [0.92, { cx: -10, hz: 16, ...E(48, 120, 10) }], [1.10, { by: -11, bz: 8, tx: 10, cx: 12, cy: -16, bry: -8, hx: -12, hz: -6, ...E(14, 76, 60), eF: -58, eS: 0, elL: 10 }], [2.9, { by: -10, bz: 7, tx: 10, cx: 12, cy: -15, bry: -8, hx: -10, hz: 6, ...E(14, 78, 59), eF: -56 }], [3.3, { by: -6, cy: 4, ...E(36, 64, 26), eF: -20, hx: 4 }]]),
    f: (t, P) => { add(P, 'eF', 5 * shake(t, 1.15, 2.9, 23)); add(P, 'hz', 3 * shake(t, 1.15, 2.9, 31)); }, pes: [['L', 0.88, 1.1, 3, 14, 8], ['L', 3.2, 3.5, 0, 0, 6]],
    corvos: (i, t, B) => { const p = Corvos.perch(i), d = 1.5 + 0.30 * i, x = [-3, 14, -16, 6, -7][i], z = [150, 138, 158, 168, 146][i], a = i * 1.257; return Corvos.along(i, t, BANDO[i] || (BANDO[i] = path([[0.44 + 0.06 * i, p[0], p[1], p[2]], [0.75 + 0.05 * i, p[0] * 1.3, p[1] + 34, p[2] + 8], [1.1, 46 * Math.sin(a), 176, 46 * Math.cos(a) + 20], [d - 0.28, x * 2.4, 148, z - 62], [d, x, 17, z], [d + 0.22, x * 0.5 - 6, 34, z + 52], [d + 0.55, x * 3 + 30, 118, z + 40], [d + 1.05, (i - 2) * 30, 168, 40], [4.05 + 0.06 * i, p[0] * 1.2, p[1] + 14, p[2] + 14], [4.32 + 0.05 * i, p[0], p[1] - 6, p[2] + 3]])), B); },
    ev: [[0.46, 'revoada', 1], [0.6, 'grasna', 1], [1.1, 'raiz', 1.1], [1.1, 'grasna', 0.9], ...[0, 1, 2, 3, 4].flatMap(i => [[1.5 + 0.3 * i, 'corvo', [[-3, 14, -16, 6, -7][i], [150, 138, 158, 168, 146][i]], 1], ...(i % 2 ? [] : [[1.3 + 0.3 * i, 'asas', 0.8]])]), [1.52, 'golpe', 0.8, 0.03], [3.5, 'raiz', 0.5], [3.7, 'revoada', 0.5]]
  },
  some: {
    nome: 'Semeado', texto: 'Fica reto, fecha os braços e a terra o engole. Não olhe para onde ele estava.', dur: 1.75, aviso: 0, cam: [-30, 8, 270],
    c: poses(1.75, [[0.34, { by: -14, tx: 10, cx: 12, hx: 8, ...G(-28, 52, 26), ...W(0, 90, 180), ...E(30, 58, 26), eF: -20 }], [0.56, { by: 3, tx: -2, cx: -3, hx: -8, y: 5, gi: 20, ...G(-26, 74, 18), ...E(24, 74, 18), eF: 0 }], [0.66, { y: 2, gi: 50 }], [1.55, { by: 3, tx: -2, cx: -3, y: -196, gi: 560, hx: 14, ...G(-26, 74, 18), ...W(0, 90, 180), ...E(24, 74, 18) }], [1.75, { by: 3, tx: -2, cx: -3, y: -200, gi: 560, hx: 14, ...G(-26, 74, 18), ...W(0, 90, 180), ...E(24, 74, 18) }]]),
    f: (t, P) => { const a = ease(0.38, 0.56, t); add(P, 'Lx', -10 * a); add(P, 'Lz', 2 * a); add(P, 'Ly', -2 * a); }, pes: [], ev: [[0.56, 'estala', 0.8], [0.64, 'crava', 1.1], [0.72, 'cava', 1], [0.95, 'cava', 1], [1.2, 'cava', 0.9], [1.45, 'cava', 0.6]], terra: [0.6, 1.5]
  },
  brota: {
    nome: 'Brota', texto: 'A mão sai primeiro. O resto vem junto, com a foice já no meio do caminho.', dur: 2.5, aviso: 0.62, lugar: 'frente', cam: [-34, 8, 265], alvo: [2, 66, 70], empurra: [-0.5, 0, 0.8], alto: 1.4, pesado: 1, mao: true,
    c: poses(2.5, [[0, { y: -200, gi: -120, ...E(30, 138, 14), eS: 8, eF: 168, by: 3, hx: 10, ...G(-34, 58, 4), ...W(0, 90, 180), Lx: -10 }], [0.12, { y: -120, gi: -90 }], [0.40, { y: 7, gi: 0, by: 3, tx: -6, cx: -10, cy: 16, hx: -12, ...E(38, 138, 12), eS: 10, eF: 150, ...G(-50, 60, 0), ...W(-30, 78, 190), eye: 3, cor: 2.4, Lx: -8, Ly: 0 }], [0.46, { Ly: 7 }], [0.52, { y: 0, by: -2, bz: -3, cx: -12, cy: 18, ...E(40, 136, 8), eF: 140, Lx: 2, Ly: 5 }], [0.66, { Ly: 0 }], [0.66, { by: -23, bz: 14, tx: 22, cx: 21, cy: -14, hx: -18, hy: 8, ...E(8, 32, 56), eF: -24, eS: -6, Lx: 4 }], [0.78, { by: -23, bz: 13, cy: -20, ...E(-4, 27, 46), eF: -6 }], [1.2, { by: -16, bz: 9, tx: 15, cx: 15, cy: -15, hx: -12, ...E(0, 34, 42), eF: -10 }]]),
    f: (t, P) => { if (t > 2.4) P.gi = 0; }, pes: [['L', 0.5, 0.66, 2, 20, 8], ['R', 1.4, 1.65, -2, 6, 10], ['L', 1.75, 2.0, 0, 0, 6], ['R', 2.1, 2.35, 0, 0, 7]], ev: [[0.03, 'brota', 1], [0.16, 'cava', 1.1], [0.40, 'estala', 1], [0.42, 'brado', 0.6], [0.58, 'corte', 1.1], [0.66, 'raiz', 1.4], [0.665, 'golpe', 1.2, 0.09], [0.72, 'lamina', 0.9], [1.65, 'estaca', 0.8], [2.0, 'raiz', 0.5]], rastro: [0.54, 0.78], terra: [0, 0.5]
  },
  quebra: {
    nome: 'Guarda quebrada', texto: 'Uma corda cede, depois as outras. Ele se segura na foice, e a espiga fica ao alcance da mão.', dur: 6.8, aberto: [1.15, 4.9], cam: [-52, 6, 235],
    c: poses(6.8, [[0.12, { bz: -8, brx: -6, cx: -14, cy: -12, hx: -26, hz: 18, by: -2, eye: 2.4, cor: 3.4, ...E(58, 80, -8), eS: 30 }], [0.5, { bz: -5, by: -10, cx: 4, cy: 10, tx: 6, hx: 14, hz: -16, bx: 4, ...G(-40, 60, 30), ...W(-6, 88, 186), ...E(50, 52, 14), eye: 0.9 }], [1.1, { by: -33, bz: 8, bx: -4, brz: 5, brx: 6, tx: 18, cx: 16, cy: 10, cz: -8, hx: 20, hz: -14, nx: 10, ...G(-36, 66, 48), ...W(-4, 92, 190), ...E(40, 22, 32), eS: 14, eF: -14, eye: 0.45, cor: 3 }], [1.3, { by: -30, tx: 19, cx: 18, hx: 27, hz: -18 }], [4.7, { by: -31, bz: 8, bx: -4, brz: 5, brx: 6, tx: 19, cx: 18, cy: 10, cz: -8, hx: 26, hz: -16, nx: 10, ...G(-36, 66, 48), ...W(-4, 92, 190), ...E(40, 22, 32), eS: 14, eF: -14, eye: 0.45, cor: 2.8 }], [5.2, { by: -24, hx: -4, hz: 14, nx: 0, eye: 2.4, cx: 10, tx: 14 }], [5.7, { by: -6, bz: 0, bx: 0, brz: 0, brx: 0, tx: -3, cx: -8, cy: 0, cz: 0, hx: -14, hz: -6, ...E(46, 56, 12), ...G(-42, 64, 22), ...W(0, 86, 180), cor: 1.4 }]]),
    f: (t, P) => { const a = ease(1.3, 1.7, t) * (1 - ease(4.5, 4.9, t)), b = Math.sin(2 * Math.PI * (t - 1.3) / 1.3); add(P, 'by', 0.9 * a * b); add(P, 'cx', -2 * a * b); add(P, 'hz', 5 * a * Math.sin(2 * Math.PI * (t - 1.3) / 2.1)); add(P, 'cor', 0.9 * a * b); add(P, 'ay', -0.8 * a * b); },
    pes: [['L', 0.2, 0.46, 4, -12, 7], ['R', 0.55, 1.05, -9, 16, 8], ['L', 0.62, 1.1, 10, -16, 3], ['R', 5.25, 5.55, -2, 4, 10], ['L', 5.6, 5.9, 0, 0, 6], ['R', 6.1, 6.4, 0, 0, 7]], ev: [[0.02, 'golpe', 1.2, 0.13], [0.03, 'parte', 1], [0.46, 'raiz', 1.1], [0.62, 'parte', 0.7], [1.06, 'tomba', 0.9], [1.08, 'estaca', 1], [2.4, 'estala', 0.35], [3.7, 'estala', 0.35], [5.15, 'estala', 1], [5.3, 'brado', 0.5], [5.55, 'estaca', 1.1], [5.9, 'raiz', 0.9]]
  },
  queda: {
    nome: 'A seara é dele', texto: 'O fim. Ele volta para o lugar onde o puseram, abre os braços e deixa o fogo terminar. A espiga fica.', dur: 13.5, cam: [30, 5, 265], fim: 1,
    c: poses(13.5, [[0.12, { bz: -8, cx: -14, cy: -10, hx: -24, hz: 16, by: -2, eye: 2.4, cor: 4, ...E(58, 82, -8), eS: 30 }], [0.7, { bz: -3, by: -9, cx: 8, tx: 6, cy: 10, hx: 12, hz: -14, ...E(32, 76, 32), eF: 10, eye: 1, cor: 2.4 }], [1.5, { by: -12, bx: -5, tx: 14, cx: 16, cy: -6, hx: 14, hz: 10, ...E(34, 72, 34), ...G(-44, 50, 22), ...W(-14, 76, 190) }], [2.1, { by: -16, bx: 4, tx: 16, cx: 18, cy: 8, hz: -14, ...G(-50, 42, 22) }], [2.9, { by: -26, bx: 0, bz: 2, tx: 18, cx: 20, cy: 0, hx: 22, hz: 4, nx: 8, ...G(-46, 40, 20), ...E(42, 46, 32), eF: 4, eye: 0.5, cor: 1.6 }], [3.9, { by: -26, tx: 18, cx: 20, hx: 22, hz: 2, nx: 8 }], [4.6, { by: -12, tx: 4, cx: 4, hx: -6, hz: 0, nx: 0, ...E(40, 66, 24), ...G(-44, 66, 20), eF: 0, eye: 1.4, cor: 2.2 }], [5.7, { by: 1, bz: 0, tx: -3, cx: -5, cy: 0, hx: -8, ...E(70, 92, 2), eS: 66, ...G(-72, 98, 2), eye: 1.2, cor: 2.6 }], [6.6, { by: 1, tx: -2, cx: -3, hx: -4, hz: 0, nx: 0, ...E(71, 92, 1), eS: 62, ...G(-73, 98, 1), eye: 1.0, cor: 2.2 }], [7.5, { tx: 1, cx: 4, hx: 24, hz: 7, nx: 9, eye: 0, cor: 1.3 }], [13.5, { by: 1, tx: 1, cx: 4, hx: 25, hz: 7, nx: 9, ...E(71, 91, 1), eS: 60, ...G(-73, 97, 1), eye: 0, cor: 0.8 }]]),
    f: (t, P) => { const q = ease(2.15, 2.75, t), y = 1 - (1 - q) * (1 - q); P.voa = ease(2.12, 2.2, t); P.fx = -58 - 12 * q; P.fz = 52 + 24 * q; P.fY = -30 - 14 * q; P.fP = 80 - 80 * Math.pow(clamp((t - 2.15) / 0.62, 0, 1), 1.7); P.fy = 3.5 + 88 * Math.sin(P.fP * Math.PI / 180); P.fR = 180; const a = ease(3.0, 3.3, t) * (1 - ease(4.0, 4.4, t)), b = Math.sin(2 * Math.PI * t / 1.5); add(P, 'by', 0.9 * a * b); add(P, 'cx', -2 * a * b); P.some = ease(8.0, 11.2, t); P.cai = clamp((t - 10.0) / 0.55, 0, 1); limp(P, t, ease(7.5, 8.5, t) * 1.4); },
    pes: [['L', 0.25, 0.52, 3, -12, 7], ['R', 1.05, 1.35, -5, 8, 9], ['L', 1.7, 2.0, 8, 4, 6], ['R', 2.4, 2.85, -4, 15, 4], ['R', 4.3, 4.7, 0, 0, 9], ['L', 4.9, 5.3, 0, 0, 6]],
    corvos: (i, t, B) => { const a = i * 1.257 + 0.4, r = 92 + 11 * i; const V0 = 4.6 + 0.16 * i, V1 = 6.9 + 0.14 * i, p = Corvos.perch(i); if (t < V0) return 0; /* they fled the fire; when he opens his arms for the last time, they come back */ if (t < V1) return Corvos.along(i, t, VOLTA[i] || (VOLTA[i] = path([[V0, 620 * Math.sin(a - 1.5), 420, 620 * Math.cos(a - 1.5)], [V0 + 0.9, 210 * Math.sin(a - 0.7), 236, 210 * Math.cos(a - 0.7)], [V0 + 1.6, 84 * Math.sin(a), 176, 84 * Math.cos(a)], [V1 - 0.25, p[0] * 1.3, p[1] + 20, p[2] + 6], [V1, p[0], p[1] - 4, p[2] + 2]])), B) || 0; return t < 8.2 + 0.12 * i ? null : t > 12.6 ? 0 : Corvos.along(i, t, ADEUS[i] || (ADEUS[i] = path([[8.2 + 0.12 * i, ...Corvos.perch(i)], ...[0, 1, 2, 3, 4, 5].map(n => [8.7 + 0.7 * n + 0.1 * i, r * (1 + n * 0.22) * Math.sin(a + n * 1.0), 128 + 30 * n, r * (1 + n * 0.22) * Math.cos(a + n * 1.0) - 20]), [13.4, 900 * Math.sin(a + 6), 620, 900 * Math.cos(a + 6)]])), B); },
    ev: [[0.02, 'golpe', 1.2, 0.13], [0.04, 'parte', 1.1], [0.52, 'raiz', 1], [1.35, 'estaca', 1], [2.0, 'raiz', 1], [2.14, 'solta', 0.5], [2.76, 'lamina', 1.2], [2.88, 'tomba', 0.9], [4.3, 'estala', 0.7], [4.7, 'estaca', 0.9], [5.3, 'raiz', 0.7], [5.6, 'estala', 1.0], [5.9, 'grasna', 0.7], [6.6, 'asas', 0.9], [6.95, 'asas', 0.8], [7.3, 'estala', 0.8], [7.9, 'acende', 0.8], [8.25, 'revoada', 1], [10.55, 'pousa', 1]]
  }
};
const DESAFIO = [], BANDO = [], ADEUS = [], VOLTA = [];
const REVES = poses(3.5, [[1.02, { bry: 23, ty: 12, cy: 30, tx: 14, cx: 12, by: -15, bx: 0, bz: 8, hy: -40, hx: -12, hz: 0, ...G(12, 50, 46), ...W(92, -2, 366), ...E(44, 66, -20), eF: 0, eye: 2.2, cor: 1.4, elR: 0, Lx: 4, Lz: 20, Ly: 0, Rx: 0, Rz: 0, Ry: 0, Lp: 0 }], [1.22, { bry: 26, cy: 34, by: -17, hy: -44, ...G(16, 52, 44), ...W(104, 0, 540) }], [1.52, { bry: 27, cy: 35, by: -18, hy: -45, ...G(17, 52, 43), ...W(108, 0, 540), ...E(46, 66, -22), Rx: 0, Rz: 0, Ry: 0, Lz: 20 }], [1.58, { Ry: 12 }], [1.68, { bry: 0, ty: 0, cy: 2, tx: 17, cx: 16, by: -19, bz: 14, hy: 0, hx: -16, ...G(-30, 42, 54), ...W(4, -12, 540), ...E(50, 68, -8), Ry: 0, Rz: 30, Rx: -2, Lz: 20 }], [1.80, { bry: -18, ty: -10, cy: -24, by: -17, hy: 28, ...G(-60, 46, 24), ...W(-66, -10, 540), ...E(40, 62, 26) }], [1.98, { bry: -22, ty: -12, cy: -30, hy: 42, cx: 12, tx: 12, ...G(-64, 52, 4), ...W(-104, -2, 534) }], [2.45, { bry: -18, cy: -24, by: -13, bz: 10, hy: 36, ...G(-62, 54, 4), ...W(-100, 12, 500), Lz: 20, Rz: 30, Ry: 0 }], [2.53, { Ly: 0, Lz: 20, Lx: 4 }], [2.66, { Ly: 7 }], [2.8, { Lx: 0, Lz: 0, Ly: 0, bz: 3, bry: -6, cy: -8, hy: 12 }], [2.86, { Ry: 0, Rz: 30 }], [2.98, { Ry: 9 }], [3.1, { Rx: 0, Rz: 0, Ry: 0, bz: 0 }]]);
const poseDe = (c, t) => { const o = {}; for (const q in c) o[q] = curve(c[q], t); return o; };
CLIPS.reves.c = {};

function raw(name, t) { const c = CLIPS[name], P = { ...REST }; for (const q in c.c) P[q] = curve(c.c[q], t); if (c.f) c.f(t, P); feet(c, t, P); return P; }
// What keeps the scythe off him: small corrections of the grip and of the angle, found one instant at a time by espantalho_livre.js against his whole body.
const FOLGA = ['vx', 'vy', 'vz', 'va', 'vb', 'vc', 've'], LIVRE = { fps: 30 };
function livre(name, t, P) { const L = LIVRE[name]; if (!L) return; const u = clamp(t * LIVRE.fps, 0, L.length - 1), i = Math.min(L.length - 2, Math.floor(u)), f = u - i; FOLGA.forEach((q, k) => { P[q] = (P[q] || 0) + (L[i][k] + (L[i + 1][k] - L[i][k]) * f) / 10; }); }
function pose(name, t) { const P = raw(name, t), c = CLIPS[name]; livre(name, t, P); if (P.gi) P.gi = ((P.gi + 180) % 360 + 360) % 360 - 180; if (c.fase === 2) { P.eye = Math.max(P.eye, 1.9); P.cor = Math.max(P.cor, 2.4); } return P; }
function crossfade(a, b, w) { if (w <= 0) return a; if (w >= 1) return b; const o = {}; for (const q of new Set([...Object.keys(a), ...Object.keys(b)])) { const d = REST[q] || 0, x = a[q] === undefined ? d : a[q], y = b[q] === undefined ? d : b[q]; o[q] = x + (y - x) * w; } return o; }
// Between two stretches a foot that has to change place is lifted, it does not slide.
function pisa(A, Q, w) { const o = crossfade(A, Q, w), v = (P, q) => P[q] || 0; if (w > 0 && w < 1) for (const l of ['R', 'L']) { const d = Math.hypot(v(A, l + 'x') - v(Q, l + 'x'), v(A, l + 'z') - v(Q, l + 'z')); if (d > 0.4) o[l + 'y'] = v(o, l + 'y') + 7 * 4 * w * (1 - w) * clamp(d / 6, 0, 1); } return o; }
// A longer movement made of stretches of the others: [when it begins, movement, from which instant, pace, seconds of passage]
function emenda(t, L) { let A = null; for (let i = 0; i < L.length && (!i || t >= L[i][0]); i++) { const [at, nome, de, passo, troca] = L[i], ate = i + 1 < L.length ? L[i + 1][0] + (L[i + 1][4] || 0.2) : 1e9, Q = raw(nome, clamp(de + (Math.min(t, ate) - at) * passo, 0, CLIPS[nome].dur)); A = A ? pisa(A, Q, ease(0, troca || 0.2, t - at)) : Q; } return A; }

// ------------------------------------------------------------------------------------------------ the second half of the fight: the crop on his back is burning
const salta = (t, a, b) => t <= a || t >= b ? 0 : 4 * (t - a) * (b - t) / ((b - a) * (b - a));                                 // 0..1..0, as things fall
Object.assign(CLIPS, {
  arde: {
    nome: 'A seara arde', texto: 'Ninguém nunca colheu, então ele mesmo põe fogo. Os corvos não ficam para ver.', dur: 7.4, cam: [26, 3, 290], fase: 1,
    c: poses(7.4, [[0.14, { bz: -8, cx: -12, cy: 12, hx: -22, hz: -16, by: -2, eye: 2.2, cor: 3 }], [0.7, { bz: -6, by: -14, tx: 12, cx: 16, cy: 0, hx: 16, hz: 8, ...E(34, 80, 30), eF: 14, ...G(-40, 60, 34), ...W(0, 88, 184), eye: 0.8, cor: 1.6 }], [1.5, { by: -19, tx: 16, cx: 20, hx: 20, hz: 4, ...E(33, 80, 32), eF: 18, cor: 2.6 }], [2.3, { by: -21, tx: 17, cx: 22, hx: 22, hz: -4, ...E(33, 80, 32), ...G(-40, 58, 36), ...W(0, 90, 186), eye: 0.4, cor: 4.2 }], [2.5, { by: 4, bz: 0, tx: -8, cx: -18, hx: -26, hz: 0, nx: -10, ...E(64, 104, 6), eF: 0, eS: 64, ...G(-66, 102, 4), ...W(-88, 60, 330), eye: 3.4, cor: 6.5 }], [4.3, { by: 3, tx: -7, cx: -16, hx: -24, hz: 0, nx: -10, ...E(66, 105, 4), eS: 64, ...G(-68, 103, 2), ...W(-88, 58, 330), eye: 3.2, cor: 5 }], [4.75, { by: -15, bz: 6, tx: 14, cx: 18, cy: -24, bry: -18, ty: -8, hx: -14, hy: 36, nx: 0, ...E(34, 62, 32), eS: 10, eF: -20, ...G(-62, 54, 0), ...W(-112, 2, 356) }], [5.15, { bry: -22, cy: -28, hy: 42, by: -17, ...G(-62, 52, -2), ...W(-118, 0, 358) }], [5.30, { bry: 2, ty: 0, cy: 2, by: -18, bz: 9, hy: 0, tx: 17, cx: 16, ...G(-36, 42, 48), ...W(-10, -12, 360), ...E(50, 66, -4), eF: 0 }], [5.42, { bry: 20, ty: 10, cy: 26, hy: -30, ...G(4, 46, 52), ...W(70, -8, 362) }], [5.60, { bry: 24, cy: 31, hy: -42, ...G(13, 52, 46), ...W(96, 2, 366) }], [6.1, { bry: 20, cy: 26, by: -12, hy: -36, ...G(13, 53, 44), ...W(96, 6, 366), eye: 2, cor: 2.6 }], [7.4, { eye: 1.9, cor: 2.4 }]]),
    f: (t, P) => { const w = ease(0.8, 2.2, t) * (1 - ease(2.3, 2.42, t)); add(P, 'cz', 2.2 * w * Math.sin(t * 46)); add(P, 'hz', 5 * w * Math.sin(t * 33)); add(P, 'by', 0.6 * w * Math.sin(t * 51)); add(P, 'hz', 4 * shake(t, 2.5, 4.35, 47)); add(P, 'hx', 2.5 * shake(t, 2.5, 4.35, 39)); add(P, 'cz', 1.6 * shake(t, 2.5, 4.35, 43)); add(P, 'eS', 5 * shake(t, 2.5, 4.35, 41)); P.fogo = ease(2.4, 2.7, t); },
    pes: [['L', 0.2, 0.48, 4, -12, 7], ['R', 0.9, 1.2, -6, 2, 9], ['L', 4.4, 4.72, 4, -4, 8], ['L', 5.06, 5.30, 5, 22, 9], ['R', 6.1, 6.36, -2, 6, 11], ['L', 6.45, 6.75, 0, 0, 7], ['R', 6.85, 7.1, 0, 0, 7]],
    corvos: (i, t, B) => { const a = i * 1.257 + 0.4; return t < 2.42 ? null : t > 5.2 ? 0 : Corvos.along(i, t, FUGA[i] || (FUGA[i] = path([[2.42, ...Corvos.perch(i)], [2.75, Corvos.perch(i)[0] * 1.8 + 20 * Math.sin(a), 168, 30 * Math.cos(a)], [3.6, 190 * Math.sin(a), 230, 190 * Math.cos(a) - 30], [5.4, 820 * Math.sin(a + 0.5), 520, 820 * Math.cos(a + 0.5)]])), B); },
    ev: [[0.02, 'golpe', 1.2, 0.12], [0.05, 'parte', 0.8], [0.48, 'raiz', 1], [1.2, 'estaca', 1], [1.0, 'estala', 0.6], [1.5, 'estala', 0.8], [1.95, 'estala', 1], [2.44, 'acende', 1.3, 0.1], [2.46, 'revoada', 1.2], [2.52, 'brado', 1.2], [4.72, 'raiz', 1.1], [5.24, 'zune', 1.2], [5.3, 'raiz', 1.2], [5.31, 'labareda', 1], [6.36, 'estaca', 1], [6.75, 'raiz', 0.7], [7.1, 'estaca', 0.7]], rastro: [5.18, 5.56]
  },
  redemoinho: {
    nome: 'Redemoinho', texto: 'Três voltas, avançando. Embaixo, em cima, embaixo. O fogo marca por onde a foice passou.', dur: 4.7, aviso: 1.05, lugar: 'frente', cam: [-46, 16, 380], olha: 60, alvo: [16, 118, 130], empurra: [0.7, 0, 0.7], alto: 1.3, pesado: 1, fase: 2,
    c: poses(4.7, [[0.26, { ...G(-56, 56, 10), ...W(-78, 48, 262) }], [0.5, { by: -14, bx: -6, bry: -22, ty: -10, cy: -26, tx: 8, cx: 8, hy: 42, hx: -10, ...G(-60, 50, 2), ...W(-106, 0, 356), ...E(40, 66, 32), eF: -20 }], [0.94, { by: -18, bx: -8, bry: -26, cy: -30, hy: 46, gi: -16, ...G(-62, 48, -2), ...W(-114, -4, 358), ...E(44, 70, 30) }], [1.10, { gi: 30, by: -15, bx: -10, bry: -4, ty: 0, cy: -4, tx: 12, cx: 10, hy: 10, ...G(-44, 38, 42), ...W(-24, -12, 360), ...E(56, 76, -14), eS: 30, Lx: 12, Ly: 16, Lz: -14, Lp: 20 }], [1.52, { gi: 300, ...G(-44, 38, 42), ...W(-20, -12, 360) }], [1.72, { gi: 420, ...G(-46, 62, 40), ...W(-20, 3, 360) }], [2.02, { gi: 640, ...G(-46, 62, 40), ...W(-20, 3, 360) }], [2.24, { gi: 780, ...G(-44, 38, 42), ...W(-20, -12, 360) }], [2.62, { gi: 1044, by: -15, bx: -10, bry: -4, cy: -4, hy: 10, ...G(-42, 38, 44), ...W(-18, -12, 360), ...E(58, 76, -16), eS: 34, Lx: 14, Ly: 16, Lz: -16, Lp: 24 }], [2.90, { gi: 1096, by: -21, bry: 10, cy: 16, hy: -20, Ly: 0, Lp: 0, Lx: 8, Lz: 8, ...G(-8, 44, 52), ...W(50, -8, 362), ...E(50, 66, -14), eS: 10 }], [3.25, { gi: 1080, by: -18, bry: 14, cy: 22, hy: -26, Ly: 0, Lx: 8, Lz: 8, ...G(5, 49, 48), ...W(78, 0, 364) }], [3.7, { gi: 1080, by: -11 }], [4.7, { gi: 1080 }]]),
    f: (t, P) => { P.z = 168 * ease(1.0, 2.75, t); add(P, 'by', 0.7 * shake(t, 0.55, 0.95, 50)); const v = t > 1.05 && t < 2.8 ? 1 : 0; P.Ry = v * Math.max(0, 5 * Math.sin(2 * Math.PI * (t - 1.05) / 0.58)); P.solto = 1; },
    pes: [], ev: [[0.45, 'estala', 0.8], [0.98, 'crava', 0.6], [1.06, 'zune', 1.2], [1.22, 'golpe', 1.2, 0.05], [1.3, 'labareda', 0.7], [1.66, 'zune', 1.2], [1.8, 'labareda', 0.7], [2.18, 'zune', 1.3], [2.32, 'labareda', 0.9], [1.63, 'estaca', 0.9], [2.21, 'estaca', 0.9], [2.88, 'raiz', 1.4], [2.9, 'crava', 0.7], [4.1, 'raiz', 0.6]], rastro: [1.0, 2.95], volta: true
  },
  salto: {
    nome: 'Cravado', texto: 'Ele se dobra inteiro e some para cima. O que desce é a estaca, e a terra pega fogo em roda.', dur: 3.7, aviso: 1.35, lugar: 'longe', cam: [-58, 9, 360], olha: 60, alvo: [-8, 214, 0], empurra: [0.1, 0, 1], alto: 1.5, pesado: 1, fase: 2,
    c: poses(3.7, [[0.5, { by: -28, bz: -4, tx: 22, cx: 24, hx: -20, nx: -10, ...G(-52, 40, -10), ...W(0, 196, 140), ...E(50, 50, -14), eF: 20 }], [0.72, { by: -32, bz: -5, tx: 24, cx: 26, hx: -24 }], [0.86, { by: 4, bz: 4, tx: -4, cx: -8, hx: -6, nx: 0, ...G(-54, 92, 6), ...W(-50, 70, 200), ...E(54, 96, 6), eF: 0, eS: 40 }], [1.22, { by: 2, brx: -6, tx: -2, cx: -12, hx: 16, ...G(-50, 104, 2), ...W(-60, 62, 200), ...E(58, 104, 0), eS: 50 }], [1.38, { by: 2, brx: 0, tx: 4, cx: 2, hx: 14 }], [1.47, { by: -31, bz: 2, brx: 4, tx: 20, cx: 22, hx: -12, ...G(-60, 54, 18), ...W(-70, 20, 220), ...E(58, 44, 22), eS: 30, eF: -20 }], [1.75, { by: -27, tx: 18, cx: 19, hx: -16 }], [2.3, { by: -25, bz: 2, tx: 17, cx: 18, hx: -14, ...G(-58, 54, 18), ...W(-66, 30, 220), ...E(56, 46, 22) }], [2.75, { by: -8, bz: 0, tx: 4, cx: 2, hx: -6 }]]),
    f: (t, P) => { const s = salta(t, 0.80, 1.42), u = clamp((t - 0.78) / 0.64, 0, 1), a = ease(0.78, 0.9, t) * (1 - ease(1.34, 1.42, t)); P.y = 92 * s; P.z = 190 * (0.6 * u + 0.4 * ease(0, 1, u)); add(P, 'Rz', 5 * a - 9 * a * (1 - u)); add(P, 'Lz', -16 * a); add(P, 'Ly', 13 * a); add(P, 'Lx', 3 * a); add(P, 'Lp', 26 * a); P.solto = 1; },
    pes: [], ev: [[0.45, 'estala', 1], [0.80, 'estaca', 1.3], [0.82, 'zune', 0.9], [1.42, 'crava', 1.5, 0.12], [1.44, 'roda', 1], [1.45, 'golpe', 1.3, 0.03], [1.5, 'raiz', 1.2], [2.5, 'arranca', 0.8], [3.0, 'raiz', 0.6]]
  },
  furia: {
    nome: 'Fúria', texto: 'A mão, a estaca, a foice, e a foice de novo. Entre uma e outra não cabe um suspiro.', dur: 5.9, aviso: 0.36, lugar: 'frente', cam: [-40, 9, 280], alvo: [-20, 92, 50], empurra: [0, 0, 0.6], alto: 1.5, pesado: 1, fase: 2, c: {},
    f: (t, P) => { Object.assign(P, emenda(t, [[0, 'rastelo', 0, 1], [0.70, 'estocada', 0.10, 1, 0.16], [1.24, 'ceifa', 0.34, 1.15, 0.30], [1.96, 'debulha', 0.42, 1.25, 0.32], [2.62, 'debulha', 1.05, 1]])); },
    pes: [], ev: [[0.37, 'corte', 0.9], [0.42, 'raiz', 1], [0.46, 'golpe', 0.8, 0.04], [1.05, 'crava', 1, 0.05], [1.68, 'zune', 1.1], [1.73, 'raiz', 1.1], [1.75, 'labareda', 0.8], [2.72, 'zune', 1.3], [2.85, 'enterra', 1.4, 0.12], [2.86, 'labareda', 0.9], [3.65, 'arranca', 1.3], [3.67, 'puxa', 1], [4.33, 'estaca', 0.9], [4.82, 'raiz', 0.6]], rastro: [0.36, 0.58], mao: true, rastro2: [1.62, 1.95], rastro3: [2.68, 2.88]
  }
});
const FUGA = [];
