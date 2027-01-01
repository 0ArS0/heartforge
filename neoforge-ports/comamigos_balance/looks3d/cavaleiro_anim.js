// How the Knight without an Oath moves. No drawing here: this file is what goes to the game.
// Space: px, x = his left, y up, z = where he looks. A pose is a bag of channels (all 0 at rest); solve() makes the bones of it:
// hooves are told where to stand and the legs follow, the hand is told where the weapon is and the arm follows.
'use strict';
const rad = Math.PI / 180, V = {
  add: (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]], sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], mul: (a, k) => [a[0] * k, a[1] * k, a[2] * k],
  dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  len: a => Math.hypot(a[0], a[1], a[2]), norm: a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; },
  mix: (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]
};
const I3 = [1, 0, 0, 0, 1, 0, 0, 0, 1];
const M = {
  rmul(a, b) { const o = new Array(9); for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) o[i * 3 + j] = a[i * 3] * b[j] + a[i * 3 + 1] * b[3 + j] + a[i * 3 + 2] * b[6 + j]; return o; },
  rv: (r, v) => [r[0] * v[0] + r[1] * v[1] + r[2] * v[2], r[3] * v[0] + r[4] * v[1] + r[5] * v[2], r[6] * v[0] + r[7] * v[1] + r[8] * v[2]],
  rt: r => [r[0], r[3], r[6], r[1], r[4], r[7], r[2], r[5], r[8]],
  mul: (a, b) => ({ r: M.rmul(a.r, b.r), t: V.add(M.rv(a.r, b.t), a.t) }),
  at: (m, v) => V.add(M.rv(m.r, v), m.t),
  rx(a) { const c = Math.cos(a * rad), s = Math.sin(a * rad); return [1, 0, 0, 0, c, -s, 0, s, c]; },
  ry(a) { const c = Math.cos(a * rad), s = Math.sin(a * rad); return [c, 0, s, 0, 1, 0, -s, 0, c]; },
  rz(a) { const c = Math.cos(a * rad), s = Math.sin(a * rad); return [c, -s, 0, s, c, 0, 0, 0, 1]; },
  rot: (x, y, z) => M.rmul(M.ry(y || 0), M.rmul(M.rx(x || 0), M.rz(z || 0))),
  about: (p, r) => ({ r, t: V.sub(p, M.rv(r, p)) }),
  move: t => ({ r: I3, t }),
  cols: (x, y, z) => [x[0], y[0], z[0], x[1], y[1], z[1], x[2], y[2], z[2]],
  basis(y, x) { y = V.norm(y); x = V.norm(V.sub(x, V.mul(y, V.dot(x, y)))); return M.cols(x, y, V.cross(x, y)); },
  mix(a, b, t) { if (t <= 0) return a; if (t >= 1) return b; const c = a.map((v, i) => v + (b[i] - v) * t); return M.basis([c[1], c[4], c[7]], [c[0], c[3], c[6]]); },
  turn(a, b) { // the shortest turn that takes a to b
    a = V.norm(a); b = V.norm(b); const c = V.dot(a, b), v = V.cross(a, b);
    if (c < -0.9999) return [-1, 0, 0, 0, -1, 0, 0, 0, 1];
    const k = 1 / (1 + c), [x, y, z] = v;
    return [1 - k * (y * y + z * z), k * x * y - z, k * x * z + y, k * x * y + z, 1 - k * (x * x + z * z), k * y * z - x, k * x * z - y, k * y * z + x, 1 - k * (x * x + y * y)];
  }
};
const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), ease = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const wave = (ph, at) => Math.cos(2 * Math.PI * (ph - (at || 0)));

// a curve through its keys that never goes past them (Fritsch-Carlson)
function curve(k, t) {
  const n = k.length;
  if (t <= k[0][0]) return k[0][1];
  if (t >= k[n - 1][0]) return k[n - 1][1];
  if (!k.m) {
    const d = [], m = new Array(n).fill(0);
    for (let i = 0; i < n - 1; i++) d.push((k[i + 1][1] - k[i][1]) / (k[i + 1][0] - k[i][0]));
    for (let i = 1; i < n - 1; i++) if (d[i - 1] * d[i] > 0) {
      const a = k[i][0] - k[i - 1][0], b = k[i + 1][0] - k[i][0], u = 2 * b + a, v = b + 2 * a;
      m[i] = (u + v) / (u / d[i - 1] + v / d[i]);
    }
    k.m = m;
  }
  let i = 0; while (t > k[i + 1][0]) i++;
  const h = k[i + 1][0] - k[i][0], s = (t - k[i][0]) / h, s2 = s * s, s3 = s2 * s;
  return (2 * s3 - 3 * s2 + 1) * k[i][1] + (s3 - 2 * s2 + s) * h * k.m[i] + (3 * s2 - 2 * s3) * k[i + 1][1] + (s3 - s2) * h * k.m[i + 1];
}

// ------------------------------------------------------------------------------------------------ bones
const Rig = {
  load(d) {
    this.names = d.bones.map(b => b[0]); this.ix = {}; this.par = {}; this.piv = {};
    this.pe = !!d.pe; d.bones.forEach((b, i) => { this.ix[b[0]] = i; this.par[b[0]] = b[1]; this.piv[b[0]] = b[2]; });
    this.softs = d.softs; this.count = d.bones.length + d.softs.reduce((a, s) => a + s.rows * s.cols, 0);
    const limb = (h, k, f, turn) => { // a limb of two bones at rest
      const P = this.piv, H = P[h], K = P[k], F = Array.isArray(f) ? f : P[f], dir = V.norm(V.sub(F, H)), off = V.sub(V.sub(K, H), V.mul(dir, V.dot(V.sub(K, H), dir)));
      const pole = turn || V.norm(off), n = V.cross(dir, V.norm(V.sub(pole, V.mul(dir, V.dot(pole, dir)))));
      return { h, k, H, K, F, a: V.len(V.sub(K, H)), b: V.len(V.sub(F, K)), pole, Bu: M.rt(M.basis(V.sub(K, H), n)), Bl: M.rt(M.basis(V.sub(F, K), n)) };
    };
    const A = { aL: limb('upL', 'foL', 'haL'), tL: limb('thL', 'shL', [11.8, 19, 6.4]), tR: limb('thR', 'shR', [-11.8, 19, 6.4]), eL: limb('thL', 'shL', 'ftL'), eR: limb('thR', 'shR', 'ftR'), aR: limb('upR', 'foR', 'haR') };
    if (this.pe) { const pe = ['chest', 'head', 'thR']; this.BODY = [['seat', [0, 32, -3], [0, 42, -3], 7.6], ...this.BODY.filter(b => pe.includes(b[0])), ['shR', [-11.5, 31, 8.6], [-11.6, 22, 6.4], 3.0], ['thL', [6, 38, -1], [11, 33.5, 8.5], 3.6]]; this.limb = A; return; }
    this.limb = { ...A,
      FL: limb('uFL', 'lFL', 'fFL', [0, 0, 1]), FR: limb('uFR', 'lFR', 'fFR', [0, 0, 1]), HL: limb('uHL', 'lHL', 'fHL', [0, 0, -1]), HR: limb('uHR', 'lHR', 'fHR', [0, 0, -1]),
    };
  },
  bend(B, L, H, F, pole, slip) { // two bones from H that reach for F; slip = how far the shoulder gives
    let d = V.sub(F, H), l = V.len(d), dir = V.norm(d); const most = L.a + L.b - 0.06;
    if (slip && l > most) { H = V.add(H, V.mul(dir, Math.min(slip, l - most))); d = V.sub(F, H); l = V.len(d); }
    l = clamp(l, Math.abs(L.a - L.b) + 1.2, most); F = V.add(H, V.mul(dir, l));
    const p = V.norm(V.sub(pole, V.mul(dir, V.dot(pole, dir)))), n = V.cross(dir, p), c = clamp((L.a * L.a + l * l - L.b * L.b) / (2 * L.a * l), -1, 1);
    const K = V.add(H, V.add(V.mul(dir, L.a * c), V.mul(p, L.a * Math.sqrt(1 - c * c))));
    const ru = M.rmul(M.basis(V.sub(K, H), n), L.Bu), rl = M.rmul(M.basis(V.sub(F, K), n), L.Bl);
    B[L.h] = { r: ru, t: V.sub(H, M.rv(ru, L.H)) }; B[L.k] = { r: rl, t: V.sub(K, M.rv(rl, L.K)) };
    return F;
  },
  // what the weapon and the shield may not go through: bone, from, to, radius
  BODY: [['body', [0, 28.5, -8], [0, 28, 15], 9.2], ['rump', [0, 29.5, -19], [0, 28.5, -8], 9.4], ['neck1', [0, 35, 17], [0, 42, 21], 5.4], ['neck2', [0, 42, 21], [0, 50, 25], 4.8], ['hhead', [0, 51, 26], [0, 41, 38], 4.2],
    ['chest', [0, 47, -3], [0, 53, -3], 7.4], ['head', [0, 62, -2], [0, 67, -2], 5.4], ['thR', [-6, 38, -1], [-11, 33.5, 8.5], 4.0], ['shR', [-11.5, 31, 8.6], [-11.8, 20, 6.4], 3.4], ['uHR', [-5.6, 25, -17], [-6.2, 14.5, -22], 4.6]],
  near(p, q, a, b) { // nearest points of two segments -> how far along each
    const u = V.sub(q, p), v = V.sub(b, a), w = V.sub(p, a), A = V.dot(u, u), b2 = V.dot(u, v), C = V.dot(v, v), D = V.dot(u, w), E = V.dot(v, w), den = A * C - b2 * b2;
    let s = den > 1e-6 ? clamp((b2 * E - C * D) / den, 0, 1) : 0.5; const t = clamp((b2 * s + E) / C, 0, 1); s = clamp((b2 * t - D) / A, 0, 1); return [s, t];
  },
  clear(B, G, r, grip, sink) { // turns the weapon about the hand (or moves the hand) until nothing is inside the body or the ground
    const cap = this.BODY.map(([b, p, q, k]) => [M.at(B[b], p), M.at(B[b], q), k]), at = (h, a) => V.add(G, M.rv(r, [0, h + 46 - grip, a]));
    const push = (p, by) => { // p = the point that has to move, by = where to: near the hand the hand moves, far from it the shaft turns
      const arm = V.sub(p, G), l = V.len(arm), hand = 1 - ease(2, 18, l); G = V.add(G, V.mul(by, hand)); if (hand > 0.999) return;
      const to = V.add(arm, V.mul(by, 1 - hand)); r = M.rmul(M.turn(arm, to), r);
    };
    const out = M.rv(B.body.r, [-1, 0, 0]), chestOut = M.rv(B.chest.r, V.norm([-1, 0, 0.35]));                 // always to his right, so that it never changes its mind
    for (let it = 0; it < 9; it++) {
      for (const [lo, hi, a, w] of [[-41, 53, 0, 1.3], [24, 40, 9, 0.7], [29, 31, -8, 0.7]]) cap.forEach(([p, q, k], n) => {
        const x = at(lo, a), y = at(hi, a), [s, t] = this.near(x, y, p, q), c = V.add(x, V.mul(V.sub(y, x), s)), o = V.add(p, V.mul(V.sub(q, p), t)), d = V.sub(c, o), R = k + w; if (V.dot(d, d) >= R * R) return;
        const e = this.BODY[n][0] === 'chest' || this.BODY[n][0] === 'head' ? chestOut : out, side = V.dot(d, e), rest = Math.max(0, V.dot(d, d) - side * side), need = Math.sqrt(Math.max(0, R * R - rest)) - side; if (need > 0) push(c, V.mul(e, need * 0.7));
      });
      const butt = at(-42, 0); if (butt[1] < -1) { const up = M.rv(r, [0, 1, 0])[1], k = ease(0.45, 0.8, up); if (k > 0) grip -= k * (-1 - butt[1]) / up; if (k < 1) push(butt, [0, (1 - k) * (-1 - butt[1]), 0]); }
      for (const q of [[53, 0], [31, 12], [40, 9], [22, 7]]) { const c = at(...q); if (c[1] < -sink) push(c, [0, (-sink - c[1]) * 0.8, 0]); }
    }
    return [G, r, grip];
  },
  shieldOut(B) { // how far the shield is inside the horse or the rider's leg
    let most = 0, by = null; for (const [b, p, q, k] of this.BODY) { if (b === 'thR' || b === 'shR' || b === 'uHR' || b === 'chest' || b === 'head' || b === 'thL') continue; const a = M.at(B[b], p), e = M.at(B[b], q); for (const y of [25, 31, 37, 43, 49, 53]) for (const z of [-6, 0, 6, 10]) { const c = M.at(B.foL, [17.0, y, z]), [, t] = this.near(c, V.add(c, [0, 0.01, 0]), a, e), d = V.sub(c, V.add(a, V.mul(V.sub(e, a), t))), l = V.len(d), deep = k + 0.8 - l; if (deep > 0) { const e = M.rv(B.body.r, [1, 0, 0]), sd = V.dot(d, e), need = Math.sqrt(Math.max(0, (k + 0.8) ** 2 - Math.max(0, l * l - sd * sd))) - sd; if (need > most) { most = need; by = V.mul(e, need); } } } } return by;
  },
  // on his own feet the shield is before him: it lies on the forearm, as upright as the arm lets it, and its foot swings out where the leg comes forward
  LEGS: [['chest', [0, 47, -3], [0, 53, -3], 7.4], ['torso', [0, 38, -3], [0, 42, -3], 6.8], ['seat', [0, 32, -3], [0, 40, -3], 6.8], ['thL', [5.4, 38, -2], [11.2, 33.4, 9], 3.9], ['shL', [11.3, 32, 9], [11.8, 20, 6.4], 3.3], ['thR', [-5.4, 38, -2], [-11.2, 33.4, 9], 3.9], ['head', [0, 62, -2], [0, 67, -2], 5.4]],
  held(B, ape, roll, out) {
    const pv = this.piv, E = M.at(B.foL, pv.foL), W = M.at(B.foL, pv.haL), f = V.norm(V.sub(W, E)), up = V.norm(V.add([0, 1, 0], M.rv(B.chest.r, [0, 1, 0])));
    let u = V.sub(up, V.mul(f, V.dot(up, f))); const l = V.len(u), own = M.rv(B.foL.r, [0, 1, 0]), o = V.norm(V.sub(own, V.mul(f, V.dot(own, f)))); u = V.norm(V.mix(o, l > 1e-4 ? V.mul(u, 1 / l) : o, ease(0.2, 0.55, l)));
    const q = clamp(Math.atan2(V.dot(up, f), Math.max(0.05, V.dot(up, u))), -0.5, 0.5), c = Math.cos(q), s = Math.sin(q), y0 = V.add(V.mul(u, c), V.mul(f, s)), z0 = V.sub(V.mul(f, c), V.mul(u, s)), x0 = V.cross(y0, z0);
    const caps = this.LEGS.map(([b, p, e, k]) => [M.at(B[b], p), M.at(B[b], e), k + 1.2]), mid = V.mix(E, W, 0.5), HOLD = [17.6, 41, 2];
    const at = (a, far) => { const C = Math.cos(a), S = Math.sin(a), x = V.add(V.mul(x0, C), V.mul(y0, S)), y = V.sub(V.mul(y0, C), V.mul(x0, S)), r = [x[0], y[0], z0[0], x[1], y[1], z0[1], x[2], y[2], z0[2]]; return { r, t: V.sub(V.add(mid, V.add(V.mul(x, 3.5 + far), V.mul(y, -2))), M.rv(r, HOLD)) }; };
    const into = m => { let low = 0, high = 0; for (const y of [24, 29, 34, 39, 44, 49, 53]) for (const z of [-5.5, -2, 2, 6, 9.5]) { const p = M.at(m, [17.3 - 0.045 * (z - 2) ** 2, y, z]); for (const [a, b, k] of caps) { const [, t] = this.near(p, V.add(p, [0, 0.01, 0]), a, b), d = k - V.len(V.sub(p, V.mix(a, b, t))); if (d > 0) { if (y < 40) low = Math.max(low, d); else high = Math.max(high, d); } } } return [low, high]; };
    let a = roll / rad, far = out, m = at(a, far); for (let i = 0; i < 14; i++) { const [low, high] = into(m); if (low < 0.05 && high < 0.05) break; a += low * 0.06; far += high * 0.7; if (a > 0.75) { far += low * 0.5; a = 0.75; } m = at(a, far); }
    if (ape >= 1) return m; const r = M.mix(B.foL.r, m.r, ape), h = V.mix(M.at(B.foL, HOLD), M.at(m, HOLD), ape); return { r, t: V.sub(h, M.rv(r, HOLD)) };
  },
  solve(P) {
    const B = {}, g = k => P[k] || 0, pv = this.piv, L = this.limb, joint = (up, name, x, y, z) => M.mul(up, M.about(pv[name], M.rot(x, y, z)));
    const root = B.root = { r: M.ry(g('ry')), t: [g('x'), g('y'), g('z')] };
    let b = M.mul(root, M.move([g('bx'), g('by'), g('bz')]));
    if (g('rear')) b = M.mul(b, M.about([0, 22, -17], M.rx(-g('rear'))));
    if (g('buck')) b = M.mul(b, M.about([0, 23, 14], M.rx(g('buck'))));
    let seat; if (this.pe) { seat = B.body = null; } else {
    const body = B.body = joint(b, 'body', g('brx'), g('bry'), g('brz')), rump = B.rump = joint(body, 'rump', g('rrx'), g('rry'), g('rrz'));
    B.neck1 = joint(body, 'neck1', g('n1x'), g('n1y'), g('n1z')); B.neck2 = joint(B.neck1, 'neck2', g('n2x'), g('n2y'), g('n2z'));
    B.hhead = joint(B.neck2, 'hhead', g('hdx'), g('hdy'), g('hdz')); B.jaw = joint(B.hhead, 'jaw', g('jaw'), 0, 0);
    for (const k of ['FL', 'FR', 'HL', 'HR']) {
      const l = L[k], up = k[0] === 'F' ? body : rump, w = clamp(g(k + 'b'), 0, 1), heel = pv['f' + k], sole = [heel[0], 0, heel[2] + 1];
      const to = V.add(sole, [g(k + 'x'), g(k + 'y'), g(k + 'z')]), s = V.mix(M.at(root, to), M.at(body, to), w);
      const r = M.rmul(M.mix(root.r, body.r, w), M.rx(g(k + 'p'))), F = this.bend(B, l, M.at(up, l.H), V.add(s, M.rv(r, [0, 6, -1])), M.rv(body.r, l.pole), 5.5);
      B['f' + k] = { r, t: V.sub(F, M.rv(r, heel)) };
    }
    }
    const P_Y = g('y'), own = M.mul(M.move([g('sx'), g('sy'), g('sz')]), M.about(pv.seat, M.rot(g('srx'), g('sry'), g('srz')))), ape = this.pe ? 1 : clamp(g('ape'), 0, 1);      // ape = how much he stands on his own feet
    if (ape > 0) { const on = M.mul(M.mul(root, M.mul(M.move([g('qx') + (this.pe ? g('bx') * 0.5 : 0), g('qy') - 7.4, g('qz') + 3]), M.about(pv.seat, M.rot(g('qrx'), g('qry') + (this.pe ? g('bry') : 0), g('qrz') + (this.pe ? g('brz') * 0.4 : 0))))), own); if (this.pe) seat = B.body = on; else { const m = M.mul(B.body, own), r = M.mix(m.r, on.r, ape), at = V.mix(M.at(m, pv.seat), M.at(on, pv.seat), ape); seat = { r, t: V.sub(at, M.rv(r, pv.seat)) }; } } else seat = M.mul(B.body, own);
    B.seat = seat; const body = B.body;
    const torso = B.torso = joint(seat, 'torso', g('tx'), g('ty'), g('tz')), chest = B.chest = joint(torso, 'chest', g('cx'), g('cy'), g('cz'));
    B.head = joint(chest, 'head', g('hx'), g('hy'), g('hz'));
    for (const k of ['L', 'R']) {
      const s = k === 'L' ? 1 : -1, h = pv['ft' + k]; if (!ape) { const l = L['t' + k]; this.bend(B, l, M.at(seat, l.H), M.at(body, l.F), M.rv(seat.r, l.pole), 2); B['ft' + k] = B['sh' + k]; continue; }
      const q = 'p' + k, l = L['e' + k], ball = [h[0], 15, h[2] + 5], on0 = M.at(root, [s * 7.2 + g(q + 'x'), g(q + 'y'), 3 + g(q + 'z')]), hip = M.at(seat, l.H); let r0, a0, tip = g(q + 'p'); // a leg that does not reach lifts the heel
      for (let i = 0; i < 12; i++) { r0 = M.rmul(root.r, M.rmul(M.ry(s * 14 + g(q + 'o')), M.rx(tip))); a0 = V.add(on0, M.rv(r0, V.sub(h, ball))); if (V.len(V.sub(a0, hip)) < l.a + l.b - 0.1 || tip >= 66 || on0[1] > P_Y + 3) break; tip += 6; }
      const r = ape < 1 ? M.mix(body.r, r0, ape) : r0, a = ape < 1 ? V.mix(M.at(body, h), a0, ape) : a0, pole = V.norm(V.add(V.mul(M.rv(M.rmul(root.r, M.ry(s * (16 + g(q + 'k')) + g(q + 'o') * 0.6)), [0, 0, 1]), ape), V.mul(M.rv(seat.r, l.pole), 1 - ape + 0.001)));
      const F = this.bend(B, l, M.at(seat, l.H), a, pole, 2.5); B['ft' + k] = { r, t: V.sub(F, M.rv(r, h)) };
    }
    // the weapon leads, the arm follows: yaw, pit and spin are where the shaft points, whatever the horse does under it
    const c = k => P[k] === undefined ? { yaw: -45, pit: 20, spin: 45 }[k] : P[k], wr = M.rmul(M.rmul(root.r, M.ry(g('bry'))), M.rmul(M.ry(c('yaw')), M.rmul(M.rx(c('pit')), M.ry(c('spin')))));
    const sh = M.at(chest, L.aR.H), rest = [-13.6, 42.8, 9.6]; let wrr = wr, G = M.at(chest, V.add(rest, [g('wx'), g('wy'), g('wz')]));
    const far = V.sub(G, sh), l = V.len(far); if (l > 19.6) G = V.add(sh, V.mul(far, 19.6 / l));
    const pR = M.rv(chest.r, M.rv(M.rz(-g('elR')), L.aR.pole)), pL = M.rv(chest.r, M.rv(M.rz(g('elL')), L.aL.pole));
    let grip = pv.arma[1] + g('slide'); [G, wrr, grip] = this.clear(B, G, wrr, grip, 1 + g('crava'));
    const G0 = G; G = this.bend(B, L.aR, sh, G, pR, 3.5); if (V.len(V.sub(G, G0)) > 0.3) [, wrr, grip] = this.clear(B, G, wrr, grip, 1 + g('crava'));
    B.arma = { r: wrr, t: V.sub(G, M.rv(wrr, [0, grip, 0])) };
    const hr = (F, up, now, was) => M.rmul(M.turn(M.rv(F, was), now), F);
    const rR = hr(B.foR.r, 0, M.rv(wrr, [0, 1, 0]), [-0.24, 0.94, 0.24]); B.haR = { r: rR, t: V.sub(G, M.rv(rR, pv.haR)) };
    const lw = clamp(g('lw'), 0, 1), sl = M.at(chest, L.aL.H), lo = [g('lx'), g('ly'), g('lz')], hang = V.add(sl, M.rv(root.r, V.add(V.sub(pv.haL, L.aL.H), lo)));
    let hl = V.mix(M.at(chest, V.add(pv.haL, lo)), hang, lw), poleL = V.mix(pL, M.rv(root.r, L.aL.pole), lw), HL = this.bend(B, L.aL, sl, hl, poleL, 2.5);
    for (let i = 0; i < 5; i++) { const by = this.shieldOut(B); if (!by) break; hl = V.add(HL, V.mul(by, 1.1)); HL = this.bend(B, L.aL, V.add(sl, V.mul(by, 0.25)), hl, V.add(poleL, V.mul(by, 0.06)), 2.5); }
    B.haL = { r: B.foL.r, t: V.sub(HL, M.rv(B.foL.r, pv.haL)) };
    B.esc = ape > 0 ? this.held(B, ape, g('er'), g('ef')) : B.foL;
    if (!this.pe) { const w = ease(0.02, 0.3, ape), h = pv.haL, r = M.mix(B.haL.r, B.body.r, w), a = V.mix(M.at(B.haL, h), M.at(B.body, [0, 38, 6]), w); B.redea = { r, t: V.sub(a, M.rv(r, h)) }; }
    for (const k of ['R', 'L']) { const r = M.mix(chest.r, B['up' + k].r, 0.42), p = pv['pau' + k]; B['pau' + k] = { r, t: V.sub(M.at(chest, p), M.rv(r, p)) }; }
    return B;
  }
};

// ------------------------------------------------------------------------------------------------ cloth, hair, lantern
const Cloth = {
  SOLID: [['rump', [0, 29.5, -19], [0, 28.5, -8], 9.6], ['body', [0, 28.5, -6], [0, 28, 15], 9.0], ['torso', [0, 38, -3], [0, 42, -3], 6.8], ['chest', [0, 47, -3], [0, 53, -3], 7.4], ['upL', [10.6, 52, -3], [14.6, 43, 0], 3.2], ['upR', [-10.6, 52, -3], [-15.4, 43.5, -0.5], 3.2],
  ['seat', [0, 32, -3], [0, 40, -3], 7.4], ['shL', [11.4, 32, 8.6], [11.7, 18, 6.4], 3.2], ['shR', [-11.4, 32, 8.6], [-11.7, 18, 6.4], 3.2],
  ['thL', [6, 38, -1], [11.2, 33.4, 9], 3.6], ['thR', [-6, 38, -1], [-11.2, 33.4, 9], 3.6], ['neck1', [0, 34, 16], [0, 42, 21], 5.2], ['neck2', [0, 42, 21], [0, 50, 25], 4.4], ['uHL', [5.6, 25, -17], [6.2, 14.5, -22], 4.0], ['uHR', [-5.6, 25, -17], [-6.2, 14.5, -22], 4.0]],
  build() {
    this.nets = Rig.softs.map(s => {
      const n = s.rows * s.cols, net = { s, n, p: null, q: null, links: [], rest: s.rest, br: [] };
      const id = (r, c) => r * s.cols + c, link = (a, b, k) => net.links.push([a, b, V.len(V.sub(s.rest[a], s.rest[b])), k]);
      for (let r = 0; r < s.rows; r++) for (let c = 0; c < s.cols; c++) {
        if (r) link(id(r - 1, c), id(r, c), 1);
        if (c) link(id(r, c - 1), id(r, c), 0.55);
        if (r && c) { link(id(r - 1, c - 1), id(r, c), 0.15); link(id(r - 1, c), id(r, c - 1), 0.15); }
        if (r > 1) link(id(r - 2, c), id(r, c), 0.10);
      }
      net.br = s.rest.map((_, i) => M.rt(this.frame(s, s.rest, i, [1, 0, 0])));
      net.on = s.name === 'cape' ? ['rump', 'body', 'torso', 'chest', 'upL', 'upR', 'thL', 'thR', ...(Rig.pe ? ['seat', 'shL', 'shR'] : [])] : s.name === 'tail' ? ['rump', 'uHL', 'uHR'] : s.name.startsWith('hangH') ? ['rump', 'uHL', 'uHR'] : s.name.startsWith('hangF') ? ['body'] : s.name.startsWith('mane') ? ['neck1', 'neck2', 'body'] : s.name === 'plume' ? ['chest'] : [];
      net.pad = s.name === 'cape' ? 2.2 : s.name.startsWith('hang') ? 0.2 : 0.6;
      return net;
    });
    this.lamp = { a: 0, b: 0, va: 0, vb: 0, last: null, v: null }; this.time = 0;
  },
  frame(s, p, i, side) {
    const r = Math.floor(i / s.cols), c = i % s.cols, a = p[Math.max(0, r - 1) * s.cols + c], b = p[Math.min(s.rows - 1, r + 1) * s.cols + c];
    const x = s.cols > 1 ? V.sub(p[r * s.cols + Math.min(s.cols - 1, c + 1)], p[r * s.cols + Math.max(0, c - 1)]) : side;
    return M.basis(V.sub(a, b), x);
  },
  blend(pin, B) { const r = new Array(9).fill(0), t = [0, 0, 0]; for (let k = 0; k < 4; k++) { const w = pin[1][k]; if (!w) continue; const m = B[Rig.names[pin[0][k]]]; for (let i = 0; i < 9; i++) r[i] += m.r[i] * w; for (let i = 0; i < 3; i++) t[i] += m.t[i] * w; } return { r, t }; },
  reset(B) { for (const n of this.nets) { n.p = n.rest.map((v, i) => M.at(this.blend(n.s.pins[i % n.s.cols], B), v)); n.q = n.p.map(v => v.slice()); } this.lamp.last = null; Object.assign(this.lamp, { a: 0, b: 0, va: 0, vb: 0, v: null }); },
  step(B, dt, wind) {
    this.time += dt; const T = this.time, solid = {}; for (const [b, p, q, r] of this.SOLID) if (Rig.ix[b] !== undefined) (solid[b] = solid[b] || []).push([M.at(B[b], p), M.at(B[b], q), r]);
    for (const n of this.nets) {
      const s = n.s, C = s.cols, held = s.held * C, pin = []; for (let c = 0; c < held; c++) pin.push(this.blend(s.pins[c], B));
      for (let i = 0; i < held; i++) { n.q[i] = n.p[i]; n.p[i] = M.at(pin[i], n.rest[i]); }
      for (let i = held; i < n.n; i++) {
        const p = n.p[i], q = n.q[i], row = Math.floor(i / C), gust = (0.6 + 0.4 * Math.sin(T * 1.7 + p[2] * 0.05)) * (1 + 0.5 * Math.sin(T * 5.3 + i * 0.9 + p[1] * 0.12)) * s.wind;
        const a = [wind[0] * gust + 26 * s.wind * Math.sin(T * 3.1 + i * 1.3), -(s.peso || 520) + wind[1] * gust, wind[2] * gust + 20 * s.wind * Math.sin(T * 2.3 + row * 0.8)];
        const o = [0, 1, 2].map(k => p[k] + (p[k] - q[k]) * s.drag + a[k] * dt * dt), to = M.at(pin[i % C], n.rest[i]), m = s.memory * (1 + 2.5 * (1 - row / (s.rows - 1)));
        n.q[i] = p; n.p[i] = V.mix(o, to, m); const top = n.p[i % C][1] + (s.teto === undefined ? 99 : s.teto) - row * 0.5; if (n.p[i][1] > top) { n.p[i][1] += (top - n.p[i][1]) * 0.30; n.q[i][1] += (n.p[i][1] - n.q[i][1]) * 0.5; }
      }
      for (let it = 0; it < 5; it++) {
        for (const [a, b, l, k] of n.links) {
          const d = V.sub(n.p[b], n.p[a]), e = V.len(d) || 1e-6, fa = a < held ? 0 : 1, fb = b < held ? 0 : 1; if (!fa && !fb) continue;
          const c = (e - l) / e * (e > l ? k : k * 0.35) / (fa + fb); if (fa) n.p[a] = V.add(n.p[a], V.mul(d, c)); if (fb) n.p[b] = V.sub(n.p[b], V.mul(d, c));
        }
        if (it % 2 === 0) for (let i = held; i < n.n; i++) {
          for (const k of n.on) for (const [a, b, r] of solid[k] || []) {
            const ab = V.sub(b, a), t = clamp(V.dot(V.sub(n.p[i], a), ab) / V.dot(ab, ab), 0, 1), c = V.add(a, V.mul(ab, t)), d = V.sub(n.p[i], c), l = V.len(d), R = r + n.pad;
            if (l < R) { n.p[i] = V.add(c, V.mul(d, R / (l || 1))); n.q[i] = V.mix(n.q[i], n.p[i], 0.25); }
          }
          if (n.p[i][1] < 0.8) { n.p[i][1] = 0.8; n.q[i] = V.mix(n.q[i], n.p[i], 0.5); }
        }
      }
    }
    if (Rig.pe) return; const L = this.lamp, h = M.at(B.body, Rig.piv.lantern); if (L.last) { const v = V.mul(V.sub(h, L.last), 1 / dt), a = L.v ? V.mul(V.sub(v, L.v), 1 / dt) : [0, 0, 0]; L.v = v; L.va += (-58 * L.a - 1.6 * L.va + clamp(a[2], -900, 900) * 0.055) * dt; L.vb += (-58 * L.b - 1.6 * L.vb - clamp(a[0], -900, 900) * 0.055) * dt; L.a = clamp(L.a + L.va * dt, -1.1, 1.1); L.b = clamp(L.b + L.vb * dt, -0.5, 0.25); } L.last = h;
  },
  bones(B, out) { // matrices of every bone and node, three rows each
    const put = (i, m) => { const o = i * 12; for (let r = 0; r < 3; r++) { out[o + r * 4] = m.r[r * 3]; out[o + r * 4 + 1] = m.r[r * 3 + 1]; out[o + r * 4 + 2] = m.r[r * 3 + 2]; out[o + r * 4 + 3] = m.t[r]; } };
    if (!Rig.pe) { const h = Rig.piv.lantern; B.lantern = { r: M.rmul(B.root.r, M.rot(this.lamp.a / rad, 0, this.lamp.b / rad)), t: null }; B.lantern.t = V.sub(M.at(B.body, h), M.rv(B.lantern.r, h)); }
    Rig.names.forEach((n, i) => B[n] && put(i, B[n]));
    for (const n of this.nets) { const side = M.rv(this.blend(n.s.pins[0], B).r, [1, 0, 0]); for (let i = 0; i < n.n; i++) { const r = M.rmul(this.frame(n.s, n.p, i, side), n.br[i]); put(n.s.first + i, { r, t: V.sub(n.p[i], M.rv(r, n.rest[i])) }); } }
  }
};

// ------------------------------------------------------------------------------------------------ gaits
const GAIT = {
  passo: { T: 1.42, duty: 0.65, L: 20, h: 7, ph: { HL: 0, FL: 0.24, HR: 0.5, FR: 0.74 }, fold: 48 },
  galope: { T: 0.50, duty: 0.27, L: 33, h: 10, ph: { HL: 0, HR: 0.12, FL: 0.40, FR: 0.54 }, fold: 84 }
};
// a dead horse in armour with a dead man on it: each pair of hooves takes the whole weight at once and only then lifts it again. 0 up, 1 all the weight down
const fall = (q, d) => { q = ((q - (d || 0)) % 1 + 1) % 1; return q < 0.13 ? ease(0, 0.13, q) : q < 0.28 ? 1 - 0.20 * ease(0.13, 0.28, q) : 0.8 * (1 - ease(0.34, 0.97, q)); };
function gait(P, kind, ph, k) { // adds a gait of strength k
  const G = GAIT[kind], add = (c, v) => P[c] = (P[c] || 0) + v * k;
  for (const l in G.ph) {
    const q = ((ph - G.ph[l]) % 1 + 1) % 1, hind = l[0] === 'H', c = hind ? 3 : 1; let z, y = 0, p = 0;
    if (q < G.duty) { const s = q / G.duty; z = G.L * (0.5 - s); p = s > 0.8 ? 26 * ease(0.8, 1, s) : -6 * (1 - ease(0, 0.2, s)); }
    else {
      const s = (q - G.duty) / (1 - G.duty), e = ease(0, 1, Math.pow(s, 0.9)); z = G.L * (e - 0.5); y = G.h * Math.pow(Math.sin(Math.PI * Math.min(1, s * 1.02)), 0.9) * (1.25 - 0.5 * s);
      p = s < 0.35 ? 26 + (G.fold - 26) * ease(0, 0.35, s) : G.fold * (1 - ease(0.35, 0.82, s)) - 10 * ease(0.7, 0.95, s);
    }
    add(l + 'z', z + c); add(l + 'y', Math.max(0, y)); add(l + 'p', p);
  }
  if (kind === 'passo') {
    const d = fall(2 * ph, 0.98), late = fall(2 * ph, 0.05), last = fall(2 * ph, 0.12);
    add('by', 0.2 - 2.7 * d); add('brz', 2.3 * wave(ph, 0.1)); add('rry', 3.0 * wave(ph, 0.25)); add('brx', -0.6 + 1.9 * d); add('n1x', 0.5 + 6.4 * late); add('n2x', 1.6 * last); add('hdx', 1 - 4.2 * last);
    add('tz', -2.8 * wave(ph, 0.16)); add('cz', -1.5 * wave(ph, 0.22)); add('tx', -0.8 + 3.4 * late); add('cx', -0.4 + 2.0 * last); add('cy', 2.8 * wave(ph, 0.3)); add('hx', 1.5 - 3.6 * last); add('wy', 0.5 - 1.4 * last); add('ly', 0.4 - 1.1 * last);
  } else {
    add('by', -3.0 + 3.9 * wave(ph, 0.93)); add('brx', 8.0 * wave(ph, 0.63)); add('rrx', -8 * wave(ph, 0.02)); add('n1x', 15 + 8.5 * wave(ph, 0.70)); add('n2x', 3 - 3 * wave(ph, 0.76)); add('hdx', -13 - 5 * wave(ph, 0.74)); add('brz', 1.6 * wave(ph, 0.2));
    add('sy', 1.6 + 1.1 * wave(ph, 0.55)); add('tx', 15 - 5.0 * wave(ph, 0.66)); add('cx', 7 - 2.5 * wave(ph, 0.74)); add('hx', -16 + 2.5 * wave(ph, 0.78)); add('wy', 0.9 * wave(ph, 0.15)); add('ly', 0.8 * wave(ph, 0.1));
  }
}

// ------------------------------------------------------------------------------------------------ what he does
// c = keyed channels [[second, value], ...]; f = what is added by formula; ev = what happens when (blade, hoof, ground); aviso = seconds of warning before it hurts
const k = (...a) => a;
const breath = (P, t, a) => { const b = Math.sin(2 * Math.PI * t / 4); P.by = (P.by || 0) - 0.5 + 0.28 * b * a; P.cx = (P.cx || 0) - 1.3 * b * a; P.hx = (P.hx || 0) + 0.8 * b * a; P.wy = (P.wy || 0) + 0.35 * b * a; P.ly = (P.ly || 0) + 0.3 * b * a; P.n1x = (P.n1x || 0) + 0.9 * Math.sin(2 * Math.PI * t / 4 + 1) * a; };
const both = (o, a, b, keys, late, scale) => { o[a] = keys; o[b] = keys.map(([t, v]) => [t + (late || 0), v * (scale === undefined ? 1 : scale)]); return o; };
const CLIPS = {
  vigilia: {
    nome: 'Vigília', texto: 'Respira, olha em volta, o cavalo sacode a cabeça e raspa o chão.', dur: 8, loop: true, cam: [38, 10, 150],
    c: {
      n1x: k([0, 0], [2.2, 7], [3.4, 5], [3.95, -7], [4.4, 8], [5.2, 0], [8, 0]), hdx: k([0, 0], [3.7, 2], [4.05, -12], [4.45, 16], [5.1, 0], [8, 0]), hdz: k([0, 0], [3.85, 0], [4.02, 15], [4.2, -15], [4.38, 12], [4.56, -8], [4.8, 0], [8, 0]), hdy: k([0, 0], [1.2, 0], [2, 12], [3.2, 12], [3.9, 0], [5.6, -8], [7, -8], [8, 0]),
      jaw: k([0, 0], [3.9, 0], [4.25, 11], [4.7, 0], [8, 0]), hy: k([0, 0], [0.9, 0], [1.8, -34], [3.1, -34], [4.1, 6], [5.3, 26], [6.5, 26], [7.5, 0], [8, 0]), cy: k([0, 0], [1.1, 0], [2.2, -9], [3.3, -9], [4.5, 2], [5.7, 7], [6.8, 7], [7.8, 0], [8, 0]), hx: k([0, 3], [1.8, 6], [3.2, 4], [4.2, 0], [5.3, 4], [8, 3]),
      brz: k([0, 0], [2, 1.3], [4, 0], [6, -1.3], [8, 0]), bx: k([0, 0], [2, 0.7], [4, 0], [6, -0.9], [8, 0]), tz: k([0, 0], [2.2, -1.6], [4.2, 0], [6.2, 1.6], [8, 0]), pit: k([0, 20], [2.4, 23], [4.3, 18], [6, 22], [8, 20]), wx: k([0, 0], [2.3, -0.8], [5, 0.4], [8, 0]),
      FRy: k([0, 0], [5.35, 0], [5.65, 6], [5.95, 5], [6.15, 0.4], [6.5, 0.4], [6.72, 5], [7.0, 0], [8, 0]), FRz: k([0, 0], [5.4, 0], [5.7, 5], [5.95, 10], [6.15, 9], [6.5, -6], [6.75, -4], [7.0, 0], [8, 0]), FRp: k([0, 0], [5.4, 0], [5.65, 46], [5.95, 8], [6.15, 0], [6.5, 26], [6.72, 52], [7.0, 0], [8, 0])
    }, f: (t, P) => breath(P, t, 1), ev: [[6.2, 'raspa', 'FR'], [6.35, 'raspa', 'FR'], [7.0, 'casco', 'FR']]
  },
  passo: { nome: 'Passo', texto: 'Ronda a estrada, sem pressa.', dur: GAIT.passo.T * 2, loop: true, chao: 20 / (0.65 * GAIT.passo.T), cam: [62, 8, 150], c: { hy: k([0, -6], [GAIT.passo.T, 8], [GAIT.passo.T * 2, -6]), n1x: k([0, 3], [2.32, 3]) }, f: (t, P) => gait(P, 'passo', t / GAIT.passo.T, 1), ev: [] },
  galope: {
    nome: 'Galope', texto: 'A arma vai arrastando no chão, soltando faísca.', dur: GAIT.galope.T * 4, loop: true, chao: 33 / (0.27 * GAIT.galope.T), cam: [-62, 7, 165],
    c: { yaw: k([0, -170]), pit: k([0, 129]), spin: k([0, 60]), wx: k([0, -2.5]), wy: k([0, -4]), wz: k([0, -12]), cy: k([0, -9]), ty: k([0, -5]), hy: k([0, 12]), tz: k([0, 3]) },
    f: (t, P) => { gait(P, 'galope', t / GAIT.galope.T, 1); P.pit += 1.6 * wave(t / GAIT.galope.T, 0.4); }, ev: [], risca: true
  },
  desafio: {
    nome: 'Desafio', texto: 'Ele te notou: o cavalo empina, a arma sobe, e depois aponta para você.', dur: 4.8, cam: [30, 4, 175],
    c: {
      by: k([0, 0], [0.55, -4.2], [0.95, -2], [1.4, -1.2], [2.3, -1.5], [2.62, -2], [2.72, -6.2], [2.95, -3.4], [3.4, -1], [4.8, 0]), bz: k([0, 0], [0.5, -3], [1.2, 1], [2.3, 1], [2.75, 2.5], [3.5, 0], [4.8, 0]),
      rear: k([0, 0], [0.5, 0], [0.85, 17], [1.25, 41], [1.55, 46], [1.95, 42], [2.25, 44], [2.45, 31], [2.58, 15], [2.7, 0], [4.8, 0]), rrx: k([0, 0], [0.5, -7], [1.2, 6], [2.3, 5], [2.72, -5], [3.2, 0], [4.8, 0]),
      FLb: k([0, 0], [0.5, 0], [0.8, 1], [2.48, 1], [2.68, 0], [4.8, 0]), FRb: k([0, 0], [0.48, 0], [0.76, 1], [2.46, 1], [2.64, 0], [4.8, 0]),
      FLy: k([0, 0], [0.5, 0], [0.95, 9], [1.3, 7], [1.58, 13], [1.9, 6], [2.2, 11], [2.5, 4], [2.68, 0], [3.55, 0], [3.65, 2.5], [3.78, 0], [4.8, 0]), FLz: k([0, 0], [0.5, 0], [0.95, 2], [1.3, 7], [1.58, 1], [1.9, 9], [2.2, 3], [2.5, 6], [2.68, 2], [3.58, 2], [3.75, 0], [4.8, 0]), FLp: k([0, 0], [0.55, 10], [0.95, 62], [1.3, 24], [1.58, 74], [1.9, 18], [2.2, 62], [2.5, 12], [2.68, 0], [4.8, 0]),
      FRy: k([0, 0], [0.48, 0], [0.85, 12], [1.15, 6], [1.42, 7], [1.74, 13], [2.05, 6], [2.35, 8], [2.64, 0], [4.8, 0]), FRz: k([0, 0], [0.48, 0], [0.85, 1], [1.15, 8], [1.42, 8], [1.74, 1], [2.05, 9], [2.35, 6], [2.64, -1], [3.7, -1], [3.85, 0], [4.8, 0]), FRp: k([0, 0], [0.5, 10], [0.85, 70], [1.15, 20], [1.42, 30], [1.74, 74], [2.05, 18], [2.35, 30], [2.64, 0], [4.8, 0]),
      HLz: k([0, 0], [0.35, 0], [0.5, 3], [3.0, 3], [3.2, 0], [4.8, 0]), HLy: k([0, 0], [0.35, 0], [0.43, 2], [0.5, 0], [3.0, 0], [3.1, 2], [3.2, 0], [4.8, 0]),
      n1x: k([0, 0], [0.5, 16], [1.0, 0], [1.5, 10], [2.2, 8], [2.72, 22], [3.2, 4], [4.8, 0]), n2x: k([0, 0], [0.5, 8], [1.2, 12], [2.2, 14], [2.75, 10], [3.3, 0], [4.8, 0]), hdx: k([0, 0], [0.5, 12], [1.2, 16], [1.5, 6], [1.8, 18], [2.3, 14], [2.8, 6], [3.4, 0], [4.8, 0]), hdz: k([0, 0], [1.2, 0], [1.45, 10], [1.75, -10], [2.05, 8], [2.4, 0], [4.8, 0]), jaw: k([0, 0], [0.9, 0], [1.25, 24], [2.1, 20], [2.5, 4], [4.8, 0]),
      tx: k([0, 0], [0.5, 9], [1.2, 24], [1.6, 27], [2.3, 25], [2.72, 14], [3.1, 4], [4.0, 4], [4.8, 0]), cx: k([0, 0], [0.5, 10], [1.25, -5], [2.2, -7], [2.74, 20], [3.05, 5], [4.1, 6], [4.8, 0]), cy: k([0, 0], [0.5, -10], [1.3, 10], [2.25, 12], [2.8, 0], [3.15, 17], [4.1, 17], [4.8, 0]), hx: k([0, 0], [0.5, 8], [1.3, -4], [2.3, -4], [2.75, -10], [3.1, 2], [4.1, 4], [4.8, 0]), hy: k([0, 0], [0.5, 0], [1.3, -8], [3.1, -15], [4.1, -15], [4.8, 0]), sy: k([0, 0], [0.6, 0], [1.3, 2.6], [2.35, 2.2], [2.74, -0.6], [3.1, 0], [4.8, 0]),
      wx: k([0, 0], [0.5, -1], [1.2, 2], [2.2, 3], [2.75, -2], [3.15, 3], [4.1, 3], [4.8, 0]), wy: k([0, 0], [0.5, -5], [0.95, 9], [1.3, 20], [2.3, 20], [2.65, 8], [2.85, 2], [3.15, 6], [4.1, 6], [4.8, 0]), wz: k([0, 0], [0.5, -7], [1.3, -7], [2.3, -6], [2.75, 2], [3.15, 7.5], [4.1, 7.5], [4.8, 0]),
      yaw: k([0, -45], [0.5, -60], [1.3, -20], [2.3, -15], [2.9, -12], [3.15, 3], [4.1, 3], [4.8, -45]), pit: k([0, 20], [0.5, 40], [0.95, 16], [1.35, -2], [1.6, 3], [1.9, -3], [2.3, 0], [2.6, 34], [2.9, 74], [3.12, 99], [3.3, 94], [4.1, 94], [4.8, 20]), spin: k([0, 45], [1.3, 20], [2.4, 20], [3.1, 0], [4.1, 0], [4.8, 45]),
      lx: k([0, 0], [1.2, 6], [2.3, 6], [2.9, 0], [4.8, 0]), ly: k([0, 0], [1.2, 2], [2.3, 2], [2.9, 0], [4.8, 0]), eye: k([0, 1], [1.0, 1], [1.35, 2.2], [2.3, 2.2], [3.2, 1.7], [4.8, 1])
    }, f: (t, P) => { const a = ease(1.3, 1.5, t) * (1 - ease(2.1, 2.35, t)); P.wy += a * 0.5 * Math.sin(t * 46); P.yaw += a * 1.6 * Math.sin(t * 39); breath(P, t, ease(3.2, 3.8, t)); }, ev: [[2.64, 'casco', 'FR'], [2.69, 'tremor', 'FL', 0.7]]
  },
  ceifada: {
    nome: 'Ceifada', texto: 'Para quem está à direita. Arma recua, segura, e varre rente ao chão.', dur: 2.6, aviso: 0.98, lugar: 'direita', cam: [-52, 12, 175], alvo: [-50, 22, 65],
    c: {
      slide: k([0, 0], [0.41, -28.3], [0.59, -29.6], [0.85, -31], [1.16, -31], [1.62, -18.1], [2.5, 0]), yaw: k([0, -45], [0.41, -109], [0.59, -149], [0.82, -166], [0.97, -175], [1.05, -132], [1.12, -76], [1.2, -20.3], [1.3, 12.9], [1.5, 32.6], [1.75, 32.6], [2.5, -45], [2.6, -45]), pit: k([0, 20], [0.41, 50], [0.59, 66], [0.82, 92], [0.97, 97], [1.05, 110], [1.12, 113], [1.2, 102.4], [1.3, 71], [1.5, 33.1], [1.75, 27.1], [2.5, 20], [2.6, 20]), spin: k([0, 45], [0.6, 90], [1.3, 90], [1.75, 66], [2.5, 45], [2.6, 45]),
      wx: k([0, 0], [0.78, -2], [0.97, -2], [1.1, -6], [1.24, -6.5], [1.5, -2], [1.75, -2], [2.5, 0]), wy: k([0, 0], [0.42, 4], [0.78, 6], [0.97, 6], [1.1, -5], [1.24, 2], [1.5, 0.7], [1.75, 0.7], [2.5, 0]), wz: k([0, 0], [0.42, -7], [0.78, -15], [0.97, -16.5], [1.08, -6], [1.2, 5], [1.48, 2], [1.75, 0], [2.5, 0]), elR: k([0, 0], [0.8, 34], [1.0, 34], [1.2, 0], [2.6, 0]),
      ty: k([0, 0], [0.45, -9], [0.8, -17], [0.97, -19], [1.1, 1], [1.24, 14], [1.55, 12], [2.5, 0]), cy: k([0, 0], [0.5, -16], [0.82, -32], [0.97, -36], [1.09, -4], [1.22, 24], [1.45, 30], [1.75, 24], [2.5, 0]), tz: k([0, 0], [0.5, 3], [0.97, 5], [1.11, 17], [1.3, 11], [1.7, -4], [2.5, 0]), cz: k([0, 0], [0.8, -5], [1.11, 11], [1.4, 3], [1.7, -5], [2.5, 0]), tx: k([0, 0], [0.8, -5], [0.97, -6], [1.12, 12], [1.45, 2], [2.5, 0]), cx: k([0, 0], [0.8, -6], [1.12, 12], [1.45, -3], [2.5, 0]),
      hy: k([0, 0], [0.3, -24], [0.8, -12], [0.97, -8], [1.12, -22], [1.4, -34], [1.8, -30], [2.5, 0]), hx: k([0, 0], [0.4, 8], [1.12, -4], [2.5, 0]), sx: k([0, 0], [0.97, 0.6], [1.12, -1.6], [1.7, 0.5], [2.5, 0]),
      bry: k([0, 0], [0.5, 3], [0.95, 6], [1.14, -9], [1.4, -13], [1.9, -9], [2.5, 0]), brz: k([0, 0], [0.9, -3.4], [1.14, 6.5], [1.45, 2], [2.0, 0]), by: k([0, 0], [0.5, -1.2], [0.95, -3.2], [1.14, -3.8], [1.5, -1.4], [2.5, 0]), bx: k([0, 0], [0.9, 2.4], [1.16, -3.0], [1.6, -1.6], [2.5, 0]), brx: k([0, 0], [0.9, -2], [1.14, 3.5], [1.6, 0], [2.6, 0]),
      n1y: k([0, 0], [0.5, -12], [0.95, -6], [1.2, 14], [1.7, 8], [2.5, 0]), hdy: k([0, 0], [0.5, -14], [1.2, 12], [1.8, 4], [2.5, 0]), n1x: k([0, 0], [0.9, 7], [1.16, -5], [1.6, 3], [2.5, 0]), jaw: k([0, 0], [0.95, 0], [1.1, 14], [1.5, 0], [2.6, 0]),
      FRy: k([0, 0], [0.86, 0], [0.98, 5], [1.1, 0], [2.0, 0], [2.14, 3], [2.28, 0]), FRx: k([0, 0], [0.86, 0], [1.1, -6], [2.0, -6], [2.28, 0]), FRz: k([0, 0], [0.86, 0], [1.1, 3], [2.0, 3], [2.28, 0]), FRp: k([0, 0], [0.86, 0], [0.97, 34], [1.1, 0], [2.0, 0], [2.14, 30], [2.28, 0]),
      HRy: k([0, 0], [1.3, 0], [1.42, 3.5], [1.54, 0], [2.3, 0], [2.4, 2.5], [2.5, 0]), HRx: k([0, 0], [1.3, 0], [1.54, 3], [2.3, 3], [2.5, 0]), lx: k([0, 0], [0.9, -2], [1.15, 7], [1.6, 4], [2.5, 0]), ly: k([0, 0], [0.9, 1], [1.15, 4], [2.5, 0]), eye: k([0, 1], [0.8, 2], [1.2, 1.6], [2.5, 1])
    }, f: (t, P) => { const a = ease(0.78, 0.86, t) * (1 - ease(0.95, 1.0, t)); P.pit += a * 0.8 * Math.sin(t * 60); }, ev: [[0.99, 'corte'], [1.1, 'casco', 'FR'], [1.1, 'golpe', 1, 0.075], [1.54, 'casco', 'HR']], rastro: [0.96, 1.46]
  },
  escudada: {
    nome: 'Escudada', texto: 'Para quem está à esquerda. Encolhe o escudo e joga o cavalo junto.', dur: 2.1, aviso: 0.62, lugar: 'esquerda', cam: [58, 10, 165], alvo: [34, 8, -70],
    c: {
      lx: k([0, 0], [0.34, -2], [0.58, -2.5], [0.68, 9], [0.76, 15], [1.0, 14], [1.35, 6], [1.9, 0], [2.1, 0]), ly: k([0, 0], [0.34, 3], [0.58, 2], [0.72, 5], [1.0, 3], [1.9, 0]), lz: k([0, 0], [0.34, -5], [0.58, -7], [0.74, -3], [1.0, -2], [1.9, 0]), elL: k([0, 0], [0.5, -16], [0.74, 46], [1.1, 36], [1.9, 0]),
      ty: k([0, 0], [0.5, -10], [0.74, 12], [1.1, 9], [1.9, 0]), cy: k([0, 0], [0.5, -22], [0.58, -24], [0.74, 20], [1.05, 17], [1.9, 0]), tz: k([0, 0], [0.5, 8], [0.74, -15], [1.05, -11], [1.5, 2], [1.9, 0]), cz: k([0, 0], [0.5, 6], [0.76, -13], [1.1, -7], [1.9, 0]), tx: k([0, 0], [0.5, 5], [0.74, 9], [1.9, 0]), hy: k([0, 0], [0.25, 32], [0.58, 40], [0.76, 18], [1.2, 22], [1.9, 0]), hx: k([0, 0], [0.58, 9], [0.76, -2], [1.9, 0]),
      bx: k([0, 0], [0.5, -4.2], [0.58, -4.4], [0.74, 6.5], [0.86, 7], [1.3, 3], [1.9, 0]), brz: k([0, 0], [0.5, 5.5], [0.58, 6], [0.76, -9], [1.0, -4], [1.4, 1.5], [1.9, 0]), by: k([0, 0], [0.5, -3.2], [0.66, -0.8], [0.8, -4.2], [1.3, -1], [1.9, 0]), bry: k([0, 0], [0.5, -5], [0.76, 6], [1.9, 0]), n1y: k([0, 0], [0.5, 14], [0.8, 18], [1.3, 6], [1.9, 0]), hdy: k([0, 0], [0.5, 12], [0.8, 16], [1.9, 0]), n1x: k([0, 0], [0.5, 8], [0.8, -4], [1.9, 0]), jaw: k([0, 0], [0.6, 0], [0.78, 16], [1.2, 0], [2.1, 0]),
      FLy: k([0, 0], [0.54, 0], [0.64, 5], [0.76, 0], [1.4, 0], [1.52, 3], [1.64, 0]), FLx: k([0, 0], [0.54, 0], [0.76, 7], [1.4, 7], [1.64, 0]), FLp: k([0, 0], [0.54, 0], [0.64, 30], [0.76, 0], [1.4, 0], [1.52, 30], [1.64, 0]), HLy: k([0, 0], [0.56, 0], [0.68, 4], [0.8, 0], [1.55, 0], [1.66, 3], [1.78, 0]), HLx: k([0, 0], [0.56, 0], [0.8, 6], [1.55, 6], [1.78, 0]),
      wx: k([0, 0], [0.5, 2], [0.76, -5], [1.2, -3], [1.9, 0]), wy: k([0, 0], [0.5, 1], [0.76, 6], [1.2, 3], [1.9, 0]), yaw: k([0, -45], [0.5, -30], [0.78, -78], [1.2, -66], [1.9, -45]), pit: k([0, 20], [0.5, 14], [0.8, 40], [1.2, 32], [1.9, 20]), eye: k([0, 1], [0.5, 1.8], [1.2, 1.4], [1.9, 1])
    }, ev: [[0.74, 'golpe', 0.9, 0.065], [0.76, 'casco', 'FL'], [0.8, 'casco', 'HL']]
  },
  esmagar: {
    nome: 'Queda da Lua', texto: 'Para quem está na frente. Empina com a arma nas costas, para no ar e desaba.', dur: 3.7, aviso: 1.52, lugar: 'frente', cam: [-58, 9, 190], alvo: [-20, 64, 0],
    c: {
      by: k([0, 0], [0.42, -4.6], [0.8, -2], [1.3, -1], [1.44, -1], [1.56, -7.4], [1.75, -5.6], [2.3, -4.2], [2.7, -1.6], [3.5, 0]), bz: k([0, 0], [0.42, -4], [1.2, 1], [1.56, 5], [2.3, 4], [3.3, 0]), rear: k([0, 0], [0.4, 0], [0.7, 16], [1.05, 37], [1.28, 41], [1.36, 38], [1.44, 24], [1.53, 0], [3.7, 0]), brx: k([0, 0], [0.4, -3], [1.4, 0], [1.58, 7], [1.9, 5], [2.3, 4.5], [3.0, 0]), rrx: k([0, 0], [0.4, -8], [1.1, 7], [1.56, 8], [2.3, 4], [3.2, 0]),
      FLb: k([0, 0], [0.4, 0], [0.66, 1], [1.4, 1], [1.5, 0], [3.7, 0]), FRb: k([0, 0], [0.38, 0], [0.64, 1], [1.4, 1], [1.5, 0], [3.7, 0]), FLy: k([0, 0], [0.4, 0], [0.8, 11], [1.28, 13], [1.42, 7], [1.52, 0], [2.75, 0], [2.85, 3.5], [2.95, 0]), FRy: k([0, 0], [0.38, 0], [0.76, 12], [1.28, 11], [1.42, 6], [1.52, 0], [2.95, 0], [3.05, 3.5], [3.15, 0]), FLz: k([0, 0], [0.4, 0], [0.8, 1], [1.28, 4], [1.42, 9], [1.52, 8], [2.75, 8], [2.95, 0]), FRz: k([0, 0], [0.38, 0], [0.76, 2], [1.28, 6], [1.42, 9], [1.52, 5], [2.95, 5], [3.15, 0]), FLp: k([0, 0], [0.45, 10], [0.8, 70], [1.28, 78], [1.42, 20], [1.52, 0], [2.75, 0], [2.85, 30], [2.95, 0]), FRp: k([0, 0], [0.43, 10], [0.76, 74], [1.28, 64], [1.42, 16], [1.52, 0], [2.95, 0], [3.05, 30], [3.15, 0]),
      n1x: k([0, 0], [0.42, 18], [0.95, 4], [1.28, 12], [1.55, 26], [1.8, 16], [2.3, 18], [3.2, 0]), n2x: k([0, 0], [0.42, 10], [1.2, 14], [1.58, 8], [2.3, 8], [3.2, 0]), hdx: k([0, 0], [0.42, 10], [1.2, 18], [1.58, -2], [2.3, 4], [3.2, 0]), n1y: k([0, 0], [0.9, 8], [1.5, 15], [2.3, 15], [3.1, 0]), jaw: k([0, 0], [0.8, 0], [1.15, 22], [1.5, 14], [1.9, 0], [3.7, 0]),
      tx: k([0, 0], [0.42, 12], [1.0, 20], [1.3, 17], [1.44, 24], [1.55, 24], [2.2, 24], [2.7, 8], [3.5, 0]), cx: k([0, 0], [0.42, 10], [1.0, -14], [1.3, -23], [1.44, 8], [1.55, 32], [1.7, 27], [2.2, 29], [2.7, 4], [3.5, 0]), cy: k([0, 0], [0.42, -12], [1.05, -10], [1.3, -12], [1.5, 13], [2.2, 13], [2.8, 2], [3.5, 0]), hx: k([0, 0], [0.42, 6], [1.2, 8], [1.44, -14], [1.6, -26], [2.2, -24], [2.8, 0]), sy: k([0, 0], [0.4, -0.5], [1.1, 3.4], [1.34, 3.8], [1.55, -0.6], [2.2, 0], [3.5, 0]),
      crava: k([0, 0], [1.48, 0], [1.54, 4], [2.25, 4], [2.5, 0]), wx: k([0, 0], [0.42, -1], [1.0, 4], [1.3, 5], [1.44, 2], [1.55, -3], [2.2, -3], [2.7, -1], [3.5, 0]), wy: k([0, 0], [0.42, -5], [0.75, 8], [1.05, 21], [1.34, 23], [1.44, 20], [1.5, 8], [1.55, -3], [2.2, -3], [2.5, 2], [3.5, 0]), wz: k([0, 0], [0.42, -4], [1.05, -12], [1.34, -14], [1.44, 2], [1.5, 7], [1.55, 7], [2.2, 7], [2.6, 0], [3.5, 0]), elR: k([0, 0], [1.1, 40], [1.35, 40], [1.55, 0], [3.7, 0]),
      yaw: k([0, -45], [0.42, -50], [1.0, -6], [1.3, 0], [2.3, 0], [2.7, -20], [3.5, -45]), pit: k([0, 20], [0.42, 46], [0.75, 8], [1.05, -38], [1.3, -54], [1.36, -50], [1.42, -6], [1.475, 62], [1.52, 110], [1.55, 119], [2.2, 119], [2.45, 96], [2.8, 48], [3.5, 20]), spin: k([0, 45], [0.9, 0], [2.4, 0], [3.2, 45]), lx: k([0, 0], [1.1, 8], [1.34, 9], [1.55, 2], [2.2, 2], [3.3, 0]), ly: k([0, 0], [1.1, 6], [1.34, 7], [1.55, -1], [3.3, 0]), eye: k([0, 1], [1.0, 2.2], [1.6, 2.2], [2.6, 1.2], [3.5, 1])
    }, f: (t, P) => { const a = ease(1.95, 2.1, t) * (1 - ease(2.25, 2.4, t)); P.wx += a * 0.7 * Math.sin(t * 52); P.cz = (P.cz || 0) + a * 1.2 * Math.sin(t * 41); }, ev: [[1.38, 'corte'], [1.52, 'tremor', 'FL', 1], [1.54, 'golpe', 1.3, 0.11], [1.545, 'lamina', 1.2], [2.3, 'solta']], rastro: [1.34, 1.56]
  },
  coice: {
    nome: 'Coice', texto: 'Para quem fica nas costas. A orelha do cavalo avisa antes.', dur: 1.9, aviso: 0.58, lugar: 'costas', cam: [-112, 9, 170], alvo: [-3, -45, 180],
    c: {
      by: k([0, 0], [0.3, -2.6], [0.55, 0], [0.9, -0.5], [1.05, -4.4], [1.3, -1.6], [1.8, 0]), bz: k([0, 0], [0.3, 3], [0.6, -1.5], [1.05, 0]), buck: k([0, 0], [0.28, -2], [0.48, 13], [0.6, 21], [0.7, 22], [0.86, 12], [1.02, 0], [1.9, 0]), rrx: k([0, 0], [0.3, -9], [0.6, 12], [0.75, 10], [1.02, -6], [1.4, 0]),
      HLb: k([0, 0], [0.3, 0], [0.42, 1], [0.86, 1], [1.0, 0]), HRb: k([0, 0], [0.32, 0], [0.44, 1], [0.88, 1], [1.02, 0]), HLy: k([0, 0], [0.3, 0], [0.44, 9], [0.58, 15], [0.66, 15], [0.82, 8], [1.0, 0], [1.38, 0], [1.47, 2.5], [1.57, 0]), HRy: k([0, 0], [0.32, 0], [0.46, 9], [0.61, 13], [0.69, 13], [0.85, 7], [1.02, 0]), HLz: k([0, 0], [0.3, 0], [0.44, 9], [0.58, -23], [0.66, -23], [0.82, 3], [1.0, 2], [1.4, 2], [1.55, 0]), HRz: k([0, 0], [0.32, 0], [0.46, 8], [0.61, -21], [0.69, -21], [0.85, 2], [1.02, -1]), HLp: k([0, 0], [0.3, 0], [0.44, 38], [0.58, 88], [0.66, 92], [0.82, 34], [1.0, 0]), HRp: k([0, 0], [0.32, 0], [0.46, 38], [0.61, 86], [0.69, 90], [0.85, 34], [1.02, 0]),
      n1x: k([0, 0], [0.26, -8], [0.55, 24], [0.75, 26], [1.05, -5], [1.5, 0]), n2x: k([0, 0], [0.55, 10], [0.75, 10], [1.1, -4], [1.6, 0]), hdx: k([0, 0], [0.26, -6], [0.6, 8], [1.05, -8], [1.5, 0]), n1y: k([0, 0], [0.26, -17], [0.55, -6], [1.2, 0]), hdy: k([0, 0], [0.24, -20], [0.55, -4], [1.2, 0]), jaw: k([0, 0], [0.45, 0], [0.62, 16], [1.0, 0], [1.9, 0]),
      tx: k([0, 0], [0.28, 5], [0.58, -19], [0.72, -20], [1.02, 9], [1.3, 2], [1.8, 0]), cx: k([0, 0], [0.3, 3], [0.62, -7], [0.76, -5], [1.06, 13], [1.35, 1], [1.8, 0]), hy: k([0, 0], [0.24, -36], [0.6, -30], [1.1, -6], [1.5, 0]), cy: k([0, 0], [0.24, -12], [0.7, -10], [1.3, 0]), hx: k([0, 0], [0.62, 7], [1.08, -9], [1.5, 0]), sy: k([0, 0], [0.5, 0], [0.64, 2.4], [0.8, 1.4], [1.04, -0.8], [1.4, 0]), wy: k([0, 0], [0.6, 4], [1.06, -3], [1.5, 0]), pit: k([0, 20], [0.3, 16], [0.64, 33], [1.06, 12], [1.5, 20]), lx: k([0, 0], [0.64, 4], [1.2, 0]), ly: k([0, 0], [0.64, 3], [1.06, -2], [1.5, 0])
    }, ev: [[0.58, 'golpe', 1, 0.07], [1.0, 'casco', 'HL'], [1.02, 'casco', 'HR']]
  },
  investida: {
    nome: 'Investida', texto: 'De longe. Baixa a arma como lança, acelera e freia arrastando os cascos.', dur: 4.1, aviso: 1.3, lugar: 'longe', cam: [-64, 9, 215], alvo: [-16, 232, 0],
    c: {
      z: k([0, 0], [0.55, -7], [0.85, -3], [1.2, 30], [1.6, 112], [2.0, 212], [2.4, 314], [2.7, 378], [3.0, 414], [3.25, 424], [4.1, 424]),
      yaw: k([0, -45], [0.5, -70], [0.95, -14], [1.25, -4], [2.3, -4], [2.55, -18], [3.1, -60], [3.9, -45]), pit: k([0, 20], [0.45, 4], [0.8, 52], [1.1, 92], [1.3, 97], [1.84, 97], [1.95, 101], [2.15, 94], [2.5, 72], [3.1, 34], [3.9, 20]), spin: k([0, 45], [1.0, 0], [2.4, 0], [3.2, 45]),
      wx: k([0, 0], [0.5, -2], [1.1, -1.5], [2.3, -1.5], [3.2, -2], [3.9, 0]), wy: k([0, 0], [0.45, 8], [0.85, 6], [1.15, -1], [1.84, -1], [2.3, 0], [3.1, 4], [3.9, 0]), wz: k([0, 0], [0.45, -7], [1.1, -9], [1.72, -13], [1.84, -12], [1.94, 5], [2.15, 4], [2.5, -3], [3.9, 0]), elR: k([0, 0], [1.1, 20], [2.2, 20], [3.0, 0]),
      cy: k([0, 0], [0.5, -12], [1.2, -14], [1.78, -20], [1.94, 14], [2.2, 10], [3.0, 0]), ty: k([0, 0], [1.2, -6], [1.78, -8], [1.94, 5], [3.0, 0]), hy: k([0, 0], [0.5, 8], [1.78, 24], [1.94, -14], [2.4, -6], [3.0, 0]), tx: k([0, 0], [0.5, -5], [1.0, 9], [1.84, 10], [1.96, 15], [2.4, 2], [2.65, -18], [2.95, -15], [3.3, 7], [3.9, 0]), cx: k([0, 0], [0.5, -5], [1.0, 4], [2.4, 2], [2.7, -10], [3.3, 8], [3.9, 0]), hx: k([0, 0], [1.0, -6], [2.3, -6], [2.7, 10], [3.3, -2], [3.9, 0]),
      brx: k([0, 0], [0.5, -5], [0.8, -7], [1.2, 0], [2.35, 0], [2.7, -11], [3.0, -10], [3.3, 3.5], [3.8, 0]), by: k([0, 0], [0.5, -4.5], [0.85, -3], [1.2, 0], [2.4, 0], [2.7, -5.6], [3.0, -5], [3.3, -1.5], [3.8, 0]), rrx: k([0, 0], [0.5, -11], [0.9, 2], [1.2, 0], [2.4, 0], [2.7, -14], [3.05, -12], [3.4, 0]), n1x: k([0, 0], [0.5, 15], [0.9, -6], [1.3, 0], [2.4, 0], [2.7, -12], [3.0, -6], [3.35, 9], [3.9, 0]), hdx: k([0, 0], [0.5, 14], [1.2, 0], [2.4, 0], [2.7, 20], [3.1, 12], [3.5, 0]), jaw: k([0, 0], [2.3, 4], [2.65, 24], [3.1, 8], [3.5, 0]),
      FLz: k([0, 0], [2.45, 0], [2.68, 15], [3.0, 14], [3.15, 14], [3.32, 0]), FRz: k([0, 0], [2.45, 0], [2.64, 11], [3.0, 10], [3.3, 10], [3.48, 0]), HLz: k([0, 0], [0.3, 0], [0.45, 4], [0.9, 0], [2.45, 0], [2.66, 13], [3.0, 12], [3.2, 12], [3.4, 0]), HRz: k([0, 0], [0.4, 0], [0.55, 3], [0.9, 0], [2.45, 0], [2.7, 9], [3.0, 8], [3.35, 8], [3.55, 0]),
      FLy: k([0, 0], [3.12, 0], [3.22, 4], [3.32, 0]), FRy: k([0, 0], [3.28, 0], [3.38, 3.5], [3.48, 0]), HLy: k([0, 0], [3.2, 0], [3.3, 3], [3.4, 0]), HRy: k([0, 0], [3.35, 0], [3.45, 3], [3.55, 0]), FLp: k([0, 0], [2.45, 0], [2.68, -16], [3.0, -12], [3.2, 24], [3.32, 0]), FRp: k([0, 0], [2.45, 0], [2.64, -16], [3.0, -12], [3.36, 24], [3.48, 0]), lx: k([0, 0], [1.2, 1], [1.95, 5], [2.7, 4], [3.5, 0]), ly: k([0, 0], [2.7, 4], [3.5, 0]), eye: k([0, 1], [0.9, 2], [2.3, 2.4], [3.2, 1])
    }, f: (t, P) => { const a = ease(0.72, 1.12, t) * (1 - ease(2.42, 2.62, t)); gait(P, 'galope', Investida.phase(t), a); }, ev: [[1.93, 'corte'], [1.95, 'golpe', 1.3, 0.09], [2.62, 'freia'], [2.7, 'freia'], [2.78, 'freia'], [2.86, 'freia'], [2.94, 'freia'], [3.32, 'casco', 'FL'], [3.48, 'casco', 'FR']], rastro: [1.5, 2.3]
  },
  quebra: {
    nome: 'Guarda quebrada', texto: 'A postura acabou: o cavalo dobra os joelhos e o peito dele fica aberto.', dur: 6.6, aberto: [1.05, 4.5], cam: [44, 5, 165],
    c: {
      cx: k([0, 0], [0.1, -25], [0.22, -28], [0.5, -10], [0.95, 20], [1.08, 37], [1.3, 31], [4.5, 33], [5.0, 22], [5.5, -9], [5.9, -3], [6.5, 0]), tx: k([0, 0], [0.12, -13], [0.5, -5], [1.05, 13], [1.3, 9], [4.5, 10], [5.4, -4], [6.3, 0]), cz: k([0, 0], [0.14, 12], [0.5, -7], [0.85, 7], [1.2, 8], [4.5, 8], [5.5, 0]), cy: k([0, 0], [0.14, -21], [0.5, 9], [1.1, -6], [4.5, -6], [5.5, 0]), hx: k([0, 0], [0.08, 12], [0.24, -28], [0.6, 4], [1.06, 28], [1.25, 20], [4.4, 24], [4.9, 6], [5.5, -13], [6.3, 0]), hy: k([0, 0], [0.2, 18], [0.6, -14], [1.2, 9], [4.5, 9], [5.4, 0]), hz: k([0, 0], [0.2, 10], [1.2, -8], [4.5, -8], [5.4, 0]), sy: k([0, 0], [0.16, 1.5], [1.06, -1.2], [1.3, 0], [6.6, 0]),
      rear: k([0, 0], [0.18, 10], [0.45, 4], [0.7, 0], [6.6, 0]), brx: k([0, 0], [0.5, 2], [0.82, 9], [1.04, 20], [1.16, 18.5], [1.35, 19.5], [4.5, 19.5], [5.0, 12], [5.45, -4], [5.9, 0]), by: k([0, 0], [0.18, -1], [0.5, -2.6], [0.82, -5], [1.04, -9.6], [1.16, -8.8], [1.35, -9.4], [4.5, -9.4], [5.0, -6.5], [5.45, -0.8], [5.8, -2], [6.4, 0]), bz: k([0, 0], [0.18, -5], [0.5, -3], [1.05, 2], [4.5, 2], [5.5, 0]), brz: k([0, 0], [0.18, 4], [0.5, -5], [0.85, 4], [1.1, 1.5], [4.5, 1.5], [5.5, 0]), rrx: k([0, 0], [0.3, -6], [1.05, 7], [4.5, 7], [5.5, 0]),
      FLz: k([0, 0], [0.2, 4], [0.5, 3], [0.66, 3], [1.02, -13], [4.72, -13], [5.0, 4], [5.9, 4], [6.1, 0]), FRz: k([0, 0], [0.28, 0], [0.5, -5], [0.76, -5], [1.04, -11], [5.0, -11], [5.28, 2], [6.1, 2], [6.3, 0]), FLy: k([0, 0], [0.1, 3], [0.2, 0], [0.66, 0], [0.84, 3], [1.02, 2], [4.72, 2], [4.86, 5], [5.0, 0], [5.9, 0], [6.0, 2], [6.1, 0]), FRy: k([0, 0], [0.28, 0], [0.4, 3], [0.5, 0], [0.76, 0], [0.9, 2.5], [1.04, 2], [5.0, 2], [5.14, 5], [5.28, 0], [6.1, 0], [6.2, 2], [6.3, 0]), FLp: k([0, 0], [0.66, 0], [1.02, 84], [4.72, 84], [5.0, 0]), FRp: k([0, 0], [0.76, 0], [1.04, 84], [5.0, 84], [5.28, 0]), HLz: k([0, 0], [0.2, 0], [0.4, -5], [5.6, -5], [5.8, 0]), HLy: k([0, 0], [0.2, 0], [0.3, 2.5], [0.4, 0], [5.6, 0], [5.7, 2], [5.8, 0]), HRz: k([0, 0], [0.45, 0], [0.62, 4], [5.7, 4], [5.9, 0]), HRy: k([0, 0], [0.45, 0], [0.54, 2.5], [0.62, 0], [5.7, 0], [5.8, 2], [5.9, 0]),
      n1x: k([0, 0], [0.15, -17], [0.5, -4], [1.04, 8], [1.25, 13], [4.5, 15], [5.0, 6], [5.5, -12], [6.2, 0]), n2x: k([0, 0], [0.15, -10], [1.1, 9], [4.5, 12], [5.5, -6], [6.2, 0]), hdx: k([0, 0], [0.15, -20], [0.5, 0], [1.1, 16], [4.5, 12], [5.45, -12], [6.2, 0]), hdz: k([0, 0], [0.2, 16], [0.45, -14], [0.8, 8], [1.2, 0], [6.6, 0]), n1y: k([0, 0], [0.2, 12], [0.6, -8], [1.2, 7], [4.5, 7], [5.4, 0]), jaw: k([0, 0], [0.12, 26], [0.5, 8], [1.05, 20], [1.4, 9], [4.5, 9], [5.4, 18], [6.0, 0]),
      slide: k([0, 0]), yaw: k([0, -45], [0.2, -80], [0.37, -92], [0.78, -68], [1.15, -58], [4.6, -58], [5.3, -45]), pit: k([0, 20], [0.2, 45], [0.37, 48], [0.78, 18], [1.15, 9], [4.6, 9], [5.3, 15], [6.2, 20]), wx: k([0, 0], [0.18, -5], [0.5, -3], [1.1, -3], [4.6, -3], [5.6, 0]), wy: k([0, 0], [0.18, 9], [0.5, 5], [1.1, 9], [4.6, 9], [5.4, 3], [6.2, 0]), wz: k([0, 0], [0.18, -7], [0.6, -2], [1.1, 1], [4.6, 1], [5.6, 0]), lw: k([0, 0], [0.45, 0], [1.0, 1], [4.6, 1], [5.4, 0], [6.6, 0]), lx: k([0, 0], [0.14, 11], [0.5, 9], [1.06, 7], [4.5, 7], [5.5, 0]), ly: k([0, 0], [0.14, 9], [0.5, 0], [1.06, -7], [1.2, -4], [4.5, -5], [5.5, 0]), lz: k([0, 0], [0.14, -6], [1.06, -4], [4.5, -4], [5.5, 0]),
      eye: k([0, 1], [0.1, 2], [0.6, 0.9], [1.1, 0.35], [4.4, 0.35], [4.9, 1], [5.5, 2.4], [6.5, 1])
    }, f: (t, P) => { const a = ease(1.2, 1.7, t) * (1 - ease(4.3, 4.7, t)), b = Math.sin(2 * Math.PI * (t - 1.2) / 1.15); P.cx += 3.2 * a * b; P.hx += -2.4 * a * Math.sin(2 * Math.PI * (t - 1.2) / 1.15 - 0.7); P.by += 0.45 * a * b; P.n1x += 2.6 * a * Math.sin(2 * Math.PI * (t - 1.2) / 1.15 - 0.5); P.jaw += 4 * a * b; P.ly += 0.9 * a * b; }, ev: [[0.02, 'golpe', 1.2, 0.13], [0.2, 'casco', 'FL'], [1.03, 'tremor', 'FL', 0.55], [1.1, 'finca'], [5.0, 'casco', 'FL'], [5.28, 'casco', 'FR']]
  },
  queda: {
    nome: 'Descanso', texto: 'O fim. Ele finca a arma, baixa a cabeça, os olhos se apagam, e a brasa o leva.', dur: 9.5, cam: [32, 6, 170],
    c: {
      cx: k([0, 0], [0.1, -22], [0.5, -5], [1.2, 15], [2.1, 13], [2.6, 25], [3.6, 29], [9.5, 30]), tx: k([0, 0], [0.12, -11], [0.8, 4], [2.1, 10], [3.0, 13], [9.5, 13]), hx: k([0, 0], [0.16, -24], [0.8, 4], [1.7, 0], [2.3, -12], [3.0, -10], [4.1, 29], [9.5, 31]), hy: k([0, 0], [0.2, 16], [0.9, -8], [2.3, 0], [9.5, 0]), cy: k([0, 0], [0.14, -18], [0.6, 7], [1.4, -6], [9.5, -5]), cz: k([0, 0], [0.14, 9], [0.6, -5], [1.6, 3], [9.5, 3]),
      rear: k([0, 0], [0.18, 9], [0.5, 3], [0.75, 0], [9.5, 0]), brx: k([0, 0], [0.9, 7], [1.25, 17], [1.5, 16], [2.2, 10], [2.5, 3], [9.5, 3]), by: k([0, 0], [0.18, -1], [0.7, -3], [1.25, -9], [1.5, -8.6], [2.0, -10], [2.45, -14.6], [2.6, -14], [2.9, -14.5], [9.5, -14.5]), bz: k([0, 0], [0.18, -4], [1.25, 2], [2.5, -1], [9.5, -1]), brz: k([0, 0], [0.18, 4], [0.6, -4], [1.2, 2], [2.5, -3], [9.5, -3]), rrx: k([0, 0], [1.25, 6], [2.45, -5], [9.5, -5]),
      FLz: k([0, 0], [0.2, 3], [0.8, 3], [1.2, -12], [9.5, -11]), FRz: k([0, 0], [0.9, 0], [1.24, -10], [9.5, -9]), FLy: k([0, 0], [0.1, 3], [0.2, 0], [0.8, 0], [1.0, 3], [1.2, 2], [9.5, 2]), FRy: k([0, 0], [0.9, 0], [1.08, 2.5], [1.24, 2], [9.5, 2]), FLp: k([0, 0], [0.8, 0], [1.2, 86], [9.5, 86]), FRp: k([0, 0], [0.9, 0], [1.24, 86], [9.5, 86]), HLz: k([0, 0], [1.7, 0], [2.4, 11], [9.5, 11]), HRz: k([0, 0], [1.75, 0], [2.45, 9], [9.5, 9]), HLx: k([0, 0], [1.7, 0], [2.4, 3], [9.5, 3]), HRx: k([0, 0], [1.75, 0], [2.45, -2], [9.5, -2]), HLy: k([0, 0], [1.68, 0], [2.0, 2], [2.42, 0], [9.5, 0]), HRy: k([0, 0], [1.73, 0], [2.05, 2], [2.47, 0], [9.5, 0]),
      n1x: k([0, 0], [0.15, -16], [0.8, 2], [1.3, 15], [2.1, 2], [2.8, 22], [3.8, 40], [4.3, 44], [9.5, 44]), n2x: k([0, 0], [0.15, -9], [1.3, 10], [2.1, 0], [3.0, 20], [4.1, 31], [9.5, 31]), hdx: k([0, 0], [0.15, -18], [1.2, 10], [2.1, -6], [3.2, 8], [4.3, -12], [9.5, -12]), n1y: k([0, 0], [1.2, 0], [3.8, 14], [9.5, 15]), hdz: k([0, 0], [0.2, 14], [0.45, -12], [0.8, 0], [3.2, 0], [4.3, 10], [9.5, 10]), jaw: k([0, 0], [0.12, 24], [0.7, 4], [2.1, 16], [2.9, 3], [9.5, 3]),
      slide: k([0, 0], [0.2, -10], [0.38, -10], [1.09, 0]), yaw: k([0, -45], [0.2, -76], [0.38, -81], [0.89, -63], [1.6, -60], [9.5, -60]), pit: k([0, 20], [0.2, 60], [0.38, 62], [0.89, 18], [1.75, 2], [9.5, 2]), wx: k([0, 0], [0.18, -4], [1.6, -3], [9.5, -3]), wy: k([0, 0], [0.18, 8], [1.0, 6], [1.55, 12], [1.75, 8], [2.5, 13.5], [9.5, 13.5]), wz: k([0, 0], [0.18, -6], [1.6, 2], [9.5, 2]), lw: k([0, 0], [0.5, 0], [1.2, 1], [9.5, 1]), lx: k([0, 0], [0.14, 9], [1.3, 7], [9.5, 6]), ly: k([0, 0], [0.14, 8], [1.3, -5], [2.5, -3], [3.6, -6], [9.5, -6]), lz: k([0, 0], [1.3, -4], [9.5, -4]),
      eye: k([0, 1], [0.1, 2], [0.8, 0.8], [2.2, 1.3], [3.2, 0.8], [3.7, 0.25], [3.9, 0.5], [4.5, 0], [9.5, 0]), some: k([0, 0], [5.0, 0], [8.8, 1], [9.5, 1])
    }, f: (t, P) => { const a = ease(1.6, 2.0, t) * (1 - ease(3.4, 4.4, t)), b = Math.sin(2 * Math.PI * t / 1.5); P.cx += 2.2 * a * b; P.hx -= 1.5 * a * b; P.n1x += 1.6 * a * b; }, ev: [[0.02, 'golpe', 1.2, 0.13], [1.22, 'tremor', 'FL', 0.5], [1.75, 'finca'], [2.45, 'tremor', 'HL', 0.6], [5.2, 'brasas']]
  }
};
const Investida = { // turns of the gallop, from the speed of the ground
  phase(t) { if (!this.tab) { this.tab = [0]; const z = CLIPS.investida.c.z; for (let i = 1; i <= 500; i++) { const a = (i - 1) / 100, v = (curve(z, a + 0.01) - curve(z, a)) * 100; this.tab.push(this.tab[i - 1] + clamp(v / 122, 1.1, 2.0) * 0.01); } } const q = clamp(t * 100, 0, 499), i = Math.floor(q); return this.tab[i] + (this.tab[i + 1] - this.tab[i]) * (q - i); }
};
const PARTES = {};                                                              // stretches that only exist inside a longer movement
function pose(name, t) { const c = CLIPS[name] || PARTES[name], P = { eye: 1, yaw: -45, pit: 20, spin: 45 }; for (const q in c.c) P[q] = curve(c.c[q], t); if (c.f) c.f(t, P); return P; }
function crossfade(a, b, w) { if (w <= 0) return a; if (w >= 1) return b; const o = {}, d = { eye: 1, yaw: -45, pit: 20, spin: 45 }; for (const q of new Set([...Object.keys(a), ...Object.keys(b)])) { const x = a[q] === undefined ? d[q] || 0 : a[q], y = b[q] === undefined ? d[q] || 0 : b[q]; o[q] = x + (y - x) * w; } return o; }

// ------------------------------------------------------------------------------------------------ the second half of the fight
// A longer movement made of stretches of the ones he already has: [when it begins, movement, from which instant, pace, seconds of passage].
// Between two stretches a foot that has to change place is lifted, it does not slide.
function pisa(A, Q, w) { const o = crossfade(A, Q, w), v = (P, q) => P[q] || 0; if (w > 0 && w < 1) for (const l of ['FL', 'FR', 'HL', 'HR']) { const d = Math.hypot(v(A, l + 'x') - v(Q, l + 'x'), v(A, l + 'z') - v(Q, l + 'z')), s = 4 * w * (1 - w) * clamp(d / 5, 0, 1); if (d > 0.4) { o[l + 'y'] = v(o, l + 'y') + 5 * s; o[l + 'p'] = v(o, l + 'p') + 16 * s; } } return o; }
function emenda(t, L) {
  let A = null;
  for (let i = 0; i < L.length && (!i || t >= L[i][0]); i++) { const [at, nome, de, passo, troca] = L[i], ate = i + 1 < L.length ? L[i + 1][0] + (L[i + 1][4] || 0.2) : 1e9; let Q = pose(nome, clamp(de + (Math.min(t, ate) - at) * passo, 0, (CLIPS[nome] || PARTES[nome]).dur)); A = A ? pisa(A, Q, ease(0, troca || 0.2, t - at)) : Q; }
  return A;
}
const salta = (t, a, b) => t <= a || t >= b ? 0 : 4 * (t - a) * (b - t) / ((b - a) * (b - a));                                 // 0..1..0, as things fall

const JURA = [[0, 'queda', 0.95, 0.8], [1.0, 'queda', 1.75, 0.22], [2.1, 'desafio', 0.35, 1, 0.5]];
const SALTO = [[0, 'esmagar', 0, 0.5], [0.84, 'esmagar', 0.42, 0.05], [1.08, 'esmagar', 0.43, 1]];
const RASTRO = [[0, 'ceifada', 0, 0.85], [1.15, 'ceifada', 0.98, 1], [1.67, 'ceifada', 1.5, 0.3], [2.0, 'ceifada', 1.6, -1.5], [2.41, 'ceifada', 0.98, 0], [2.58, 'ceifada', 1.85, 0.7, 0.55]];
const LUAS = [[0, 'ceifada', 0, 1], [1.5, 'escudada0', 0.22, 1, 0.25], [2.28, 'esmagar', 0.1, 1, 0.3], [3.48, 'esmagar', 1.3, 0.05], [3.92, 'esmagar', 1.322, 1]];
Object.assign(CLIPS, {
  juramento: {
    nome: 'A chama volta', texto: 'Metade dele já se foi. Ele finca a arma, e a chama da torre desce por ela.', dur: 6.5, cam: [34, 5, 185], fase: 1, c: {},
    f: (t, P) => { Object.assign(P, emenda(t, JURA)); const a = ease(0.9, 1.2, t) * (1 - ease(1.95, 2.15, t)); P.wx = (P.wx || 0) + a * 0.5 * Math.sin(t * 57); P.cz = (P.cz || 0) + a * 0.9 * Math.sin(t * 46); P.eye = Math.max(P.eye || 0, 2.4 * ease(1.1, 1.7, t) * (1 - 0.5 * ease(5.6, 6.4, t))); },
    ev: [[0.35, 'tremor', 'FL', 0.5], [1.0, 'finca'], [1.3, 'acende'], [4.39, 'casco', 'FR'], [4.44, 'tremor', 'FL', 1], [4.46, 'roda', 1]]
  },
  salto: {
    nome: 'Salto do Farol', texto: 'De longe. O cavalo se encolhe, some do chão, e a lâmina em brasa cai onde você estava.', dur: 4.35, aviso: 1.2, lugar: 'longe', cam: [-64, 8, 240], alvo: [-20, 262, 0], fase: 2,
    c: { }, f: (t, P) => { Object.assign(P, emenda(t, SALTO)); const s = salta(t, 1.24, 2.16), a = ease(1.2, 1.34, t) * (1 - ease(2.0, 2.155, t)); P.y = 62 * s; const u = clamp((t - 1.22) / 0.90, 0, 1); P.z = 204 * (0.55 * u + 0.45 * ease(0, 1, u)); P.HLb = P.HRb = a; P.HLz = (P.HLz || 0) - 9 * a * Math.cos(Math.PI * clamp((t - 1.24) / 0.92, 0, 1)); P.HRz = (P.HRz || 0) - 7 * a * Math.cos(Math.PI * clamp((t - 1.30) / 0.92, 0, 1)); P.HLp = 46 * a; P.HRp = 40 * a; P.eye = Math.max(1.8, P.eye); },
    ev: [[1.24, 'tremor', 'HL', 0.6], [2.04, 'corte'], [2.16, 'tremor', 'FL', 1], [2.19, 'golpe', 1.35, 0.12], [2.195, 'lamina', 1.3], [2.2, 'roda', 0.7], [2.95, 'solta']], rastro: [1.9, 2.21]
  },
  rastro: {
    nome: 'Foice de Brasa', texto: 'Varre, e a brasa sai da lâmina e corre pelo chão em leque. Depois volta com a mesma arma.', dur: 3.65, aviso: 1.12, lugar: 'longe', cam: [-46, 13, 235], alvo: [-34, 84, 65], fase: 2,
    c: { }, f: (t, P) => { Object.assign(P, emenda(t, RASTRO)); const a = ease(0.9, 1.0, t) * (1 - ease(1.1, 1.16, t)); P.pit += a * 0.8 * Math.sin(t * 60); P.eye = Math.max(1.8, P.eye); },
    ev: [[1.16, 'corte'], [1.27, 'golpe', 1, 0.05], [1.3, 'brasa', 0], [2.06, 'corte'], [2.24, 'brasa', 1]], rastro: [1.12, 2.42]
  },
  luas: {
    nome: 'Três Luas', texto: 'Três golpes emendados. O último fica parado no ar: quem se mexe cedo demais apanha.', dur: 6.25, aviso: 0.98, lugar: 'frente', cam: [-54, 10, 205], alvo: [-20, 66, 0], fase: 2,
    c: { }, f: (t, P) => { Object.assign(P, emenda(t, LUAS)); const a = ease(3.5, 3.6, t) * (1 - ease(3.84, 3.92, t)); P.pit += a * 0.9 * Math.sin(t * 64); P.eye = Math.max(1.8, P.eye); },
    ev: [[0.99, 'corte'], [1.1, 'casco', 'FR'], [1.96, 'corte'], [2.04, 'casco', 'FL'], [4.0, 'corte'], [4.12, 'tremor', 'FL', 1], [4.14, 'golpe', 1.35, 0.12], [4.145, 'lamina', 1.3], [4.16, 'roda', 0.5], [4.9, 'solta']], rastro: [0.96, 1.46]
  }
});

// ------------------------------------------------------------------------------------------------ the short ones
// He goes somewhere during the blow: X, Z = where his middle is; each hoof stays where it stood until it is lifted, and lands at the other end.
function anda(P, t, X, Z, pes, alto) {
  const x = curve(X, t), z = curve(Z, t), fx = X[X.length - 1][1], fz = Z[Z.length - 1][1]; P.x = (P.x || 0) + x; P.z = (P.z || 0) + z;
  for (const [l, a, b] of pes) { const u = ease(a, b, t), up = 4 * u * (1 - u); P[l + 'x'] = (P[l + 'x'] || 0) + fx * u - x; P[l + 'z'] = (P[l + 'z'] || 0) + fz * u - z; P[l + 'y'] = Math.max(P[l + 'y'] || 0, (alto || 6) * up); P[l + 'p'] = (P[l + 'p'] || 0) * (1 - up) + 26 * up; }
}
PARTES.escudada0 = { ...CLIPS.escudada, c: { ...CLIPS.escudada.c } };
const MORDE = ['n1x', 'n2x', 'n1y', 'hdx', 'hdz', 'jaw', 'bz'];
Object.assign(CLIPS, {
  mordida: {
    nome: 'Mordida', texto: 'Quase sem aviso. Quem para na frente conhece os dentes do cavalo.', dur: 1.25, aviso: 0.32, lugar: 'frente', cam: [66, 6, 150], alvo: [0, 42, 0],
    c: {
      n1x: k([0, 0], [0.15, -13], [0.25, -8], [0.36, 35], [0.45, 38], [0.62, 27], [1.1, 0]), n2x: k([0, 0], [0.15, -10], [0.26, 0], [0.36, 19], [0.46, 20], [0.65, 10], [1.1, 0]), hdx: k([0, 0], [0.15, 10], [0.24, -6], [0.36, -55], [0.46, -50], [0.66, -18], [1.1, 0]),
      jaw: k([0, 0], [0.12, 8], [0.28, 32], [0.33, 30], [0.38, 0], [0.5, 2], [1.25, 0]), n1y: k([0, 0], [0.34, 3], [0.43, -7], [0.52, 7], [0.62, -4], [0.75, 0], [1.25, 0]), hdz: k([0, 0], [0.38, 0], [0.45, 13], [0.54, -13], [0.64, 6], [0.78, 0], [1.25, 0]),
      bz: k([0, 0], [0.15, -4], [0.36, 8], [0.55, 7], [1.05, 0]), by: k([0, 0], [0.15, -1.2], [0.36, -3.6], [0.6, -2.4], [1.1, 0]), brx: k([0, 0], [0.15, -3], [0.36, 5.5], [0.6, 3], [1.1, 0]), rrx: k([0, 0], [0.16, -5], [0.4, 3], [1.0, 0]),
      FLy: k([0, 0], [0.16, 0], [0.25, 5], [0.35, 0], [0.8, 0], [0.9, 3], [1.0, 0]), FLz: k([0, 0], [0.16, 0], [0.35, 9], [0.8, 9], [1.0, 0]), FLp: k([0, 0], [0.16, 0], [0.24, 34], [0.35, 0], [0.8, 0], [0.9, 26], [1.0, 0]),
      tx: k([0, 0], [0.16, -4], [0.38, 8], [0.7, 2], [1.1, 0]), cx: k([0, 0], [0.16, -3], [0.4, 6], [0.8, 0]), hx: k([0, 0], [0.38, -5], [0.9, 0]), sy: k([0, 0], [0.3, 0.6], [0.4, -0.5], [0.8, 0]), ly: k([0, 0], [0.2, 2], [0.4, -2], [0.9, 0]), lz: k([0, 0], [0.38, 3], [0.9, 0]), wy: k([0, 0], [0.38, -1.5], [0.9, 0]), pit: k([0, 20], [0.38, 14], [1.0, 20]), eye: k([0, 1], [0.3, 1.5], [1.2, 1])
    }, ev: [[0.35, 'casco', 'FL', 0.8], [0.37, 'morde'], [0.38, 'golpe', 0.7, 0.04]]
  },
  patada: {
    nome: 'Patada', texto: 'Para quem cola no peito do cavalo. As duas mãos dele sobem e descem em cima.', dur: 1.5, aviso: 0.40, lugar: 'colado', cam: [74, 6, 165], alvo: [0, 24, 0],
    c: {
      by: k([0, 0], [0.12, -3.4], [0.32, 1.2], [0.47, -5.0], [0.66, -2.2], [1.3, 0]), rear: k([0, 0], [0.1, 0], [0.24, 15], [0.34, 20], [0.40, 13], [0.46, 0], [1.5, 0]), rrx: k([0, 0], [0.1, -5], [0.3, 7], [0.48, -7], [0.8, 0]),
      FLb: k([0, 0], [0.09, 0], [0.18, 1], [0.38, 1], [0.45, 0]), FRb: k([0, 0], [0.11, 0], [0.20, 1], [0.41, 1], [0.48, 0]),
      FLy: k([0, 0], [0.09, 0], [0.24, 13], [0.33, 14], [0.45, 0], [0.95, 0], [1.05, 2.5], [1.15, 0]), FLz: k([0, 0], [0.09, 0], [0.24, 5], [0.35, 9], [0.45, 2], [0.95, 2], [1.15, 0]), FLp: k([0, 0], [0.09, 0], [0.22, 58], [0.34, 20], [0.45, 0]),
      FRy: k([0, 0], [0.11, 0], [0.26, 11], [0.35, 13], [0.48, 0], [1.0, 0], [1.1, 2.5], [1.2, 0]), FRz: k([0, 0], [0.11, 0], [0.26, 4], [0.37, 10], [0.48, 3], [1.0, 3], [1.2, 0]), FRp: k([0, 0], [0.11, 0], [0.24, 52], [0.36, 16], [0.48, 0]),
      n1x: k([0, 0], [0.12, 10], [0.30, -8], [0.47, 21], [0.7, 8], [1.2, 0]), n2x: k([0, 0], [0.30, -5], [0.48, 9], [1.1, 0]), hdx: k([0, 0], [0.3, 12], [0.48, -14], [0.75, -3], [1.2, 0]), jaw: k([0, 0], [0.2, 0], [0.34, 22], [0.5, 6], [1.0, 0], [1.5, 0]),
      tx: k([0, 0], [0.12, 4], [0.32, 12], [0.48, 1], [0.58, 13], [1.2, 0]), cx: k([0, 0], [0.32, -2], [0.52, 11], [0.75, 3], [1.2, 0]), hx: k([0, 0], [0.3, 6], [0.5, 14], [0.9, 4], [1.3, 0]), sy: k([0, 0], [0.32, 1.6], [0.48, -0.9], [0.8, 0]), wy: k([0, 0], [0.32, 4], [0.5, -2], [1.0, 0]), pit: k([0, 20], [0.3, 28], [0.5, 12], [1.1, 20]), ly: k([0, 0], [0.3, 3], [0.5, -2], [1.0, 0]), eye: k([0, 1], [0.34, 1.6], [1.3, 1])
    }, f: (t, P) => anda(P, t, [[0, 0], [1, 0]], [[0, 0], [0.11, 0], [0.24, 2], [0.445, 17], [1.5, 17]], [['HL', 0.50, 0.74], ['HR', 0.58, 0.84]], 5),
    ev: [[0.45, 'casco', 'FL', 1.3], [0.46, 'tremor', 'FL', 0.55], [0.46, 'golpe', 0.8, 0.05], [0.48, 'casco', 'FR', 1.3], [0.74, 'casco', 'HL', 0.8], [0.84, 'casco', 'HR', 0.8]]
  },
  ombrada: {
    nome: 'Ombrada', texto: 'Para quem cola do lado da arma. O cavalo se joga inteiro em cima.', dur: 1.7, aviso: 0.44, lugar: 'direita', cam: [-38, 10, 175], alvo: [-34, 6, 62],
    c: {
      bx: k([0, 0], [0.34, 3.6], [0.42, 3.8], [0.58, -5.5], [0.70, -6], [1.05, -2], [1.5, 0]), brz: k([0, 0], [0.34, -5], [0.42, -5.5], [0.60, 8.5], [0.82, 3.5], [1.15, -1.2], [1.5, 0]), by: k([0, 0], [0.34, -3.2], [0.5, -0.6], [0.64, -4.2], [1.0, -1], [1.5, 0]), bry: k([0, 0], [0.34, 5], [0.60, -7], [1.4, 0]),
      n1y: k([0, 0], [0.3, -16], [0.46, -24], [0.66, -14], [1.1, -5], [1.5, 0]), hdy: k([0, 0], [0.3, -14], [0.6, -16], [1.4, 0]), n1x: k([0, 0], [0.34, 9], [0.62, -5], [1.4, 0]), jaw: k([0, 0], [0.4, 0], [0.56, 18], [0.95, 0], [1.7, 0]),
      tz: k([0, 0], [0.36, -7], [0.60, 12], [0.9, 7], [1.3, -1], [1.6, 0]), cz: k([0, 0], [0.36, -5], [0.62, 10], [1.0, 4], [1.5, 0]), tx: k([0, 0], [0.36, 4], [0.62, 7], [1.5, 0]), hy: k([0, 0], [0.24, -28], [0.6, -24], [1.1, -6], [1.5, 0]), cy: k([0, 0], [0.36, 8], [0.62, -10], [1.5, 0]),
      wy: k([0, 0], [0.34, 3], [0.60, 8], [1.0, 4], [1.5, 0]), wx: k([0, 0], [0.34, 2], [0.60, -4], [1.5, 0]), pit: k([0, 20], [0.34, 14], [0.62, 30], [1.1, 24], [1.5, 20]), ly: k([0, 0], [0.36, 2], [0.62, 3], [1.4, 0]), eye: k([0, 1], [0.36, 1.7], [1.5, 1])
    }, f: (t, P) => { anda(P, t, [[0, 0], [0.34, 2.5], [0.44, 0], [0.62, -20], [0.74, -24], [1.7, -24]], [[0, 0], [0.4, 0], [0.64, 5], [1.7, 5]], [['HL', 0.37, 0.66], ['FL', 0.39, 0.70], ['FR', 0.35, 0.62], ['HR', 0.37, 0.66]], 7); P.by = (P.by || 0) + 3 * salta(t, 0.41, 0.64); },
    ev: [[0.60, 'golpe', 0.9, 0.06], [0.62, 'tremor', 'FR', 0.6], [0.66, 'casco', 'HR', 1.2], [0.70, 'casco', 'FL', 1.1]]
  },
  estocada: {
    nome: 'Estocada', texto: 'Para quem bate e recua. A ponta vai atrás, e o cavalo vai junto.', dur: 1.75, aviso: 0.44, lugar: 'frente', cam: [-62, 8, 190], alvo: [-10, 92, 0],
    c: {
      wx: k([0, 0], [0.28, -2], [0.5, 0], [0.8, 0], [1.5, 0]), wy: k([0, 0], [0.2, 5], [0.36, 4], [0.5, -2], [0.8, -1], [1.5, 0]), wz: k([0, 0], [0.28, -13], [0.42, -13], [0.5, 8], [0.64, 9], [0.9, 4], [1.5, 0]), elR: k([0, 0], [0.3, 26], [0.5, 0], [1.75, 0]),
      yaw: k([0, -45], [0.26, -13], [0.42, -4], [0.64, -3], [0.9, -14], [1.5, -45]), pit: k([0, 20], [0.16, 46], [0.31, 92], [0.42, 100], [0.5, 102], [0.7, 98], [0.95, 66], [1.5, 20]), spin: k([0, 45], [0.35, 0], [0.8, 0], [1.5, 45]),
      cy: k([0, 0], [0.3, -22], [0.42, -25], [0.5, 18], [0.66, 17], [1.3, 0]), ty: k([0, 0], [0.3, -7], [0.5, 7], [1.3, 0]), tx: k([0, 0], [0.28, -6], [0.5, 17], [0.7, 13], [1.4, 0]), cx: k([0, 0], [0.3, -4], [0.5, 8], [0.75, 4], [1.4, 0]), hx: k([0, 0], [0.5, -16], [0.8, -8], [1.4, 0]), hy: k([0, 0], [0.3, 18], [0.5, -14], [1.3, 0]),
      by: k([0, 0], [0.2, -3.4], [0.4, 0.8], [0.56, -4.4], [0.85, -1.4], [1.5, 0]), brx: k([0, 0], [0.2, 3], [0.38, -7], [0.55, 5], [0.9, 0], [1.75, 0]), rrx: k([0, 0], [0.22, -9], [0.44, 7], [0.66, -4], [1.1, 0]), brz: k([0, 0], [0.5, 3], [1.0, 0]),
      n1x: k([0, 0], [0.22, 12], [0.42, -5], [0.56, 9], [1.0, 0]), n1y: k([0, 0], [0.3, 8], [0.5, 15], [0.8, 10], [1.4, 0]), hdx: k([0, 0], [0.25, 8], [0.5, -8], [1.0, 0]), jaw: k([0, 0], [0.35, 0], [0.52, 16], [0.9, 0], [1.75, 0]), lx: k([0, 0], [0.5, 4], [1.2, 0]), lz: k([0, 0], [0.5, -5], [1.2, 0]), eye: k([0, 1], [0.4, 1.9], [0.9, 1.5], [1.7, 1])
    }, f: (t, P) => anda(P, t, [[0, 0], [1, 0]], [[0, 0], [0.22, -3], [0.34, 2], [0.5, 25], [0.64, 30], [1.75, 30]], [['FR', 0.27, 0.49], ['FL', 0.30, 0.53], ['HR', 0.37, 0.62], ['HL', 0.39, 0.66]], 7),
    ev: [[0.43, 'corte'], [0.49, 'casco', 'FR', 1.2], [0.5, 'golpe', 1, 0.05], [0.53, 'casco', 'FL', 1.2], [0.62, 'casco', 'HR'], [0.68, 'casco', 'HL']], rastro: [0.40, 0.62]
  },
  parelha: {
    nome: 'Os Dois Juntos', texto: 'O cavalo morde enquanto a arma recua. Quem escapa dos dentes ainda tem a lâmina.', dur: 2.3, aviso: 0.32, lugar: 'frente', cam: [-50, 10, 175], alvo: [-12, 46, 0], c: {},
    f: (t, P) => { Object.assign(P, emenda(t, [[0, 'ceifada', 0, 1.18], [0.82, 'ceifada', 0.968, 1], [1.45, 'ceifada', 1.6, 1.06]])); const Q = pose('mordida', t); for (const q of MORDE) P[q] = (P[q] || 0) * (q === 'bz' ? 1 : ease(0.6, 0.9, t)) + (Q[q] || 0); },
    ev: [[0.37, 'morde'], [0.38, 'golpe', 0.7, 0.04], [0.85, 'corte'], [0.95, 'casco', 'FR'], [0.96, 'golpe', 1, 0.07], [1.39, 'casco', 'HR']], rastro: [0.81, 1.31]
  },
  arranca: {
    nome: 'Arranca', texto: 'Para quem subiu onde ele não chega. O cavalo empina, a arma vai lá em cima e desce rasgando, e traz junto quem estiver no alto.', dur: 2.7, aviso: 0.88, lugar: 'no alto', cam: [-58, 8, 205], alvo: [0, 62, 0],
    c: {
      by: k([0, 0], [0.40, -4.6], [0.72, -1.5], [1.02, -1], [1.26, -6.4], [1.5, -3.6], [2.5, 0]), bz: k([0, 0], [0.40, -4], [0.9, 1], [1.26, 4], [2.3, 0]), rear: k([0, 0], [0.40, 0], [0.62, 15], [0.84, 29], [1.0, 32], [1.1, 23], [1.22, 0], [2.7, 0]), rrx: k([0, 0], [0.40, -8], [0.9, 7], [1.24, -5], [1.7, 0]), brx: k([0, 0], [1.1, 0], [1.28, 6], [1.9, 2], [2.5, 0]),
      FLb: k([0, 0], [0.40, 0], [0.60, 1], [1.1, 1], [1.2, 0], [2.7, 0]), FRb: k([0, 0], [0.38, 0], [0.58, 1], [1.12, 1], [1.22, 0], [2.7, 0]), FLy: k([0, 0], [0.40, 0], [0.72, 12], [0.98, 13], [1.12, 7], [1.21, 0], [2.0, 0], [2.1, 3], [2.2, 0]), FRy: k([0, 0], [0.38, 0], [0.68, 11], [0.98, 11], [1.13, 6], [1.23, 0], [2.15, 0], [2.25, 3], [2.35, 0]), FLz: k([0, 0], [0.40, 0], [0.72, 2], [0.98, 5], [1.12, 9], [1.21, 7], [2.0, 7], [2.2, 0]), FRz: k([0, 0], [0.38, 0], [0.68, 2], [0.98, 6], [1.13, 8], [1.23, 4], [2.15, 4], [2.35, 0]), FLp: k([0, 0], [0.45, 10], [0.72, 70], [0.98, 74], [1.12, 20], [1.21, 0], [2.0, 0], [2.1, 28], [2.2, 0]), FRp: k([0, 0], [0.43, 10], [0.68, 72], [0.98, 62], [1.13, 16], [1.23, 0], [2.15, 0], [2.25, 28], [2.35, 0]),
      n1x: k([0, 0], [0.40, 17], [0.8, 2], [1.0, 8], [1.26, 22], [1.6, 8], [2.3, 0]), n2x: k([0, 0], [0.40, 9], [0.95, 12], [1.3, 6], [2.2, 0]), hdx: k([0, 0], [0.40, 10], [0.95, 16], [1.28, -6], [1.7, 0]), n1y: k([0, 0], [0.8, 12], [1.25, 18], [1.8, 10], [2.5, 0]), jaw: k([0, 0], [0.6, 0], [0.9, 22], [1.2, 10], [1.5, 0], [2.7, 0]),
      tx: k([0, 0], [0.40, 12], [0.82, 22], [0.98, 24], [1.16, 20], [1.5, 14], [2.4, 0]), cx: k([0, 0], [0.40, 10], [0.82, -14], [0.92, -16], [1.10, 10], [1.24, 24], [1.5, 16], [2.3, 0]), cy: k([0, 0], [0.40, -14], [0.84, -16], [1.10, 12], [1.5, 13], [2.3, 0]), hx: k([0, 0], [0.40, 4], [0.84, -18], [1.1, -14], [1.4, -12], [2.2, 0]), sy: k([0, 0], [0.40, -0.5], [0.84, 3.4], [1.0, 3.6], [1.24, -0.6], [1.7, 0]),
      slide: k([0, 0], [0.40, -4], [0.84, -24], [1.24, -25], [1.9, -8], [2.5, 0]), wx: k([0, 0], [0.40, -1], [0.84, 3], [1.0, 3], [1.24, -3], [1.8, -2], [2.5, 0]), wy: k([0, 0], [0.40, -5], [0.64, 9], [0.86, 20], [1.0, 20], [1.12, 9], [1.24, 2], [1.5, 2], [2.5, 0]), wz: k([0, 0], [0.40, -7], [0.84, -5], [0.96, 4], [1.10, 9], [1.24, 7], [1.6, 3], [2.5, 0]), elR: k([0, 0], [0.84, 30], [1.1, 4], [2.7, 0]),
      yaw: k([0, -45], [0.40, -48], [0.84, -3], [1.5, 0], [2.0, -22], [2.6, -45]), pit: k([0, 20], [0.40, 50], [0.64, 26], [0.84, 0], [0.90, -2], [0.98, 24], [1.06, 56], [1.14, 84], [1.24, 97], [1.45, 94], [1.9, 50], [2.6, 20]), spin: k([0, 45], [0.8, 0], [1.6, 0], [2.5, 45]), lx: k([0, 0], [0.84, 7], [1.24, 2], [2.3, 0]), ly: k([0, 0], [0.84, 6], [1.24, -1], [2.3, 0]), eye: k([0, 1], [0.8, 2.2], [1.3, 1.8], [2.5, 1])
    }, f: (t, P) => { const a = ease(0.74, 0.82, t) * (1 - ease(0.88, 0.92, t)); P.pit += a * 0.8 * Math.sin(t * 60); },
    ev: [[0.90, 'corte'], [1.10, 'golpe', 1, 0.06], [1.22, 'tremor', 'FL', 0.8], [1.24, 'casco', 'FR', 1.2]], rastro: [0.88, 1.22]
  }
});
{ // the shield goes to whoever it is for: the whole horse jumps to that side
  const c = CLIPS.escudada, X = [[0, 0], [0.44, -3], [0.56, 0], [0.76, 22], [0.9, 26], [2.1, 26]], Z = [[0, 0], [0.5, 0], [0.78, 9], [2.1, 9]];
  c.texto = 'Para quem está à esquerda. Encolhe o escudo, e o cavalo inteiro salta para cima de quem está ali.'; c.alvo = [58, 14, -70];
  for (const q of ['FLx', 'FLy', 'FLp', 'HLx', 'HLy']) delete c.c[q];
  c.f = (t, P) => { anda(P, t, X, Z, [['HR', 0.50, 0.80], ['FR', 0.52, 0.84], ['FL', 0.48, 0.76], ['HL', 0.50, 0.80]], 7); P.by = (P.by || 0) + 3.2 * salta(t, 0.54, 0.78); };
  c.ev = [[0.74, 'golpe', 0.9, 0.065], [0.76, 'tremor', 'FL', 0.6], [0.8, 'casco', 'HL', 1.2], [0.84, 'casco', 'FR', 1.1]];
}

// the heavy ones: seen coming, and whoever they catch goes down and rolls
for (const n of ['esmagar', 'coice', 'investida', 'salto', 'luas']) CLIPS[n].pesado = 1;
