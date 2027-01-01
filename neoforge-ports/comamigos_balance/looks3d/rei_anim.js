// How the King Who Was Never Set Down moves, and the nine who carry him. No drawing here: this file is what goes to the game (with motor.js).
// Space: px, x = his left, y up, z = where he looks. A pose is a bag of channels (all 0 at rest).
// While he is carried, he leans out of a thing that walks: the litter moves on eighteen dead legs, and he answers it late. Once he touches the ground he has only his arms.
'use strict';
const REST = { eye: 1, cor: 1, sP: -84, gd: 0.6 };
const NIL = { r: [0, 0, 0, 0, 0, 0, 0, 0, 0], t: [0, -900, 0] }, LOW = 53;                                                  // LOW: how far he comes down when nobody carries him
const chance = n => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5; return s - Math.floor(s); };
const Rig = {
  load(d) {
    this.names = d.bones.map(b => b[0]); this.ix = {}; this.piv = {}; d.bones.forEach((b, i) => { this.ix[b[0]] = i; this.piv[b[0]] = b[2]; });
    this.softs = d.softs; this.count = d.bones.length + d.softs.reduce((a, s) => a + s.rows * s.cols, 0); this.solid = d.solid; this.grip = d.grip; this.carro = d.carro; this.polo = d.polo;
    const P = this.piv; this.limb = { aL: Limb.make(P, 'upL', 'foL', 'haL'), aR: Limb.make(P, 'upR', 'foR', 'haR') };
    for (const [n, , s] of d.carro) for (const q of ['a', 'b']) this.limb[n + q] = Limb.make(P, 'th' + n + q, 'sh' + n + q, 'ft' + n + q, [0.16 * s, 0, 1]);
    this.hand = M.rt(this.held(d.shaft, V.norm(V.sub(P.haR, P.foR)), [0, 0, 1])); this.ponta = [0, 98, 0]; this.fio = [[0, 42, 0], [0, 60, 0], [0, 78, 0], [0, 97, 0]]; this.pomo = [0, 3, 0];
    this.dedos = [[3.7, -6, -1], [-3.7, -6, -1]].map(q => V.add(P.haL, q));
  },
  // how deep the worst of these points is inside him, and which way is out
  inside(B, who, pts, k) { let w = null; for (const [b, p, q, r] of this.solid) if (who.includes(b)) { const a = M.at(B[b], p), ab = V.sub(M.at(B[b], q), a), n = V.dot(ab, ab) || 1; for (const x of pts) { const o = V.sub(x, V.add(a, V.mul(ab, clamp(V.dot(V.sub(x, a), ab) / n, 0, 1)))), l = V.len(o), d = r + k - l; if (d > 0.05 && (!w || d > w.d)) w = { d, n: V.mul(o, 1 / (l || 1)) }; } } return w; },
  held(shaft, fore, side) { const y = V.norm(shaft), z = V.add(fore, V.mul(side, 0.45)); return M.basis(y, V.cross(y, V.norm(V.sub(z, V.mul(y, V.dot(z, y)))))); },
  // where the blade points (yaw to his left, pitch up) and how it is turned: 0 = cuts sideways, 90 = cuts up and down
  aim(Y, P, R) { const a = Y * rad, b = P * rad, r = R * rad, s = [Math.sin(a) * Math.cos(b), Math.sin(b), Math.cos(a) * Math.cos(b)], h = [Math.cos(a), 0, -Math.sin(a)], u = [-Math.sin(a) * Math.sin(b), Math.cos(b), -Math.cos(a) * Math.sin(b)]; return M.basis(s, V.mul(V.add(V.mul(h, Math.cos(r)), V.mul(u, Math.sin(r))), -1)); },
  solve(P) {
    const B = {}, g = k => P[k] === undefined ? REST[k] || 0 : P[k], pv = this.piv, L = this.limb, joint = (up, name, x, y, z) => M.mul(up, M.about(pv[name], M.rot(x, y, z)));
    const turn = M.ry(g('gi')), root = B.root = { r: turn, t: [g('x'), g('y'), g('z')] }, sol = clamp(g('sol'), 0, 1), gone = g('leito') > 0.99, base = { r: turn, t: V.add(root.t, M.rv(turn, [0, 0, -g('zl')])) };
    // what is carried
    const K = M.mul(base, M.mul(M.move([g('lx'), g('ly'), g('lz')]), M.about(pv.litter, M.rot(g('lrx'), g('lry'), g('lrz'))))); B.litter = gone ? NIL : K;
    for (let i = 0; i < 8; i++) B['jar' + i] = gone ? NIL : { r: M.mix(turn, K.r, 0.25), t: V.sub(M.at(K, pv['jar' + i]), M.rv(M.mix(turn, K.r, 0.25), pv['jar' + i])) };
    // those who carry
    for (let j = 0; j < this.carro.length; j++) {
      const [n, i, s, z0] = this.carro[j], names = ['car' + n, 'cab' + n, ...['a', 'b'].flatMap(q => ['th' + n + q, 'sh' + n + q, 'ft' + n + q])]; const dead = g('m' + j); if (gone || dead >= 0.999) { for (const q of names) B[q] = NIL; continue; }
      const ph = g('gp') + (4 - i % 5) * 0.17 + (s < 0 ? 0.45 : 0) + 0.10 * chance(i), w = g('gw'), sw = Math.sin(2 * Math.PI * ph), hold = pv['car' + n], x0 = (this.polo + 4.6) * s;
      const own = M.rmul(M.mix(turn, K.r, 0.65), M.rot(g('lean') + 2.5 * w * Math.cos(4 * Math.PI * ph) + 1.2 * Math.sin(g('ar') + i * 1.9), 3 * w * sw, -2.2 * w * sw + 0.9 * Math.sin(g('ar') * 0.8 + i * 2.7))); let car = { r: own, t: V.sub(M.at(K, hold), M.rv(own, hold)) };
      const kneel = Math.max(clamp(dead / 0.35, 0, 1), g('aj' + (s > 0 ? 'L' : 'R'))), topple = ease(0.35, 0.72, dead), sink = ease(0.76, 1, dead);
      if (topple > 0) { // his hands let go at last; he falls outwards, as he stood
        const hip = [x0, 21, z0 - 3.5], r = M.rmul(turn, M.rmul(M.rz(-s * (76 + 10 * chance(i + 3)) * topple * topple), M.rot(14 * topple, (chance(i + 9) - 0.5) * 50 * topple, 0))), to = M.at(base, [x0 + 7 * s * topple, 4.6 + 6 * (1 - topple) - 34 * sink, z0 - 3.5 + 6 * (chance(i) - 0.5)]), rr = M.mix(own, r, ease(0, 0.5, topple)), at = V.mix(M.at(car, hip), to, ease(0, 0.7, topple)); car = { r: rr, t: V.sub(at, M.rv(rr, hip)) };
      }
      B['car' + n] = car; B['cab' + n] = M.mul(car, M.about(pv['cab' + n], M.rot(g('cab') + 3 * w * Math.cos(4 * Math.PI * ph + 1) + 22 * topple + (w < 0.5 ? this.nod(j, g('ar')) : 0), this.look(j, g('ar')) * (1 - topple), 2.5 * sw * w + 9 * (chance(i + 5) - 0.5))));
      for (const q of ['a', 'b']) {
        const k = q === 'a' ? 1 : -1, l = L[n + q], rest = pv['ft' + n + q], u = ((ph + (k < 0 ? 0.5 : 0)) % 1 + 1) % 1, D = g('gd'); let off, up = 0, pit = 0;
        if (u < D) { off = 0.5 - u / D; pit = 16 * ease(0.78, 1, u / D); } else { const v = (u - D) / (1 - D); off = ease(0, 1, v) - 0.5; up = g('gh') * Math.sin(Math.PI * Math.pow(v, 0.8)); pit = 34 * (1 - ease(0, 0.55, v)) - 12 * ease(0.5, 0.9, v) * (1 - ease(0.93, 1, v)); }
        const still = 1 - w, st = g(k > 0 ? 'sta' : 'stb') * (0.8 + 0.4 * chance(i + k)), rel = M.rv(M.ry(g('ga') * off * w), [rest[0], 0, (z0 - 3) * w + rest[2] * still]), foot = [rel[0], rest[1] + up * w + st + 14 * w * (1 - w) + 1.5 * kneel, rel[2] + g('gz') * off * w - 9 * kneel + 2 * st * 0.1];
        let to = V.add(M.rv(turn, foot), base.t), own2 = M.rmul(turn, M.rx(pit * w + 24 * clamp(st / 10, 0, 1) + 62 * kneel)); if (topple > 0) { const lie = M.at(car, [rest[0], 3 + 4 * chance(i + k), rest[2] + 5 * k]); to = V.mix(to, lie, topple); own2 = M.mix(own2, car.r, topple); }
        const F = Limb.bend(B, l, M.at(car, l.H), to, M.rv(own, l.pole), 1.2); B['ft' + n + q] = { r: own2, t: V.sub(F, M.rv(own2, rest)) };
      }
    }
    // him: seated on the litter, or on the ground with what his arms can do
    const S0 = { r: turn, t: V.add(root.t, [0, -LOW, 0]) }, seat = pv.hips, pr = M.mix(K.r, turn, sol), pa = { r: pr, t: V.sub(V.mix(M.at(K, seat), M.at(S0, seat), sol), M.rv(pr, seat)) }; if (sol > 0 && sol < 1) pa.t[1] += g('arco');
    const hips = B.hips = M.mul(pa, M.mul(M.move([g('bx'), g('by'), g('bz')]), M.about(seat, M.rot(g('brx'), g('bry'), g('brz'))))), belly = B.belly = joint(hips, 'belly', g('tx'), g('ty'), g('tz')), chest = B.chest = joint(belly, 'chest', g('cx'), g('cy'), g('cz'));
    B.legs = joint(hips, 'legs', g('px'), g('py'), g('pz')); B.neck = joint(chest, 'neck', g('nx'), g('ny'), g('nz')); B.head = joint(B.neck, 'head', g('hx'), g('hy'), g('hz')); B.jaw = joint(B.head, 'jaw', g('jx'), 0, 0); B.heart = chest;
    const arm = (k, rest, off, w, el) => { const l = L['a' + k], to = V.mix(M.at(chest, V.add(rest, off)), M.at(pa, V.add(rest, off)), w), pole = M.rv(M.mix(chest.r, turn, 0.5 * w), M.rv(M.rz((k === 'L' ? 1 : -1) * el), l.pole)); return [l, M.at(chest, l.H), to, pole]; }, ground = P.y > 1 ? 0 : 2.4;
    { let el = g('elL'); const push = [0, 0, 0]; // the left hand, which takes
      for (let i = 0; i < 6; i++) {
        const [l, H, to, pole] = arm('L', pv.haL, [g('ex'), g('ey'), g('ez')], clamp(g('ew'), 0, 1), el), want = V.add(to, push); want[1] = Math.max(want[1], root.t[1] + ground + 3); const F = Limb.bend(B, l, H, want, pole, 4), r = M.rmul(B.foL.r, M.rot(g('eF'), g('eT'), g('eS'))); B.haL = { r, t: V.sub(F, M.rv(r, pv.haL)) };
        const e = M.at(B.foL, pv.foL), a = this.inside(B, ['chest', 'belly', 'head'], [0.3, 0.55, 0.8, 1].map(q => V.mix(e, F, q)), 3.6); if (!a) break; el += 2.5 * a.d; for (let j = 0; j < 3; j++) push[j] += 0.7 * a.d * a.n[j];
      }
    }
    { // the right one holds the sword: first where the blade points, then the hand round it
      const [l, H, to, pole] = arm('R', this.grip, [g('ax'), g('ay'), g('az')], clamp(g('aw'), 0, 1), g('elR')), sc = M.rmul(turn, this.aim(g('sY'), g('sP'), g('sR'))), off = V.sub(this.grip, pv.haR), side = M.rv(sc, [0, 0, 1]); let fore = V.norm(V.sub(to, M.at(chest, pv.foR))), r, F;
      const sv = M.rv(sc, [0, 1, 0])[1], dip = (P.fura || 0) * -1 + 1.0 - (to[1] - root.t[1] * (P.y > 1 ? 1 : 0) + Math.min(sv * 78, sv * -17, -5)); if (dip > 0 && !(g('y') < -1)) to[1] += dip;                     // the blade lies on the ground, it does not go in, unless he means it
      for (let i = 0; i < 2; i++) { r = M.rmul(this.held(M.rv(sc, [0, 1, 0]), fore, side), this.hand); F = Limb.bend(B, l, H, V.sub(to, M.rv(r, off)), pole, 4); fore = V.norm(V.sub(F, M.at(B.foR, pv.foR))); }
      B.haR = { r, t: V.sub(F, M.rv(r, pv.haR)) }; const held = M.at(B.haR, this.grip), lost = clamp(g('larga'), 0, 1); B.sword = { r: sc, t: V.sub(held, M.rv(sc, pv.sword)) };
      if (lost > 0) { const f = M.rmul(turn, this.aim(g('fY'), g('fP'), g('fR'))), rr = M.mix(sc, f, lost), at = V.mix(held, V.add(root.t, [g('fx'), g('fy'), g('fz')]), lost); B.sword = { r: rr, t: V.sub(at, M.rv(rr, pv.sword)) }; }
    }
    if (P.cai) { const w = clamp(P.cai, 0, 1), p = pv.heart, to = V.add(root.t, [g('qx') || 6, 5.5, g('qz') || 46]), r = M.mix(chest.r, M.rot(60, 30, 80), ease(0, 1, w)), from = M.at(B.chest, p), at = V.mix(from, to, w); at[1] = from[1] + (to[1] - from[1]) * w * w; B.heart = { r, t: V.sub(at, M.rv(r, p)) }; }
    for (let i = 0; i < 8; i++) if (P['j' + i + 'v'] !== undefined) { const q = 'j' + i; if (P[q + 'v'] <= 0) B['jar' + i] = NIL; else { const r = M.rot(g(q + 'a'), 20 * i, g(q + 'a') * 0.6), mid = V.add(pv['jar' + i], [0, -12, 0]); B['jar' + i] = { r, t: V.sub(V.add(root.t, [g(q + 'x'), g(q + 'y'), g(q + 'z')]), M.rv(r, mid)) }; } }
    B.fogo = M.at(B.heart, pv.heart); return B;
  },
  look(i, t) { const s = t * 0.5 + i * 0.37, n = Math.floor(s), a = chance(n + i * 31) * 50 - 25, b = chance(n + 1 + i * 31) * 50 - 25; return 0.5 * (a + (b - a) * ease(0.90, 0.99, s - n)); },
  nod(i, t) { const s = t * 0.4 + i * 0.61, n = Math.floor(s), f = s - n; return chance(n * 3 + i * 17) > 0.6 ? 16 * ease(0.3, 0.36, f) * (1 - ease(0.5, 0.9, f)) : 0; }
};

const Hang = {
  spring() { return { a: [0, 0, 0], v: [0, 0, 0] }; },
  reset(B) { this.h = this.spring(); this.j = Array.from({ length: 8 }, () => this.spring()); this.mem = {}; this.time = 0; this.floor(B); Nets.reset(B); Nets.step(B, 1 / 120, [0, 0, 0]); },
  floor(B) { Nets.floor = B.litter.t[1] < -60 ? -1e4 : 0.8; },
  felt(k, p, dt, cut) { const m = this.mem[k] || (this.mem[k] = { sm: [0, 0, 0] }); let acc = [0, 0, 0]; if (m.p) { const v = V.mul(V.sub(p, m.p), 1 / dt); if (m.v) { acc = V.mul(V.sub(v, m.v), -1 / dt); const l = V.len(acc); if (l > 3000) acc = V.mul(acc, 3000 / l); } m.v = v; } m.p = p; m.sm = V.mix(m.sm, acc, cut); return m.sm; },
  sway(s, o, f, k, c, most, dt) { const q = [o[1] * f[2] - o[2] * f[1], o[2] * f[0] * 0.5, -o[1] * f[0]]; for (let i = 0; i < 3; i++) { s.v[i] += (q[i] * 0.16 - k * s.a[i]) * dt; s.v[i] *= Math.exp(-c * dt); s.a[i] += s.v[i] * dt; if (Math.abs(s.a[i]) > most) { s.a[i] = Math.sign(s.a[i]) * most; s.v[i] *= -0.2; } } return s.a; },
  step(B, P, dt, wind) { // the jars swing; the head, heavy with gold, comes a little after the rest
    this.time += dt; const T = this.time, f = M.rv(M.rt(B.chest.r), this.felt('h', M.at(B.chest, [0, 96, 4]), dt, 0.14)), h = this.sway(this.h, [0, 7, 6], f, 260, 9, 11, dt);
    for (const n of ['head', 'jaw']) B[n] = M.mul(M.about(M.at(B.neck, Rig.piv.head), M.rmul(M.rmul(B.chest.r, M.rot(h[0], h[1], h[2])), M.rt(B.chest.r))), B[n]);
    if (B.litter !== NIL) for (let i = 0; i < 8; i++) if (P['j' + i + 'v'] === undefined) { const b = B['jar' + i], p = M.at(b, Rig.piv['jar' + i]), a = this.sway(this.j[i], [0, -12, 0], this.felt('j' + i, p, dt, 0.2), 62, 1.6, 46, dt); B['jar' + i] = M.mul(M.about(p, M.rot(a[0] + 1.5 * Math.sin(T * 1.7 + i), 0, a[2] + 2 * Math.sin(T * 1.3 + 2 * i))), b); }
    this.floor(B); Nets.step(B, dt, wind);
  },
  bones(B, out) { Rig.names.forEach((n, i) => B[n] && pack(out, i, B[n])); Nets.put(B, (i, m) => pack(out, i, m)); }
};

// ------------------------------------------------------------------------------------------------ how a movement is written down
// A list of poses: [second, {channels}]. What a pose does not mention keeps going from the one before to the one after; at both ends everything is at rest.
// On the ground, rest is another: see CHAO.
const WL = [18.33, 51.99, 45.18], WG = [-34, 82, 53];
const E = (x, y, z) => ({ ex: x - WL[0], ey: y - WL[1], ez: z - WL[2], ew: 1 }), G = (x, y, z) => ({ ax: x - WG[0], ay: y - WG[1], az: z - WG[2], aw: 1 }), W = (Y, P, R) => ({ sY: Y, sP: P, sR: R || 0 });       // the left wrist, the grip, the blade: in the litter's own space
const E2 = (x, y, z) => E(x, y + LOW, z), G2 = (x, y, z) => G(x, y + LOW, z);                                                                                                                            // the same, from the ground
const CHAO = { sol: 1, leito: 1, by: 0, bz: -14, brx: 4, tx: 16, cx: 18, nx: -12, hx: -14, px: 0, ...E2(30, 5, 30), eF: 14, ...G2(-34, 13, 26), ...W(-24, -6, 0), jx: 3 };
function poses(dur, L, loop, home) { const H = home || REST, o = {}; for (const [t, p] of L) for (const q in p) (o[q] = o[q] || []).push([t, p[q]]); if (home) for (const q in home) if (!o[q]) o[q] = [[0, home[q]]]; for (const q in o) { o[q].sort((a, b) => a[0] - b[0]); const r = H[q] === undefined ? REST[q] || 0 : H[q]; if (!loop || o[q].length === 1) { if (o[q][0][0] > 0) o[q].unshift([0, loop ? o[q][0][1] : r]); if (o[q][o[q].length - 1][0] < dur) o[q].push([dur, loop ? o[q][0][1] : r]); } } return o; }
const add = (P, c, v) => { P[c] = (P[c] || 0) + v; };
const shake = (t, a, b, f) => t > a && t < b ? Math.sin(t * f) * ease(a, a + 0.08, t) * (1 - ease(b - 0.1, b, t)) : 0;
const salta = (t, a, b) => t <= a || t >= b ? 0 : 4 * (t - a) * (b - t) / ((b - a) * (b - a));

// ------------------------------------------------------------------------------------------------ how they carry him, how he crawls
const PASSO = { T: 1.5, duty: 0.62, L: 22 }, CORRIDA = { T: 0.60, duty: 0.44, L: 30 }, RASTO = { T: 1.5, duty: 0.58, L: 44 }, GALOPE = { T: 0.74, duty: 0.42, L: 54 };
function carry(P, g, ph, k) { // the litter rides on eighteen knees: it dips with every row, never all at once
  P.gp = ph; P.gw = k; P.gz = g.L; P.gd = g.duty; P.gh = g === PASSO ? 5 : 8; add(P, 'ly', k * (-3.6 + 0.9 * wave(2 * ph, 0.1))); add(P, 'lrz', k * 2.1 * wave(ph, 0.2)); add(P, 'lrx', k * 1.1 * wave(2 * ph, 0.35)); add(P, 'lx', k * 1.6 * wave(ph, 0.3));
}
const idle = (P, t, a) => { P.ar = t; add(P, 'cx', 0.9 * a * Math.sin(t * 1.3)); add(P, 'hz', 1.3 * a * Math.sin(t * 0.8)); add(P, 'lrz', 0.5 * a * Math.sin(t * 0.9)); add(P, 'ly', 0.4 * a * Math.sin(t * 1.1)); };
function drag(P, g, ph, k) { // one arm takes hold of the ground, the body comes after it, the legs come after the body
  const plant = (o, h) => { const q = ((ph - o) % 1 + 1) % 1; if (q < g.duty) return [g.L * (0.5 - q / g.duty), 0, Math.sin(Math.PI * q / g.duty)]; const s = (q - g.duty) / (1 - g.duty); return [g.L * (ease(0, 1, s) - 0.5), h * Math.sin(Math.PI * Math.pow(s, 0.8)), 0]; }, a = plant(0, 15), b = plant(0.5, 13), pull = a[2] - b[2];
  add(P, 'ez', k * (a[0] + 10)); add(P, 'ey', k * a[1]); add(P, 'ex', k * 5 * a[1] / 15); add(P, 'az', k * (b[0] + 10)); add(P, 'ay', k * b[1]); add(P, 'by', k * (1.2 + 2.2 * Math.max(a[2], b[2]))); add(P, 'bx', k * 4 * pull); add(P, 'bry', k * -9 * wave(ph, 0.95)); add(P, 'brz', k * -7 * pull); add(P, 'ty', k * 7 * wave(ph, 0.98)); add(P, 'cz', k * 8 * pull); add(P, 'cy', k * 15 * wave(ph, 0.92)); add(P, 'cx', k * 5 * wave(2 * ph, 0.9)); add(P, 'nz', k * -6 * pull); add(P, 'hy', k * -13 * wave(ph, 0.92)); add(P, 'hx', k * 4 * wave(2 * ph, 0.1)); add(P, 'py', k * 9 * wave(ph, 0.15)); add(P, 'pz', k * 4 * pull);
}

// ------------------------------------------------------------------------------------------------ what he does
// ev = what happens when; aviso = seconds of warning before it hurts
const CLIPS = {
  vigilia: {
    nome: 'Vigília', texto: 'Nove homens parados, e um rei que parece dormir. Nenhum dos dez respira.', dur: 10, loop: true, cam: [30, 6, 277],
    c: poses(10, [[0, { hx: 20, nx: 8, hz: 4, hy: 0, tx: 5, cx: 7, eye: 0.25, cor: 0.6, jx: 0, lean: 2 }], [5.2, { hx: 21, hy: 1, hz: 5, nx: 8, eye: 0.25, cor: 0.6, tx: 5, cx: 7, jx: 0 }], [5.9, { hx: 2, hy: 20, hz: -6, nx: 0, eye: 1.7, cor: 1.3, tx: 2, cx: 3, jx: 7 }], [7.8, { hx: 2, hy: 24, hz: -7, nx: 0, eye: 1.6, cor: 1.2, jx: 9 }], [8.9, { hx: 18, hy: 4, hz: 3, nx: 8, eye: 0.4, cor: 0.7, tx: 5, cx: 7, jx: 0 }], [10, { hx: 20, nx: 8, hz: 4, hy: 0, tx: 5, cx: 7, eye: 0.25, cor: 0.6, jx: 0 }]], true),
    f: (t, P) => { const w = 2 * Math.PI / 10; add(P, 'lrz', 0.6 * Math.sin(w * 2 * t)); add(P, 'ly', -1 + 0.4 * Math.sin(w * 3 * t)); add(P, 'cz', -0.9 * Math.sin(w * 2 * t + 0.6)); P.ar = t; }, ev: [[1.6, 'madeira', 0.5], [5.8, 'madeira', 0.7], [6.1, 'suspira', 0.7]]
  },
  passo: {
    nome: 'Cortejo', texto: 'Dezoito pés, sem pressa. Eles não sabem que já chegaram.', dur: PASSO.T * 3, loop: true, chao: PASSO.L / (PASSO.duty * PASSO.T), cam: [46, 6, 277],
    c: poses(PASSO.T * 3, [[0, { ...G(-35, 88, 50), ...W(-10, -72), hx: 4, tx: 2, cx: 3, lean: 5 }]], true), f: (t, P) => { const ph = t / PASSO.T; carry(P, PASSO, ph, 1); add(P, 'brz', -1.6 * wave(ph, 0.3)); add(P, 'cz', -2.2 * wave(ph, 0.36)); add(P, 'cy', 2.5 * wave(ph, 0.1)); add(P, 'hz', -2.4 * wave(ph, 0.46)); add(P, 'hx', 1.6 * wave(2 * ph, 0.5)); add(P, 'sP', 2 * wave(ph, 0.5)); add(P, 'sY', 4 * wave(ph, 0.4)); },
    ev: [0, 1, 2].flatMap(n => [[(n + 0.02) * PASSO.T, 'marcha', 0.8], [(n + 0.27) * PASSO.T, 'marcha', 0.6], [(n + 0.52) * PASSO.T, 'marcha', 0.8], [(n + 0.77) * PASSO.T, 'marcha', 0.6], [(n + 0.5) * PASSO.T, 'madeira', 0.35]])
  },
  corrida: {
    nome: 'Arrancada', texto: 'Quando ele aponta, eles correm. O andor range inteiro, e os jarros batem uns nos outros.', dur: CORRIDA.T * 4, loop: true, chao: CORRIDA.L / (CORRIDA.duty * CORRIDA.T), cam: [56, 7, 290],
    c: poses(CORRIDA.T * 4, [[0, { ...G(-48, 86, 22), ...W(-58, 22, 20), ...E(18.3, 52, 45.2), tx: 12, cx: 15, nx: -8, hx: -14, jx: 12, lean: 15, cab: 4, eye: 1.6, cor: 1.4 }]], true), f: (t, P) => { const ph = t / CORRIDA.T; carry(P, CORRIDA, ph, 1); add(P, 'ly', -1.5 + 1.6 * wave(2 * ph, 0.05)); add(P, 'lrx', 2.2 * wave(2 * ph, 0.3)); add(P, 'by', 1.2 * wave(2 * ph, 0.3)); add(P, 'cx', 3 * wave(2 * ph, 0.45)); add(P, 'cz', -3 * wave(ph, 0.4)); add(P, 'hx', 3 * wave(2 * ph, 0.6)); add(P, 'sP', 5 * wave(2 * ph, 0.55)); },
    ev: [0, 1, 2, 3].flatMap(n => [[(n + 0.05) * CORRIDA.T, 'marcha', 1.2], [(n + 0.3) * CORRIDA.T, 'marcha', 1], [(n + 0.55) * CORRIDA.T, 'marcha', 1.2], [(n + 0.8) * CORRIDA.T, 'marcha', 1]])
  },
  desafio: {
    nome: 'Desafio', texto: 'Primeiro ele olha para você. Depois eles batem os pés, os nove, como quando ainda havia quem recebesse um rei.', dur: 6.4, cam: [-24, 2, 294],
    c: poses(6.4, [[0, { hx: 20, nx: 8, hz: 4, tx: 5, cx: 7, eye: 0.25, cor: 0.6 }], [0.5, { hx: 20, nx: 8, hz: 4, tx: 5, cx: 7, eye: 0.25, cor: 0.6 }], [0.72, { hx: 4, hy: -6, hz: -8, nx: 2, eye: 2.4, cor: 1.8 }], [1.5, { hx: 2, hy: 0, hz: -6, nx: 0, tx: 3, cx: 4, jx: 4 }], [2.0, { ...G(-46, 92, 34), ...W(-40, -30), cy: -12, ty: -5, hy: 10 }], [2.6, { ...G(-44, 118, 10), ...W(-20, 76, 30), cy: -8, tx: -5, cx: -8, hx: -4, hy: 4 }], [4.35, { ...G(-44, 120, 8), ...W(-16, 80, 30), cy: -6, tx: -5, cx: -9, hx: 2, jx: 4 }], [4.62, { ...G(-34, 84, 46), ...W(-8, 14, 60), ...E(54, 80, 40), eF: -10, tx: 12, cx: 16, cy: 4, nx: -12, hx: -22, jx: 30, eye: 3, cor: 3.2 }], [5.5, { ...G(-34, 84, 46), ...W(-8, 16, 60), ...E(54, 82, 40), tx: 11, cx: 15, nx: -12, hx: -20, jx: 27, eye: 2.7, cor: 2.8 }], [5.9, { jx: 6, eye: 1.8 }]]),
    f: (t, P) => { idle(P, t, 1 - ease(0.6, 1, t)); for (const [h, k] of [[2.6, 'sta'], [3.3, 'stb'], [4.0, 'sta'], [4.35, 'stb']]) { P[k] = (P[k] || 0) + 9 * ease(h - 0.34, h - 0.12, t) * (1 - ease(h - 0.08, h, t)); add(P, 'ly', -3.2 * ease(h - 0.05, h + 0.02, t) * (1 - ease(h + 0.04, h + 0.3, t))); } const a = shake(t, 4.62, 5.6, 47); add(P, 'hz', 2.5 * a); add(P, 'jx', 3 * shake(t, 4.62, 5.6, 61)); add(P, 'lrz', 0.8 * shake(t, 4.62, 5.6, 40)); },
    ev: [[0.7, 'madeira', 0.8], [2.6, 'batida', 1], [3.3, 'batida', 1], [4.0, 'batida', 1.1], [4.35, 'batida', 1.2], [4.64, 'brado', 1]]
  },
  tapa: {
    nome: 'Mão do rei', texto: 'A mão que estava quieta na madeira. Ela não avisa quase nada, e pega quem chegou perto demais para ver a espada.', dur: 1.5, aviso: 0.38, lugar: 'frente', cam: [-34, 8, 252], alvo: [4, 84, 60], empurra: [-0.9, 0, 0.3], mao: true,
    c: poses(1.5, [[0.28, { ...E(58, 74, 34), bry: 8, cy: 20, ty: 8, tx: 8, cx: 10, hy: -24, lrz: 2, eye: 2, jx: 6 }], [0.33, { ...E(60, 70, 36), cy: 23 }], [0.45, { ...E(20, 33, 76), cy: -10, ty: -4, bry: -4, tx: 20, cx: 24, cz: -6, hy: 4, hx: -14, lrz: -2.5, lrx: 3, eF: -18 }], [0.56, { ...E(-20, 34, 68), cy: -26, ty: -9, bry: -8, tx: 20, cx: 24, hy: 20 }], [0.72, { ...E(-27, 40, 60), cy: -28, tx: 18, cx: 21 }], [1.1, { ...E(12, 56, 52), tx: 8, cx: 8, cy: -6, lrx: 0, lrz: 0, eF: 0 }]]),
    f: (t, P) => idle(P, t, 0.3), ev: [[0.47, 'golpe', 0.9, 0.06], [0.5, 'madeira', 0.6], [1.2, 'pega', 0.5]], rastro: [0.37, 0.62]
  },
  estocada: {
    nome: 'Sentença', texto: 'Ele só se inclina. A ponta da espada já estava virada para você.', dur: 1.55, aviso: 0.42, lugar: 'frente', cam: [-52, 7, 265], alvo: [-22, 112, 30], empurra: [0, 0, 1],
    c: poses(1.55, [[0.32, { ...G(-44, 92, 14), ...W(4, -16, 90), cy: -20, ty: -8, tx: -2, cx: -4, hy: 16, lrx: -2, ly: -1, eye: 2 }], [0.38, { ...G(-44, 93, 11), ...W(5, -18, 90) }], [0.47, { ...G(-27, 70, 70), ...W(2, -34, 90), cy: 12, ty: 5, tx: 17, cx: 19, hy: -8, hx: -14, lrx: 3, lz: 3 }], [0.72, { ...G(-27, 69, 71), ...W(2, -34, 90), tx: 17, cx: 20 }], [1.05, { ...G(-38, 82, 46), ...W(-4, -50, 40), cy: 0, tx: 6, cx: 7, lrx: 0, lz: 0 }]]),
    f: (t, P) => idle(P, t, 0.3), ev: [[0.48, 'golpe', 1, 0.07], [0.5, 'madeira', 0.7], [0.5, 'risca', 0.6]], rastro: [0.38, 0.56]
  },
  ceifa: {
    nome: 'Decreto', texto: 'A espada passa baixa, de um poste ao outro do andor. Era assim que ele encerrava uma conversa.', dur: 2.5, aviso: 0.78, lugar: 'frente', cam: [-28, 13, 294], alvo: [-2, 110, 120], empurra: [0.95, 0, 0.15],
    c: poses(2.5, [[0.5, { ...G(-62, 84, 10), ...W(-92, -4), cy: -26, ty: -10, bry: -6, tx: 4, cx: 4, hy: 34, lrz: 3, eye: 2 }], [0.72, { ...G(-63, 83, 4), ...W(-104, -2), cy: -30, hy: 38 }], [0.86, { ...G(-34, 54, 66), ...W(-26, -24), cy: -4, ty: 0, bry: 0, tx: 20, cx: 22, cz: 4, hy: 6, hx: -14, lrz: -2, lrx: 3 }], [0.97, { ...G(4, 56, 64), ...W(44, -24), cy: 22, ty: 9, bry: 5, hy: -18, lrz: -4 }], [1.14, { ...G(20, 64, 52), ...W(88, -12), cy: 30, ty: 11, hy: -28, tx: 17, cx: 18 }], [1.5, { ...G(18, 68, 52), ...W(86, -4), cy: 26, tx: 12, cx: 13, lrz: -2 }], [2.0, { ...G(-26, 84, 52), ...W(10, -50), cy: 4, ty: 0, tx: 4, cx: 4, lrz: 0, lrx: 0 }]]),
    f: (t, P) => idle(P, t, 0.3), ev: [[0.5, 'madeira', 0.7], [0.9, 'golpe', 1.1, 0.08], [0.92, 'risca', 0.8], [1.1, 'madeira', 0.8]], rastro: [0.76, 1.08]
  },
  reves: {
    nome: 'Decreto e recurso', texto: 'Ele espera você levantar a cabeça para mudar de ideia.', dur: 3.3, aviso: 0.58, lugar: 'frente', cam: [-28, 13, 294], alvo: [6, 110, 120], empurra: [-0.95, 0, 0.15],
    c: poses(3.3, [[0.38, { ...G(-62, 84, 10), ...W(-92, -4), cy: -26, ty: -10, bry: -6, tx: 4, cx: 4, hy: 34, lrz: 3, eye: 2 }], [0.52, { ...G(-63, 83, 4), ...W(-104, -2), cy: -30, hy: 38 }], [0.66, { ...G(-34, 54, 66), ...W(-26, -24), cy: -4, ty: 0, bry: 0, tx: 20, cx: 22, cz: 4, hy: 6, hx: -14, lrz: -2, lrx: 3 }], [0.77, { ...G(4, 56, 64), ...W(44, -24), cy: 22, ty: 9, bry: 5, hy: -18, lrz: -4 }], [0.95, { ...G(20, 64, 52), ...W(92, -12), cy: 31, ty: 11, hy: -28, tx: 17, cx: 18 }], [1.5, { ...G(21, 66, 50), ...W(99, -8), cy: 34, ty: 12, hy: -34, tx: 16, cx: 17, lrz: -5, eye: 2.4 }], [1.63, { ...G(-22, 54, 68), ...W(6, -25), cy: 0, ty: 0, bry: 0, tx: 21, cx: 23, hy: 2, lrz: 1 }], [1.74, { ...G(-54, 58, 44), ...W(-62, -22), cy: -22, ty: -9, bry: -6, hy: 24, lrz: 4 }], [1.95, { ...G(-62, 66, 20), ...W(-102, -10), cy: -30, hy: 32, tx: 16, cx: 16 }], [2.35, { ...G(-60, 72, 20), ...W(-90, -8), cy: -24, tx: 10, cx: 10, lrz: 2 }], [2.9, { ...G(-38, 84, 48), ...W(-14, -62), cy: -2, ty: 0, tx: 2, cx: 2, lrz: 0, lrx: 0 }]]),
    f: (t, P) => idle(P, t, 0.3), ev: [[0.7, 'golpe', 1, 0.06], [0.72, 'risca', 0.8], [1.3, 'madeira', 0.7], [1.66, 'golpe', 1.1, 0.08], [1.68, 'risca', 0.9]], rastro: [0.56, 0.88], rastro2: [1.53, 1.86]
  },
  machado: {
    nome: 'Execução', texto: 'O braço sobe até a coroa e fica. É o único que ele gosta de fazer esperar.', dur: 3.6, aviso: 1.16, lugar: 'frente', cam: [-60, 9, 294], alvo: [-26, 122, 40], empurra: [0, 0, 0.5], alto: 1.5, pesado: 1,
    c: poses(3.6, [[0.55, { ...G(-46, 112, 12), ...W(-10, 70, 90), cy: -12, tx: -4, cx: -8, hx: 2, lrx: -2, eye: 2 }], [1.0, { ...G(-38, 130, -2), ...W(0, 116, 90), cy: -14, ty: -5, tx: -8, cx: -14, hx: 10, lrx: -4, ly: -1, jx: 14, ...E(18.3, 52, 45.2) }], [1.12, { ...G(-38, 131, -5), ...W(0, 122, 90), cx: -16 }], [1.22, { ...G(-30, 104, 52), ...W(0, 30, 90), cy: 2, ty: 2, tx: 8, cx: 8, hx: -6 }], [1.30, { ...G(-27, 54, 72), ...W(0, -37, 90), cy: 10, ty: 4, tx: 24, cx: 27, hx: -24, nx: -8, lrx: 7, ly: -5, jx: 4 }], [2.0, { ...G(-27, 54, 71), ...W(0, -37, 90), cy: 9, tx: 24, cx: 27, hx: -18, lrx: 6, ly: -4.5 }], [2.25, { ...G(-30, 62, 62), ...W(-2, -30, 90), cy: -2, tx: 12, cx: 12, lrx: 0 }], [2.8, { ...G(-36, 82, 50), ...W(-6, -62, 30), tx: 3, cx: 3, ly: -1 }]]),
    f: (t, P) => { idle(P, t, 0.3); add(P, 'sP', 1.3 * shake(t, 0.7, 1.12, 44)); add(P, 'cx', 1.6 * shake(t, 1.5, 2.1, 30)); P.fura = 5 * ease(1.26, 1.3, t) * (1 - ease(2.0, 2.2, t)); }, ev: [[0.6, 'madeira', 0.9], [1.30, 'enterra', 1.3, 0.12], [1.305, 'golpe', 1.3, 0.02], [1.34, 'marcha', 1.3], [2.1, 'arranca', 1]], rastro: [1.13, 1.32]
  },
  pisao: {
    nome: 'Prostrai-vos', texto: 'Os da frente erguem os pés do chão. O andor inteiro empina, e desce com o rei em cima.', dur: 3.9, aviso: 1.28, lugar: 'volta', cam: [-62, 7, 311], alvo: [0, 84, 60], empurra: [0.1, 0, 1], alto: 1.7, pesado: 1,
    c: poses(3.9, [[0.4, { ly: -5, lrx: 5, tx: 12, cx: 14, hx: -12, lean: 8, eye: 2 }], [0.95, { ly: 8, lrx: -22, lz: -8, tx: 18, cx: 14, hx: -10, ...E(18.3, 52, 45.2), ...G(-44, 92, 34), ...W(-30, -44), lean: -4, jx: 10 }], [1.22, { ly: 9, lrx: -25, lz: -8, tx: 20, cx: 15, hx: -12, jx: 20 }], [1.36, { ly: -9, lrx: 8, lz: 4, tx: 10, cx: 18, hx: -20, lean: 10, jx: 4 }], [1.52, { ly: -4, lrx: 1, by: 3 }], [1.68, { ly: -7, lrx: 4, by: 0, tx: 14, cx: 16 }], [2.3, { ly: -5, lrx: 3, lz: 3, tx: 12, cx: 13 }], [3.0, { ly: -1, lrx: 0, lz: 0, tx: 2, cx: 3, lean: 0, ...G(-34, 84, 52), ...W(0, -80) }]]),
    f: (t, P) => { idle(P, t, 0.3); const a = shake(t, 0.9, 1.25, 40); add(P, 'lrz', 1.4 * a); add(P, 'sta', 5 * ease(0.8, 1.1, t) * (1 - ease(1.25, 1.35, t)) * (1 + 0.5 * Math.sin(t * 21))); add(P, 'stb', 5 * ease(0.8, 1.1, t) * (1 - ease(1.25, 1.35, t)) * (1 - 0.5 * Math.sin(t * 21))); }, ev: [[0.45, 'madeira', 1], [0.9, 'madeira', 0.9], [1.36, 'desaba', 1.4, 0.13], [1.365, 'golpe', 1.3, 0.02], [1.7, 'marcha', 1.2], [3.0, 'marcha', 0.7]]
  },
  giro: {
    nome: 'Volta do cortejo', texto: 'Ele estende a espada, e os nove giram. Não existe um lado do rei.', dur: 3.9, aviso: 1.22, lugar: 'volta', cam: [-30, 24, 361], alvo: [20, 108, 120], empurra: [0.9, 0, 0.3], alto: 1.3, pesado: 1,
    c: poses(3.9, [[0.6, { ...G(-64, 78, 14), ...W(-86, -14), cy: -24, ty: -9, bry: -6, cz: 8, tx: 6, cx: 6, hy: 40, gi: -6, lrz: 3, eye: 2.2 }], [1.16, { ...G(-66, 70, 6), ...W(-94, -24), cy: -28, cz: 10, hy: 46, gi: -16, lrz: 6, ly: -4, jx: 10 }], [1.34, { gi: 30, ...G(-66, 62, 16), ...W(-88, -28), hy: 30, lean: 12 }], [1.9, { gi: 318, ...G(-66, 62, 16), ...W(-86, -28), cz: 10, hy: 30, lrz: 7, ly: -4, lean: 12 }], [2.14, { gi: 372, ...G(-60, 66, 30), ...W(-58, -26), cy: -12, hy: 12, lrz: -3, lean: 4, jx: 2 }], [2.42, { gi: 360, lrz: 1, ly: -2, cz: 0 }], [3.0, { gi: 360, ...G(-40, 82, 48), ...W(-18, -60), cy: 0, ty: 0, bry: 0, tx: 2, cx: 2, hy: 0, lrz: 0 }], [3.9, { gi: 360 }]]),
    f: (t, P) => { idle(P, t, 0.2); P.gw = ease(1.14, 1.24, t) * (1 - ease(2.3, 2.5, t)) + 0.9 * ease(0.2, 0.4, t) * (1 - ease(1.0, 1.14, t)); P.ga = 44; P.gd = 0.5; P.gz = 0; P.gh = 8; P.gp = (P.gi || 0) / 88; }, ev: [[0.5, 'marcha', 0.8], [0.8, 'marcha', 0.8], [1.15, 'madeira', 1], ...[0, 1, 2, 3, 4, 5].map(n => [1.3 + 0.15 * n, 'marcha', 1.3]), [1.44, 'golpe', 1.25, 0.08], [1.45, 'risca', 1], [1.8, 'risca', 1], [2.16, 'freia', 1.2]], rastro: [1.22, 2.1], volta: true
  },
  investida: {
    nome: 'O caminho do rei', texto: 'Eles nunca desviaram de ninguém quando estavam vivos.', dur: 3.5, aviso: 0.96, lugar: 'longe', cam: [-54, 11, 361], olha: 90, alvo: [-8, 186, 110], empurra: [0.3, 0, 1], alto: 1.4, pesado: 1,
    c: poses(3.5, [[0.45, { ly: -4, lz: -7, lrx: -3, tx: -2, cx: -4, lean: -6, ...G(-46, 84, 26), ...W(-18, 20, 60), hx: 4, eye: 2.2 }], [0.9, { ly: -6, lz: -10, lrx: -4, lean: -8, jx: 12 }], [1.1, { lz: 4, lrx: 5, lean: 20, tx: 18, cx: 20, hx: -22, jx: 28, ...G(-32, 64, 64), ...W(-4, -24, 60), cor: 2.6, eye: 3 }], [2.0, { lz: 4, lrx: 4, lean: 20, tx: 18, cx: 20, hx: -22, jx: 24, ...G(-32, 64, 64), ...W(-4, -24, 60) }], [2.24, { lz: 6, lrx: 8, lean: -12, ly: -7, tx: 26, cx: 26, jx: 6 }], [2.5, { lz: -2, lrx: -3, tx: 4, cx: 6, ly: -4, lean: -4 }], [2.9, { lz: 0, lrx: 0, ...G(-35, 84, 52), ...W(-4, -74, 20), lean: 0, tx: 2, cx: 2, ly: -1 }]]),
    f: (t, P) => { idle(P, t, 0.2); P.z = 226 * curve(CARGA, t); P.gz = 40; P.gd = 0.42; P.gh = 9; P.gp = P.z / (40 / 0.42); P.gw = ease(0.92, 1.02, t) * (1 - ease(2.2, 2.42, t)); const a = P.gw; add(P, 'ly', a * (-2 + 2 * wave(2 * P.gp, 0.05))); add(P, 'lrz', a * 2.5 * wave(P.gp, 0.2)); add(P, 'sta', 5 * ease(0.3, 0.42, t) * (1 - ease(0.5, 0.56, t))); add(P, 'stb', 5 * ease(0.6, 0.72, t) * (1 - ease(0.8, 0.86, t))); }, ev: [[0.56, 'batida', 0.7], [0.86, 'batida', 0.8], [1.0, 'brado', 0.6], ...[0, 1, 2, 3, 4, 5, 6, 7].map(n => [1.05 + 0.15 * n, 'marcha', 1.3]), [1.62, 'golpe', 1.3, 0.06], [2.24, 'freia', 1.3], [2.5, 'madeira', 1]], rastro: [1.08, 2.1], solto: true
  },
  jarros: {
    nome: 'Jarros vazios', texto: 'Ele ouve os jarros baterem, e se lembra de que não há nada dentro. Cinco vezes.', dur: 3.2, aviso: 1.0, lugar: 'longe', cam: [-36, 9, 336], olha: 60, alvo: [0, 156, 110], empurra: [0.2, 0, 0.9],
    c: poses(3.2, [[0.45, { ...G(-60, 88, 4), ...W(-120, 10), ...E(50, 60, 46), cy: -26, ty: -10, tx: 2, hy: 36, lrx: -3, eye: 2 }], [0.68, { ...G(-62, 86, 0), ...W(-132, 8), cy: -30 }], [0.82, { ...G(-36, 62, 62), ...W(-20, -18), cy: 0, ty: 0, tx: 16, cx: 18, hy: 0, lrx: 7, ly: -5, hx: -12 }], [0.96, { ...G(10, 64, 60), ...W(60, -12), cy: 24, ty: 9, hy: -18, lrx: 2, ly: 1 }], [1.3, { ...G(16, 68, 54), ...W(80, -4), cy: 26, tx: 10, cx: 12, lrx: 0, ly: -2 }], [2.2, { ...G(-28, 84, 52), ...W(4, -56), cy: 2, ty: 0, tx: 3, cx: 3, ly: -1, ...E(18.3, 52, 45.2) }]]),
    f: (t, P) => { idle(P, t, 0.3); VOO.forEach(([i, t0, t1, x, z], n) => { if (t < t0) return; const u = (t - t0) / (t1 - t0), a = Rig.piv['jar' + i], q = 'j' + i; P[q + 'v'] = u < 1 ? 1 : 0; P[q + 'x'] = a[0] + (x - a[0]) * u; P[q + 'z'] = a[2] + (z - a[2]) * u; P[q + 'y'] = 32 + (4 - 32) * u + 4 * (46 + 8 * n) * u * (1 - u); P[q + 'a'] = 620 * u; }); },
    ev: [[0.8, 'madeira', 1], [0.86, 'estala', 1], [1.3, 'golpe', 0.9, 0.03]], rastro: [0.7, 1.05]
  },
  sede: {
    nome: 'Sede', texto: 'Ele estende a mão em concha. A boca seca, o passo encurta, e quem estava longe já não está.', dur: 4.0, aviso: 1.3, lugar: 'longe', cam: [-30, 6, 319], olha: 40, alvo: [10, 190, 20], empurra: [0, 0, -1],
    c: poses(4.0, [[0.6, { ...E(44, 92, 52), eF: 30, eT: 60, tx: 4, cx: 2, cy: 10, hx: -4, hy: -8, lrx: -1, eye: 2.2, cor: 1.6 }], [1.2, { ...E(36, 96, 62), eF: 40, eT: 90, tx: 10, cx: 12, cy: 6, hx: -12, jx: 20, eye: 3, cor: 3.4 }], [2.5, { ...E(30, 96, 60), eF: 30, eT: 90, tx: 6, cx: 5, cy: 12, hx: -18, jx: 27, eye: 3, cor: 4 }], [2.8, { ...E(20, 92, 46), eF: 50, eT: 70, tx: 4, cx: 4, cy: 6, hx: -2, jx: 22 }], [3.1, { ...E(18, 90, 44), hx: 14, jx: 8, eye: 1.6, cor: 2 }], [3.6, { ...E(20, 62, 46), eF: 0, eT: 0, cy: 0 }]]),
    f: (t, P) => { idle(P, t, 0.4); add(P, 'ey', 1.5 * shake(t, 1.2, 2.6, 33)); add(P, 'hz', 1.6 * shake(t, 1.2, 2.6, 41)); add(P, 'lrz', 0.7 * shake(t, 1.2, 2.6, 27)); }, ev: [[0.6, 'suspira', 1], [1.3, 'seca', 1], [1.7, 'seca', 1], [2.1, 'seca', 1], [2.5, 'seca', 1.2], [3.1, 'madeira', 0.5]]
  },
  quebra: {
    nome: 'Guarda quebrada', texto: 'Três joelhos cedem do mesmo lado. O andor tomba, e o rei fica ao alcance de quem está no chão, pela primeira vez na vida.', dur: 6.8, aberto: [1.15, 4.9], cam: [-46, 7, 277],
    c: poses(6.8, [[0.12, { cx: -12, cy: -10, tx: -6, hx: -22, hz: 14, by: -1, lrx: -3, eye: 2.4, cor: 3.4, jx: 20 }], [0.55, { ajR: 0.5, lrz: 7, ly: -5, cx: 4, hx: 10, hz: -10 }], [1.08, { ajR: 1, lrz: 15, lrx: 9, ly: -14, lx: -3, tx: 26, cx: 30, cy: 6, cz: -6, hx: 20, hz: -12, nx: 8, ...E(18.3, 52, 45.2), ...G(-46, 66, 46), ...W(-20, -74), eye: 0.45, cor: 3, jx: 12 }], [1.3, { lrz: 13, ly: -13, tx: 28, cx: 32, hx: 26 }], [4.7, { ajR: 1, lrz: 14, lrx: 9, ly: -13.5, lx: -3, tx: 28, cx: 32, cy: 6, cz: -6, hx: 25, hz: -14, nx: 8, ...G(-46, 66, 46), ...W(-20, -74), eye: 0.45, cor: 2.8, jx: 10 }], [5.3, { tx: 8, cx: 8, hx: -6, hz: 8, nx: 0, eye: 2.4, lrz: 9 }], [5.8, { ajR: 0, lrz: -3, lrx: -1, ly: -2, lx: 0, tx: 0, cx: -3, cy: 0, cz: 0, hx: -8, hz: 0, ...G(-34, 86, 52), ...W(0, -80), jx: 4, cor: 1.4 }], [6.2, { lrz: 1 }]]),
    f: (t, P) => { const a = ease(1.3, 1.7, t) * (1 - ease(4.5, 4.9, t)), b = Math.sin(2 * Math.PI * (t - 1.3) / 1.4); idle(P, t, 0.4); add(P, 'cx', -2 * a * b); add(P, 'hz', 4 * a * Math.sin(2 * Math.PI * (t - 1.3) / 2.2)); add(P, 'cor', 0.9 * a * b); }, ev: [[0.02, 'golpe', 1.2, 0.13], [0.04, 'estala', 1], [0.6, 'madeira', 1], [1.08, 'tomba', 1], [2.6, 'suspira', 0.6], [4.0, 'suspira', 0.5], [5.3, 'madeira', 1], [5.75, 'batida', 1]]
  },
  desce: {
    nome: 'Posto no chão', texto: 'Os joelhos deles cedem todos de uma vez, depois de tanto tempo. Ele cai para a frente, e toca a areia. Fica um tempo olhando para a mão.', dur: 10.2, cam: [-34, 7, 286], fase: 1, olha: 30,
    c: poses(10.2, [[0.12, { cx: -12, tx: -6, hx: -20, eye: 2.4, cor: 3, jx: 16, lrx: -3 }], [0.7, { ly: -5, lrx: 5, cx: 6, tx: 6, hx: -4, lrz: -4 }], [1.1, { ly: -14, lrx: 13, lrz: 3, tx: 18, cx: 18, ...E(30, 66, 66), ...G(-44, 82, 52), ...W(-40, 0), sol: 0, z: 0, zl: 0, arco: 0, hx: -18, jx: 26 }], [1.26, { ly: -33, lrx: 9 }], [1.42, { ly: -30, lrx: 5, lrz: 6, sol: 0.45, arco: 16 }], [1.72, { ly: -33, lrx: 7, lrz: 8, sol: 1, z: 84, zl: 84, arco: 0, by: -1, bz: -14, brx: 11, tx: 27, cx: 27, nx: -6, hx: -4, hz: 16, ...E2(36, 5, 34), ...G2(-42, 6, 30), ...W(-46, -3), jx: 8, eye: 0.3, cor: 1, px: -6 }],
      [1.9, { tx: 25, cx: 25 }], [2.9, { brx: 11, tx: 28, cx: 28, nx: -5, hx: -2, hz: 17, ...E2(36, 5, 34), eye: 0.2 }], [3.7, { brx: 6, tx: 18, cx: 20, nx: 0, hx: 4, hz: 6, ...E2(30, 5, 32), eye: 0.9, eF: 14 }], [4.5, { ...E2(16, 38, 48), eF: 56, eT: 50, tx: 9, cx: 10, cy: -4, hx: 8, hy: 8, hz: -4, nx: 0, eye: 1.3 }], [5.7, { ...E2(15, 39, 48), eF: 62, eT: 70, tx: 9, cx: 10, cy: -4, hx: 9, hy: 9, hz: 7, nx: 0, eye: 1.2, jx: 4 }], [6.05, { ...E2(20, 30, 40), eF: 20, eT: 0, hx: 6, hy: 0, eye: 2.6 }], [6.3, { ...E2(38, 5, 26), ...G2(-42, 8, 24), ...W(-40, -4), brx: 0, tx: -2, cx: -4, cy: 0, nx: -14, hx: -32, hz: 0, jx: 34, by: 3, eye: 3.6, cor: 5.5, eF: 14 }], [8.2, { brx: 0, tx: -1, cx: -3, nx: -14, hx: -30, jx: 30, ...E2(38, 5, 26), ...G2(-42, 8, 24), by: 3, eye: 3.2, cor: 4.4 }], [8.8, { ...CHAO, leito: 0, eye: 1.9, cor: 2.4 }], [10.2, { ...CHAO, leito: 0, z: 84, zl: 84, eye: 1.9, cor: 2.4, ly: -230, lrx: 20, lrz: 16 }]]),
    f: (t, P) => { P.ar = t; P.leito = t > 9.3 ? 1 : 0; const q = ease(6.4, 9.2, t); P.ly = P.ly * (1 - q) - 214 * q; P.lrx = (P.lrx || 0) * (1 - q) + 15 * q; P.lrz = (P.lrz || 0) * (1 - q) + 20 * q; for (let j = 0; j < 9; j++) P['m' + j] = Math.max(0.35 * ease(0.35 + 0.06 * ((j * 4) % 9), 1.2, t), 0.35 + 0.41 * ease(1.2 + 0.05 * ((j * 5) % 9), 2.1 + 0.07 * ((j * 2) % 9), t) * (t > 1.15 ? 1 : 0) - (t > 1.15 ? 0 : 0.35), 0.76 + 0.24 * ease(6.2 + 0.13 * j, 7.6 + 0.13 * j, t) - (t > 6.1 ? 0 : 0.76)); add(P, 'hz', 2.5 * shake(t, 6.3, 8.3, 47)); add(P, 'jx', 3 * shake(t, 6.3, 8.3, 61)); add(P, 'cz', 1.4 * shake(t, 6.3, 8.3, 40)); add(P, 'ex', 0.5 * shake(t, 4.5, 5.7, 21)); },
    ev: [[0.02, 'golpe', 1.2, 0.12], [0.5, 'madeira', 1], [0.8, 'estala', 1], [1.26, 'desaba', 1.5, 0.1], [1.3, 'estala', 1.3], [1.72, 'tomba', 1.3], [1.95, 'tine', 1], [3.0, 'suspira', 0.6], [3.7, 'arrasta', 0.5], [4.6, 'areia', 1], [5.1, 'areia', 0.8], [5.5, 'areia', 0.6], [6.3, 'brado', 1.3], [6.5, 'engole', 1], [7.2, 'engole', 1], [7.9, 'engole', 1], [8.5, 'engole', 0.8]], solto: true
  },
  chao: {
    nome: 'O rei no chão', texto: 'Sem o andor ele é metade do tamanho. Parece pouco, até ele levantar a cabeça.', dur: 6, loop: true, fase: 2, cam: [30, 5, 210],
    c: poses(6, [[0, { ...CHAO, hx: -12 }], [2.2, { hx: -10, hy: 14, hz: 9, jx: 6 }], [3.1, { hx: -16, hy: -12, hz: -7, jx: 3 }], [6, { ...CHAO, hx: -12, hy: 0, hz: 0 }]], true, CHAO), f: (t, P) => { const w = 2 * Math.PI * t / 2; add(P, 'cx', 2.4 * Math.sin(w)); add(P, 'by', 0.8 * Math.sin(w + 0.5)); add(P, 'hx', -2 * Math.sin(w - 0.5)); add(P, 'jx', 2 * Math.sin(w)); }, ev: [[0.4, 'suspira', 0.6], [2.4, 'suspira', 0.6], [4.4, 'suspira', 0.6]]
  },
  rasto: {
    nome: 'Rasto', texto: 'Uma mão, depois a outra. As pernas vêm atrás, cruzadas, como o puseram sentado.', dur: RASTO.T * 2, loop: true, fase: 2, chao: RASTO.L / (RASTO.duty * RASTO.T), cam: [44, 7, 214],
    c: poses(RASTO.T * 2, [[0, { ...CHAO, tx: 20, cx: 20, hx: -22 }]], true, CHAO), f: (t, P) => drag(P, RASTO, t / RASTO.T, 1), ev: [0, 1].flatMap(n => [[(n + 0.02) * RASTO.T, 'palma', 0.9], [(n + 0.52) * RASTO.T, 'punho', 0.9], [(n + 0.25) * RASTO.T, 'arrasta', 0.7], [(n + 0.75) * RASTO.T, 'arrasta', 0.7]])
  },
  galope: {
    nome: 'Rasto depressa', texto: 'Ninguém carrega mais ninguém. Ele vem sozinho, e vem mais rápido do que os nove.', dur: GALOPE.T * 4, loop: true, fase: 2, chao: GALOPE.L / (GALOPE.duty * GALOPE.T), cam: [54, 7, 223],
    c: poses(GALOPE.T * 4, [[0, { ...CHAO, tx: 24, cx: 24, nx: -18, hx: -26, jx: 16, ...W(-50, 4), eye: 2.4 }]], true, CHAO), f: (t, P) => { const ph = t / GALOPE.T; drag(P, GALOPE, ph, 1.05); add(P, 'by', 2.5 + 2.5 * wave(2 * ph, 0.2)); add(P, 'brx', -4 * wave(2 * ph, 0.35)); add(P, 'jx', 5 * wave(2 * ph, 0.4)); }, ev: [0, 1, 2, 3].flatMap(n => [[(n + 0.02) * GALOPE.T, 'palma', 1.2], [(n + 0.52) * GALOPE.T, 'punho', 1.2], [(n + 0.3) * GALOPE.T, 'arrasta', 0.9]])
  },
  garra: {
    nome: 'Mão na areia', texto: 'Ele bate como quem quer acordar o chão.', dur: 1.35, aviso: 0.34, lugar: 'frente', fase: 2, cam: [-38, 8, 193], alvo: [14, 62, 40], empurra: [0.1, 0, 0.8], mao: true,
    c: poses(1.35, [[0.26, { ...E2(38, 66, 16), eF: -10, brx: -6, tx: 2, cx: 2, cy: 18, cz: 8, hx: -8, hy: -14, by: 3, jx: 14, eye: 2.4 }], [0.31, { ...E2(38, 69, 14) }], [0.42, { ...E2(18, 6, 62), eF: -20, brx: 8, tx: 24, cx: 28, cy: -12, cz: -6, hx: -22, hy: 8, by: -1, jx: 4, bz: -6 }], [0.62, { ...E2(16, 5, 60), tx: 24, cx: 27 }], [0.95, { ...E2(26, 9, 40), tx: 18, cx: 20, cy: 0, cz: 0 }]], false, CHAO), f: () => { }, ev: [[0.43, 'golpe', 1, 0.07], [0.42, 'palma', 1.6], [0.9, 'arrasta', 0.6]], rastro: [0.33, 0.45]
  },
  corte: {
    nome: 'Rente', texto: 'A espada agora anda na altura dos joelhos. Vai e volta, e a volta vem antes de você acreditar.', dur: 2.2, aviso: 0.42, lugar: 'frente', fase: 2, cam: [-28, 14, 244], alvo: [-4, 84, 110], empurra: [0.9, 0, 0.2],
    c: poses(2.2, [[0.30, { ...G2(-58, 26, 0), ...W(-112, 6), cy: -28, ty: -10, tx: 12, cx: 12, hy: 32, by: 2, eye: 2.4 }], [0.38, { ...G2(-58, 24, -4), ...W(-120, 5), cy: -31 }], [0.50, { ...G2(-30, 14, 46), ...W(-20, -5), cy: -2, ty: 0, tx: 24, cx: 26, hy: 4, bz: -4 }], [0.60, { ...G2(10, 15, 46), ...W(52, -5), cy: 24, ty: 9, hy: -18 }], [0.76, { ...G2(22, 20, 34), ...W(96, 0), cy: 32, hy: -28 }], [1.0, { ...G2(22, 24, 32), ...W(104, 2), cy: 34, ty: 11, hy: -34, tx: 18, cx: 20, jx: 16 }], [1.12, { ...G2(-20, 14, 48), ...W(8, -5), cy: 2, ty: 0, tx: 25, cx: 27, hy: 0 }], [1.22, { ...G2(-54, 16, 26), ...W(-64, -4), cy: -22, ty: -9, hy: 22 }], [1.4, { ...G2(-58, 20, 6), ...W(-108, 2), cy: -28, hy: 28, tx: 20, cx: 20, jx: 4 }], [1.75, { ...G2(-46, 18, 18), ...W(-60, 0), cy: -10, ty: 0 }]], false, CHAO), f: () => { }, ev: [[0.53, 'golpe', 1, 0.05], [0.54, 'risca', 1], [1.14, 'golpe', 1.1, 0.08], [1.15, 'risca', 1], [0.95, 'palma', 0.7]], rastro: [0.40, 0.70], rastro2: [1.02, 1.32]
  },
  bote: {
    nome: 'Bote', texto: 'Os dois braços dobram ao mesmo tempo. Ele nunca andou, mas sabe cair em cima de alguém.', dur: 3.1, aviso: 1.08, lugar: 'longe', fase: 2, cam: [-58, 10, 294], olha: 60, alvo: [-14, 208, 20], empurra: [0, 0, 1], alto: 1.5, pesado: 1,
    c: poses(3.1, [[0.5, { by: 1, bz: -22, brx: 9, tx: 28, cx: 28, hx: -34, nx: -18, ...E2(36, 5, 22), ...G2(-42, 9, 14), ...W(-120, 6), eye: 2.8, jx: 8 }], [0.74, { bz: -25, tx: 30, cx: 30 }], [0.88, { by: 6, bz: 0, brx: -10, tx: 6, cx: 4, hx: -20, ...E2(40, 24, -10), ...G2(-46, 60, 6), ...W(-10, 60, 90), jx: 30, px: 16 }], [1.14, { ...E2(44, 66, 30), ...G2(-38, 78, 0), ...W(0, 112, 90), brx: -4, tx: -4, cx: -12, px: 20 }], [1.22, { ...G2(-34, 70, 30), ...W(0, 60, 90), cx: 2 }], [1.32, { by: -2, bz: -8, brx: 10, tx: 26, cx: 30, hx: -26, ...E2(34, 5, 36), ...G2(-26, 12, 56), ...W(2, -8, 90), jx: 6, px: 0 }], [1.9, { bz: -8, tx: 26, cx: 29, ...E2(34, 5, 36), ...G2(-26, 12, 55), ...W(2, -8, 90) }], [2.4, { tx: 18, cx: 20, bz: -14 }]], false, CHAO),
    f: (t, P) => { const u = clamp((t - 0.78) / 0.52, 0, 1); P.y = 52 * salta(t, 0.78, 1.30); P.z = 148 * (0.7 * u + 0.3 * ease(0, 1, u)); add(P, 'cx', 1.5 * shake(t, 1.5, 1.9, 30)); }, ev: [[0.5, 'arrasta', 0.9], [0.80, 'palma', 1.5], [0.82, 'uiva', 1], [1.30, 'enterra', 1.5, 0.12], [1.305, 'golpe', 1.3, 0.02], [1.33, 'tomba', 1.2], [2.3, 'arranca', 0.8]], rastro: [1.12, 1.33], solto: true
  },
  sorve: {
    nome: 'O último gole', texto: 'As duas mãos entram na areia até o pulso. Tudo que é água num raio de trinta passos começa a andar na direção dele.', dur: 4.3, aviso: 1.0, lugar: 'volta', fase: 2, cam: [-30, 20, 319], olha: 20, alvo: [20, 150, 60], empurra: [0.2, 0, 1], alto: 1.8, pesado: 1,
    c: poses(4.3, [[0.45, { ...E2(38, 52, 30), ...G2(-42, 52, 30), ...W(0, -80, 0), tx: 0, cx: -4, hx: -20, by: 4, jx: 20, eye: 2.8 }], [0.62, { ...E2(38, 56, 28), ...G2(-42, 88, 28), ...W(0, -86) }], [0.76, { ...E2(34, 3, 36), ...G2(-36, 66, 38), ...W(0, -87), tx: 24, cx: 26, hx: 4, by: -1, jx: 2, eye: 1.6 }], [1.0, { hx: 10, cor: 3 }], [2.7, { ...E2(34, 3, 36), ...G2(-36, 64, 38), ...W(0, -87), tx: 26, cx: 29, hx: 12, by: -2, cor: 6.5, eye: 3.4 }], [2.86, { ...E2(50, 58, 20), ...G2(-50, 78, 18), ...W(-60, 30), tx: -8, cx: -18, hx: -34, nx: -14, jx: 36, by: 6, eye: 3.8, cor: 7 }], [3.3, { ...E2(48, 54, 20), ...G2(-50, 74, 18), ...W(-64, 28), tx: -6, cx: -15, hx: -30, jx: 28, cor: 4 }], [3.8, { jx: 6, by: 1 }]], false, CHAO),
    f: (t, P) => { const a = shake(t, 1.0, 2.8, 37) * (0.4 + 0.6 * ease(1, 2.7, t)); add(P, 'cx', 1.6 * a); add(P, 'hz', 2.4 * a); add(P, 'ty', 1.2 * shake(t, 1, 2.8, 29)); P.fura = 9 * ease(0.7, 0.78, t) * (1 - ease(2.7, 2.8, t)); }, ev: [[0.77, 'palma', 1.5], [0.78, 'crava', 1], [1.0, 'suga', 0.7], [1.4, 'suga', 0.8], [1.8, 'suga', 0.9], [2.2, 'suga', 1], [2.55, 'suga', 1.1], [2.84, 'estoura', 1.4, 0.1], [2.86, 'golpe', 1.3, 0.02]]
  },
  furia: {
    nome: 'Fúria', texto: 'A mão, a espada, a espada de novo, e a mão outra vez. Depois as duas.', dur: 4.9, aviso: 0.34, lugar: 'frente', fase: 2, cam: [-38, 10, 244], alvo: [4, 70, 50], empurra: [0, 0, 0.7], alto: 1.4, pesado: 1, c: {},
    f: (t, P) => { Object.assign(P, emenda(t, [[0, 'garra', 0, 1], [0.60, 'corte', 0.14, 1.08, 0.18], [1.78, 'garra', 0.12, 1.05, 0.20], [2.34, 'martelo', 0.16, 1, 0.24]])); }, ev: [[0.43, 'golpe', 0.9, 0.04], [0.42, 'palma', 1.5], [0.96, 'golpe', 0.9, 0.04], [0.97, 'risca', 1], [1.53, 'golpe', 1, 0.05], [1.54, 'risca', 1], [2.07, 'palma', 1.6], [2.08, 'golpe', 1, 0.05], [2.4, 'uiva', 1], [2.98, 'enterra', 1.5, 0.13], [2.985, 'golpe', 1.3, 0.02], [3.7, 'arranca', 0.9]], rastro: [0.33, 0.45], mao: true, rastro2: [0.84, 1.12], rastro3: [2.82, 3.02]
  },
  martelo: {
    nome: 'Com as duas mãos', texto: 'Ele se ergue inteiro em cima do nada, e desce.', dur: 2.7, aviso: 0.72, lugar: 'frente', fase: 2, cam: [-56, 9, 244], alvo: [-6, 96, 30], empurra: [0, 0, 0.7], alto: 1.5, pesado: 1,
    c: poses(2.7, [[0.42, { ...G2(-28, 92, 4), ...W(0, 104, 90), ...E2(6, 82, 14), brx: -10, tx: -8, cx: -14, by: 5, hx: -4, jx: 26, eye: 3 }], [0.68, { ...G2(-26, 96, -4), ...W(0, 120, 90), ...E2(4, 86, 8), tx: -10, cx: -18, by: 6 }], [0.76, { ...G2(-22, 74, 40), ...W(0, 42, 90), ...E2(6, 66, 40), cx: 6, tx: 6 }], [0.84, { ...G2(-20, 12, 58), ...W(0, -8, 90), ...E2(10, 12, 52), brx: 10, tx: 26, cx: 30, by: -2, hx: -24, jx: 4 }], [1.4, { ...G2(-20, 12, 57), ...W(0, -8, 90), ...E2(10, 12, 51), tx: 26, cx: 29, by: -2 }], [1.9, { tx: 18, cx: 20, ...E2(24, 8, 38), by: 0 }]], false, CHAO),
    f: (t, P) => { add(P, 'cx', 1.5 * shake(t, 1.0, 1.4, 30)); }, ev: [[0.25, 'uiva', 0.9], [0.84, 'enterra', 1.5, 0.13], [0.845, 'golpe', 1.3, 0.02], [1.55, 'arranca', 0.9]], rastro: [0.69, 0.86]
  },
  queda: {
    nome: 'Enfim', texto: 'A espada fica. Ele abre o vidro que guardaram no peito dele, e vê que era água. Derrama na areia, e deita.', dur: 15, fase: 2, cam: [28, 8, 202], fim: 1,
    c: poses(15, [[0.12, { bz: -20, cx: 0, tx: 4, hx: -32, hz: 14, cy: -10, jx: 24, eye: 2.4, cor: 4 }], [0.8, { bz: -15, tx: 22, cx: 24, hx: 6, hz: -10, cy: 6, eye: 1, cor: 2.4, jx: 10 }], [1.7, { ...E2(34, 5, 40), tx: 24, cx: 27, hx: 2, hz: 6 }], [2.5, { tx: 12, cx: 12, hx: 4, hz: 4, cy: 0, ...E2(30, 5, 30), jx: 4, eye: 0.9 }], [3.5, { ...E2(9, 34, 34), eF: 50, eT: 50, tx: 2, cx: 2, hx: 16, nx: 5, hy: 4, hz: 0, cor: 3 }], [4.8, { ...E2(8, 33, 33), tx: 2, cx: 2, hx: 17, nx: 5, hz: 4, cor: 4.5, eye: 1.3 }], [5.5, { ...E2(12, 42, 47), eF: 60, eT: 90, tx: 3, cx: 3, nx: 2, hx: 8, hz: -6, cor: 3.5, eye: 1.5, jx: 8 }], [7.2, { ...E2(12, 43, 47), eF: 62, eT: 90, tx: 3, cx: 3, nx: 2, hx: 9, hz: 5, eye: 1.3, jx: 8 }], [8.2, { ...E2(20, 9, 44), eF: 20, eT: 150, tx: 16, cx: 16, hx: 8, hz: 0, cor: 2 }], [9.4, { ...E2(20, 6, 44), eF: 10, eT: 150, tx: 17, cx: 18, hx: 6, eye: 1, jx: 4, by: 0, brz: 0 }], [11.0, { ...E2(26, 4, 50), brx: 20, tx: 30, cx: 26, cy: 10, cz: -8, nx: -8, hx: -14, hy: 20, hz: 34, by: 3, eye: 0.3, cor: 1.4, px: -18 }], [11.8, { eye: 0, jx: 0 }], [15, { ...E2(26, 4, 50), brx: 20, tx: 31, cx: 26, cy: 10, cz: -8, nx: -8, hx: -13, hy: 20, hz: 36, by: 3, eye: 0, cor: 1.2, jx: 0, px: -18, eT: 150, eF: 10, bz: -15 }]], false, CHAO),
    f: (t, P) => { P.larga = ease(0.85, 0.95, t); const q = clamp((t - 0.9) / 0.35, 0, 1); P.fx = -40 - 12 * q; P.fz = 28 + 16 * q; P.fy = 14 - 11 * q * q; P.fY = -24 - 34 * q; P.fP = -6 + 6 * q; P.fR = 90 * q - 90 * q; P.some = ease(11.9, 14.2, t); P.cai = ease(12.4, 13.6, t); add(P, 'ey', 0.6 * shake(t, 5.5, 7.2, 19)); const a = ease(2.5, 3, t) * (1 - ease(10, 11, t)), b = Math.sin(2 * Math.PI * t / 1.9); add(P, 'cx', -1.8 * a * b); },
    ev: [[0.02, 'golpe', 1.2, 0.13], [0.04, 'estala', 1], [0.5, 'palma', 0.9], [1.25, 'tine', 1.2], [1.7, 'palma', 1], [2.7, 'suspira', 0.8], [4.2, 'vidro', 0.6], [5.5, 'suspira', 0.6], [7.9, 'agua', 1], [8.4, 'agua', 1], [8.9, 'agua', 0.8], [10.9, 'tomba', 0.6], [11.3, 'suspira', 0.5], [12.2, 'areia', 1], [13.0, 'areia', 1], [13.6, 'pousa', 1]]
  }
};
const CARGA = [[0.96, 0], [1.16, 0.08], [1.9, 0.82], [2.3, 1], [3.5, 1]], VOO = [[4, 0.84, 1.30, 14, 142], [5, 0.86, 1.44, -22, 156], [3, 0.88, 1.58, -4, 170], [1, 0.90, 1.66, 34, 160], [2, 0.92, 1.80, -40, 138]];
CLIPS.jarros.ev.push(...VOO.map(([, , t, x, z]) => [t, 'caco', [x, z], 1])); CLIPS.jarros.ev.sort((a, b) => a[0] - b[0]);

function raw(name, t) { const c = CLIPS[name], P = { ...REST }; for (const q in c.c) P[q] = curve(c.c[q], t); if (c.f) c.f(t, P); return P; }
function pose(name, t) { const P = raw(name, t), c = CLIPS[name]; if (P.gi && !CLIPS[name].volta) P.gi = ((P.gi + 180) % 360 + 360) % 360 - 180; if (c.fase === 2 && !c.fim) { P.eye = Math.max(P.eye, 1.9); P.cor = Math.max(P.cor, 2.4); } return P; }
function crossfade(a, b, w) { if (w <= 0) return a; if (w >= 1) return b; const o = {}; for (const q of new Set([...Object.keys(a), ...Object.keys(b)])) { if (/^j\d/.test(q)) { if (b[q] !== undefined) o[q] = b[q]; continue; } const d = REST[q] || 0, x = a[q] === undefined ? d : a[q], y = b[q] === undefined ? d : b[q]; o[q] = x + (y - x) * w; } if (b.leito === 1) o.leito = 1; return o; }
const pisa = crossfade;
// A longer movement made of stretches of the others: [when it begins, movement, from which instant, pace, seconds of passage]
function emenda(t, L) { let A = null; for (let i = 0; i < L.length && (!i || t >= L[i][0]); i++) { const [at, nome, de, passo, troca] = L[i], ate = i + 1 < L.length ? L[i + 1][0] + (L[i + 1][4] || 0.2) : 1e9, Q = raw(nome, clamp(de + (Math.min(t, ate) - at) * passo, 0, CLIPS[nome].dur)); A = A ? pisa(A, Q, ease(0, troca || 0.2, t - at)) : Q; } return A; }
