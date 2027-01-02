// What every guardian shares: the arithmetic of bones, curves through keys, limbs of two bones, and things that hang (cloth, weed, chain).
// No drawing here: this file is what goes to the game.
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


// ------------------------------------------------------------------------------------------------ limbs
const Limb = {
  make(P, h, k, f, turn) { // a limb of two bones at rest: where its joints are, and which way it bends
    const H = P[h], K = P[k], F = Array.isArray(f) ? f : P[f], dir = V.norm(V.sub(F, H)), off = V.sub(V.sub(K, H), V.mul(dir, V.dot(V.sub(K, H), dir)));
    const pole = turn || V.norm(off), n = V.cross(dir, V.norm(V.sub(pole, V.mul(dir, V.dot(pole, dir)))));
    return { h, k, H, K, F, a: V.len(V.sub(K, H)), b: V.len(V.sub(F, K)), pole, Bu: M.rt(M.basis(V.sub(K, H), n)), Bl: M.rt(M.basis(V.sub(F, K), n)) };
  },
  bend(B, L, H, F, pole, slip) { // from H it reaches for F; slip = how far the upper joint gives; -> where it got
    let d = V.sub(F, H), l = V.len(d), dir = V.norm(d); const most = L.a + L.b - 0.06;
    if (slip && l > most) { H = V.add(H, V.mul(dir, Math.min(slip, l - most))); d = V.sub(F, H); l = V.len(d); }
    l = clamp(l, Math.abs(L.a - L.b) + 1.2, most); F = V.add(H, V.mul(dir, l));
    const p = V.norm(V.sub(pole, V.mul(dir, V.dot(pole, dir)))), n = V.cross(dir, p), c = clamp((L.a * L.a + l * l - L.b * L.b) / (2 * L.a * l), -1, 1);
    const K = V.add(H, V.add(V.mul(dir, L.a * c), V.mul(p, L.a * Math.sqrt(1 - c * c))));
    const ru = M.rmul(M.basis(V.sub(K, H), n), L.Bu), rl = M.rmul(M.basis(V.sub(F, K), n), L.Bl);
    B[L.h] = { r: ru, t: V.sub(H, M.rv(ru, L.H)) }; B[L.k] = { r: rl, t: V.sub(K, M.rv(rl, L.K)) };
    return F;
  }
};

// ------------------------------------------------------------------------------------------------ what hangs
const Nets = {
  floor: 0.8,                                                                   // what hangs lies on the ground, unless he himself goes under it
  load(d, names) { // d.softs: nets of nodes; d.solid: what they may not go through
    this.names = names; this.solid = d.solid; this.time = 0;
    this.nets = d.softs.map(s => {
      const n = s.rows * s.cols, net = { s, n, p: null, q: null, links: [], rest: s.rest }, id = (r, c) => r * s.cols + c, link = (a, b, k) => net.links.push([a, b, V.len(V.sub(s.rest[a], s.rest[b])), k]);
      for (let r = 0; r < s.rows; r++) for (let c = 0; c < s.cols; c++) {
        if (r) link(id(r - 1, c), id(r, c), 1);
        if (c) link(id(r, c - 1), id(r, c), 0.55);
        if (r && c) { link(id(r - 1, c - 1), id(r, c), 0.15); link(id(r - 1, c), id(r, c - 1), 0.15); }
        if (r > 1) link(id(r - 2, c), id(r, c), 0.10);
      }
      if (s.ring) for (let r = s.held; r < s.rows; r++) net.links.push([id(r, 0), id(r, s.cols - 1), 0, 1, true]);      // sewn shut
      net.pin = i => s.own ? i : i % s.cols; net.br = s.rest.map((_, i) => M.rt(this.frame(s, s.rest, i, [1, 0, 0])));
      return net;
    });
  },
  frame(s, p, i, side) {
    const r = Math.floor(i / s.cols), c = i % s.cols, a = p[Math.max(0, r - 1) * s.cols + c], b = p[Math.min(s.rows - 1, r + 1) * s.cols + c];
    let l = c - 1, e = c + 1; if (s.ring) { if (l < 0) l = s.cols - 2; if (e >= s.cols) e = 1; }
    return M.basis(V.sub(a, b), s.cols > 1 ? V.sub(p[r * s.cols + Math.min(s.cols - 1, e)], p[r * s.cols + Math.max(0, l)]) : side);
  },
  blend(pin, B) { const r = new Array(9).fill(0), t = [0, 0, 0]; for (let k = 0; k < 4; k++) { const w = pin[1][k]; if (!w) continue; const m = B[this.names[pin[0][k]]]; for (let i = 0; i < 9; i++) r[i] += m.r[i] * w; for (let i = 0; i < 3; i++) t[i] += m.t[i] * w; } return { r, t }; },
  reset(B) { for (const n of this.nets) { n.solto = false; n.p = n.rest.map((v, i) => M.at(this.blend(n.s.pins[n.pin(i)], B), v)); n.q = n.p.map(v => v.slice()); } },
  step(B, dt, wind) {
    this.time += dt; const T = this.time, solid = {}; for (const [b, p, q, r] of this.solid) (solid[b] = solid[b] || []).push([M.at(B[b], p), M.at(B[b], q), r]); this.now = solid;
    for (const n of this.nets) {
      const s = n.s, C = s.cols, held = n.solto ? 0 : s.held * C, pin = []; for (let c = 0; c < s.pins.length; c++) pin.push(this.blend(s.pins[c], B));
      for (let i = 0; i < held; i++) { n.q[i] = n.p[i]; n.p[i] = M.at(pin[i], n.rest[i]); }
      for (let i = held; i < n.n; i++) {
        const p = n.p[i], q = n.q[i], row = Math.floor(i / C), gust = (0.6 + 0.4 * Math.sin(T * 1.7 + p[2] * 0.05)) * (1 + 0.5 * Math.sin(T * 5.3 + i * 0.9 + p[1] * 0.12)) * s.wind;
        const a = [wind[0] * gust + 26 * s.wind * Math.sin(T * 3.1 + i * 1.3), -(s.peso || 520) + wind[1] * gust, wind[2] * gust + 20 * s.wind * Math.sin(T * 2.3 + row * 0.8)];
        const o = [0, 1, 2].map(k => p[k] + (p[k] - q[k]) * s.drag + a[k] * dt * dt), to = M.at(pin[n.pin(i)], n.rest[i]), m = n.solto ? 0 : s.memory * (1 + 2.5 * (1 - row / (s.rows - 1)));
        n.q[i] = p; n.p[i] = V.mix(o, to, m);
      }
      for (let it = 0; it < 5; it++) {
        for (const [a, b, l, k] of n.links) {
          const d = V.sub(n.p[b], n.p[a]), e = V.len(d) || 1e-6, fa = a < held ? 0 : 1, fb = b < held ? 0 : 1; if (!fa && !fb) continue;
          const c = (e - l) / e * (e > l ? k : k * 0.35) / (fa + fb); if (fa) n.p[a] = V.add(n.p[a], V.mul(d, c)); if (fb) n.p[b] = V.sub(n.p[b], V.mul(d, c));
        }
        if (it % 2 === 0) for (let i = held; i < n.n; i++) {
          if (!n.solto) for (const k of s.on) for (const [a, b, r] of solid[k] || []) {
            const ab = V.sub(b, a), t = clamp(V.dot(V.sub(n.p[i], a), ab) / (V.dot(ab, ab) || 1), 0, 1), d = V.sub(n.p[i], V.add(a, V.mul(ab, t))), l = V.len(d), R = r + s.pad;
            if (l < R) { n.p[i] = V.add(n.p[i], V.mul(d, R / (l || 1) - 1)); n.q[i] = V.mix(n.q[i], n.p[i], 0.25); }
          }
          if (n.p[i][1] < this.floor) { n.p[i][1] = this.floor; n.q[i] = V.mix(n.q[i], n.p[i], 0.5); }
        }
      }
    }
  },
  put(B, set) { for (const n of this.nets) { const side = M.rv(this.blend(n.s.pins[0], B).r, [1, 0, 0]); for (let i = 0; i < n.n; i++) { const r = M.rmul(this.frame(n.s, n.p, i, side), n.br[i]); set(n.s.first + i, { r, t: V.sub(n.p[i], M.rv(r, n.rest[i])) }); } } }
};
const pack = (out, i, m) => { const o = i * 12; for (let r = 0; r < 3; r++) { out[o + r * 4] = m.r[r * 3]; out[o + r * 4 + 1] = m.r[r * 3 + 1]; out[o + r * 4 + 2] = m.r[r * 3 + 2]; out[o + r * 4 + 3] = m.t[r]; } };
