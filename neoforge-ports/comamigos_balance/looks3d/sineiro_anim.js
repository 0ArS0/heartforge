// How the Drowned Ringer moves. No drawing here: this file is what goes to the game (with motor.js).
// Space: px, x = his left, y up, z = where he looks. A pose is a bag of channels (all 0 at rest).
// Feet are told where to stand, hands where to be, and the limbs follow. Nobody tells the tongue of the bell where to be: it is a weight at the end
// of a chain, and a chain only pulls, along itself. yaw, pitch and length say where he WANTS it; his hand goes ahead of it, as in the throw of the
// hammer, and what it does is what weight and chain do. The bell is a real pendulum too: when it comes back to him, it rings.
'use strict';
const REST = { eye: 1, yaw: 0, pit: -40, len: 40, pousa: 1, gx: -33, gz: 42, gd: 12, water: 3 };
const Rig = {
  load(d) {
    this.names = d.bones.map(b => b[0]); this.ix = {}; this.piv = {}; d.bones.forEach((b, i) => { this.ix[b[0]] = i; this.piv[b[0]] = b[2]; });
    this.softs = d.softs; this.count = d.bones.length + d.softs.reduce((a, s) => a + s.rows * s.cols, 0); this.links = d.links; this.step = d.step; this.sino = d.sino; this.solid = d.solid;
    const P = this.piv, L = (...a) => Limb.make(P, ...a);
    this.limb = { L: L('thL', 'shL', 'ftL', [0.28, 0, 1]), R: L('thR', 'shR', 'ftR', [-0.28, 0, 1]), aL: L('upL', 'foL', 'haL'), aR: L('upR', 'foR', 'haR') };
    this.hold = [-27.2, 20.6, 21.8]; this.chain = d.links * d.step;                // where the chain leaves the fist, and its length
  },
  dir: (yaw, pit) => { const a = yaw * rad, b = pit * rad; return [Math.sin(a) * Math.cos(b), Math.sin(b), Math.cos(a) * Math.cos(b)]; },
  solve(P) {
    const B = {}, g = k => P[k] === undefined ? REST[k] || 0 : P[k], pv = this.piv, L = this.limb, joint = (up, name, x, y, z) => M.mul(up, M.about(pv[name], M.rot(x, y, z)));
    const root = B.root = { r: I3, t: [g('x'), g('y'), g('z')] };
    const turn = M.ry(g('bry')), b = M.mul(root, M.mul({ r: turn, t: [0, 0, 0] }, M.move([g('bx'), g('by'), g('bz')])));      // he turns about the middle of his feet
    const body = B.body = joint(b, 'body', g('brx'), 0, g('brz')), belly = B.belly = joint(body, 'belly', g('tx'), g('ty'), g('tz')), chest = B.chest = joint(belly, 'chest', g('cx'), g('cy'), g('cz'));
    B.head = joint(chest, 'head', g('hx'), g('hy'), g('hz'));
    for (const k of ['L', 'R']) {
      const l = L[k], an = pv['ft' + k], sole = [an[0], 0, an[2] + 1], own = M.ry(g(k + 'r'));
      const s = V.add(M.rv(own, V.add(sole, [g(k + 'x'), 0, g(k + 'z')])), V.add(root.t, [0, g(k + 'y'), 0])), r = M.rmul(M.rmul(own, M.ry(g(k + 'w'))), M.rx(g(k + 'p')));
      const F = Limb.bend(B, l, M.at(body, l.H), V.add(s, M.rv(r, [0, 7, -1])), M.rv(M.mix(own, body.r, 0.5), l.pole), 4);
      B['ft' + k] = { r, t: V.sub(F, M.rv(r, an)) };
    }
    const arm = (k, x, y, z, w, el, bend, aim) => {
      const l = L['a' + k], rest = pv['ha' + k], sh = M.at(chest, l.H), off = [g(x), g(y), g(z)], ground = { r: turn, t: root.t };
      let to = V.mix(M.at(chest, V.add(rest, off)), M.at(ground, V.add(rest, off)), clamp(g(w), 0, 1)); if (k === 'R') to = V.add(to, M.rv(turn, [g('mx'), g('my'), g('mz')])); const pole = M.rv(M.mix(chest.r, turn, clamp(g(w), 0, 1)), M.rv(M.rot(0, 0, (k === 'L' ? 1 : -1) * g(el)), l.pole));
      const F = Limb.bend(B, l, sh, to, pole, 3.5); let r = M.rmul(B['fo' + k].r, M.rx(g(bend)));
      if (aim) { const now = M.rv(r, V.norm(V.sub(this.hold, rest))), t = V.norm(V.sub(aim(F), F)), ful = M.turn(now, t); r = M.rmul(M.mix(I3, ful, V.dot(now, t) < -0.6 ? 0.12 : 0.26), r); }
      B['ha' + k] = { r, t: V.sub(F, M.rv(r, rest)) }; return F;
    };
    arm('L', 'ex', 'ey', 'ez', 'ew', 'elL', 'eR');
    // the tongue: on the ground where it was left, or out at the end of the chain
    const most = this.chain - 1.5, sw = this.dir(g('yaw'), g('pit')), lie = M.rv(M.ry(g('gd')), [0, -0.02, 1]), po = clamp(g('pousa'), 0, 1);
    const ringAt = H => { let G = V.add(H, V.mul(sw, most)); if (po > 0) { const P0 = V.add(root.t, [g('gx'), 5.5, g('gz')]); G = V.mix(G, P0, po); } return G; };
    arm('R', 'ax', 'ay', 'az', 'aw', 'elR', 'aR', F => P.mira || ringAt(F));
    const H = B.hold = M.at(B.haR, this.hold); let G = ringAt(H), d = V.norm(V.mix(sw, lie, ease(0, 1, po)));
    const hitting = clamp(g('bate'), 0, 1); if (hitting > 0) { const T = M.at(chest, [-21.5, 67, -31]), e = V.norm(V.sub(T, H)); G = V.mix(G, V.sub(T, V.mul(e, 14.5)), hitting); d = V.norm(V.mix(d, e, hitting)); }
    let off = V.sub(G, H), far = V.len(off); if (far > most) { G = V.add(H, V.mul(off, most / far)); }
    const ball = V.add(G, V.mul(d, 14.5)), low = 6.4 - ball[1]; if (low > 0) { d = V.norm(V.add(d, [0, low / 14.5, 0])); G = [G[0], Math.max(G[1], 3.2), G[2]]; const b2 = G[1] + d[1] * 14.5; if (b2 < 6.4) G[1] += 6.4 - b2; off = V.sub(G, H); far = V.len(off); if (far > this.chain) G = V.add(H, V.mul(off, this.chain / far)); }
    const spin = M.rmul(M.basis(V.mul(d, -1), Math.abs(d[0]) > 0.9 ? [0, 0, 1] : [1, 0, 0]), M.ry(g('roda')));
    B.tongue = { r: spin, t: V.sub(G, M.rv(spin, [0, 40, 0])) }; B.ring = G; B.ball = V.add(G, V.mul(d, 14.5));
    return B;
  }
};

// ------------------------------------------------------------------------------------------------ bell and chain
const G0 = 760;                                                                    // px/s2, as in everything else that hangs here
const Hang = {
  HEAD: 14.5, SUB: 4,
  reset(B, P) {
    this.a = this.va = this.b = this.vb = 0; B.bell = this.bell(B, P); Nets.reset(B); Nets.step(B, 1 / 120, [0, 0, 0]); this.last = this.v = null; this.sm = null; this.toll = 0; this.ground = 0.9; this.mi = null;
    const n = Rig.links; this.p = []; for (let i = 0; i <= n; i++) this.p.push(V.mix(B.hold, B.ring, i / n)); this.p.push(B.ball.slice()); this.q = this.p.map(v => v.slice()); this.was = { hold: B.hold }; this.side = null; this.vb0 = null; this.tug = 0; this.at = undefined; this.bateu = this.tocou = 0;
    for (let i = 0; i < 90; i++) this.links(B, P, 1 / 120);
  },
  // nodes 0..n are the joints of the chain (0 = his fist, n = the ring of the tongue), n+1 = the head of the tongue, by far the heaviest.
  // On the head act its weight, the chain and the ground. Nothing else.
  links(B, P, dt) {
    const n = Rig.links, N = n + 1, SUB = this.SUB, h = dt / SUB, step = Rig.step, whole = Rig.chain, far = whole + this.HEAD, flow = (P.chao || 0) * h;
    const p = this.fp || (this.fp = new Float64Array(3 * (N + 1))), q = this.fq || (this.fq = new Float64Array(3 * (N + 1))), W = this.W || (this.W = Float64Array.from({ length: N + 1 }, (_, i) => i === 0 ? 0 : i === N ? 0.02 : i === n ? 0.25 : 1));
    for (let i = 0; i <= N; i++) for (let k = 0; k < 3; k++) { p[i * 3 + k] = this.p[i][k]; q[i * 3 + k] = this.q[i][k]; }
    const join = (i, j, l, kind) => { // kind: 0 = keeps the length, 1 = a rope (only when taut), 2 = may not fold
      const I = i * 3, J = j * 3, x = p[J] - p[I], y = p[J + 1] - p[I + 1], z = p[J + 2] - p[I + 2], e = Math.sqrt(x * x + y * y + z * z) || 1e-6; if (kind === 1 && e <= l || kind === 2 && e >= l) return;
      const a = W[i], b = W[j], c = (e - l) / e / (a + b) * (kind === 2 ? 0.5 : 1); p[I] += x * c * a; p[I + 1] += y * c * a; p[I + 2] += z * c * a; p[J] -= x * c * b; p[J + 1] -= y * c * b; p[J + 2] -= z * c * b;
    };
    const solid = [], axis = [M.at(B.bell, V.mix(Rig.sino.top, Rig.sino.lip, 0.2)), M.at(B.bell, V.mix(Rig.sino.top, Rig.sino.lip, 0.97))], bd = V.sub(axis[1], axis[0]), bb = V.dot(bd, bd); for (const k of ['chest', 'head', 'belly', 'body', 'thR', 'shR', 'thL', 'shL']) for (const [a, b, r] of Nets.now[k]) { const u = V.sub(b, a); solid.push([a[0], a[1], a[2], u[0], u[1], u[2], V.dot(u, u) || 1, r]); }
    for (let u = 1; u <= SUB; u++) {
      for (let i = 1; i <= N; i++) { const I = i * 3, keep = i === N ? 0.9999 : 0.998; for (let k = 0; k < 3; k++) { const o = p[I + k]; p[I + k] = o + (o - q[I + k]) * keep - (k === 1 ? G0 * h * h : 0); q[I + k] = o; } }
      for (let k = 0; k < 3; k++) p[k] = this.was.hold[k] + (B.hold[k] - this.was.hold[k]) * u / SUB;
      for (let it = 0; it < 12; it++) {
        join(0, N, far, 1); join(0, n, whole, 1);                                         // a chain does not stretch, however hard he swings
        for (let i = 0; i < n; i++) join(i, i + 1, step, 0);
        join(n, N, this.HEAD, 0);
        for (let i = 0; i < n - 1; i++) join(i, i + 2, step * 1.05, 2);                   // links do not fold onto themselves
        if (it % 4 === 0) for (let i = 1; i <= N; i++) {
          const I = i * 3, pad = i === N ? 7.2 : i === n ? 2.2 : 1.8;
          for (const c of solid) { const x = p[I] - c[0], y = p[I + 1] - c[1], z = p[I + 2] - c[2], t = clamp((x * c[3] + y * c[4] + z * c[5]) / c[6], 0, 1), X = x - c[3] * t, Y = y - c[4] * t, Z = z - c[5] * t, l = X * X + Y * Y + Z * Z, R = c[7] + pad; if (l < R * R) { const g = R / (Math.sqrt(l) || 1) - 1; p[I] += X * g; p[I + 1] += Y * g; p[I + 2] += Z * g; } }
          if (i === N && !(P.solta > 0)) { // iron on bronze: it bounces, and the bell sounds
            const a = axis[0], x = p[I] - a[0], y = p[I + 1] - a[1], z = p[I + 2] - a[2], t = clamp((x * bd[0] + y * bd[1] + z * bd[2]) / bb, 0, 1), d = [x - bd[0] * t, y - bd[1] * t, z - bd[2] * t], l = V.len(d) || 1, R = 12.3 + 4.6 * t + 35 * Math.max(0, t - 0.8) + 7;
            if (l < R) {
              const e = V.mul(d, 1 / l), into = -((p[I] - q[I]) * e[0] + (p[I + 1] - q[I + 1]) * e[1] + (p[I + 2] - q[I + 2]) * e[2]); for (let k = 0; k < 3; k++) p[I + k] += e[k] * (R - l);
              if (into > 0) { this.tocou = Math.max(this.tocou || 0, into / h); const now = (p[I] - q[I]) * e[0] + (p[I + 1] - q[I + 1]) * e[1] + (p[I + 2] - q[I + 2]) * e[2]; for (let k = 0; k < 3; k++) q[I + k] += e[k] * (now - 0.35 * into); }
            }
          }
          const low = i === N ? 6.4 : i === n ? 2.4 : this.ground; if (p[I + 1] < low) {
            const fell = (q[I + 1] - p[I + 1]) / h; p[I + 1] = low; if (i === N && fell > 120) this.bateu = Math.max(this.bateu || 0, fell);
            if (i < N || it === 0) { // dry friction: it stops what is slow, not what is fast
              const x = p[I] - q[I], z = p[I + 2] - q[I + 2] + flow, l = Math.sqrt(x * x + z * z) || 1e-9, rub = i === N ? (fell > 120 ? 0.7 * fell * h : 0.55 * G0 * h * h) : 0.9 * G0 * h * h, c = Math.min(1, rub / l); q[I] += x * c; q[I + 2] += z * c;
            } q[I + 1] = low;
          }
        }
      }
    }
    for (let i = 0; i <= N; i++) { this.p[i] = [p[i * 3], p[i * 3 + 1], p[i * 3 + 2]]; this.q[i] = [q[i * 3], q[i * 3 + 1], q[i * 3 + 2]]; }
    const P1 = this.p;
    this.was = { hold: B.hold };
    const d = V.norm(V.sub(P1[N], P1[n])), spin = M.rmul(M.basis(V.mul(d, -1), Math.abs(d[0]) > 0.9 ? [0, 0, 1] : [1, 0, 0]), M.ry(P.roda || 0));
    B.ring = P1[n].slice(); B.ball = V.add(B.ring, V.mul(d, this.HEAD)); B.tongue = { r: spin, t: V.sub(B.ring, M.rv(spin, [0, 40, 0])) };
  },
  // What the weight does to him: the hand points along the chain, and his trunk leans the other way, the more the chain pulls.
  feel(B, P, dt) {
    const N = Rig.links + 1, v = V.mul(V.sub(this.p[N], this.q[N]), this.SUB / dt), acc = this.vb0 ? V.mul(V.sub(v, this.vb0), 1 / dt) : [0, 0, 0]; this.vb0 = v;
    const on = this.p[N][1] < 7 ? 0.15 : 1, pull = clamp(V.len(V.add(acc, [0, G0, 0])) / G0 - 0.6, 0, 11) / 11 * on; this.tug = (this.tug || 0) + (pull - (this.tug || 0)) * (1 - Math.exp(-7 * dt));
    const d = M.rv(M.rt(B.chest.r), V.norm(V.sub(this.p[N], this.p[0]))), k = 8 * this.tug;
    P.cx = (P.cx || 0) - k * d[2]; P.cz = (P.cz || 0) + k * d[0]; P.bx = (P.bx || 0) - 0.5 * k * d[0]; const m = V.sub(V.mix(this.p[3], this.p[6], 0.5), this.p[0]); this.mi = this.mi ? V.mix(this.mi, m, 1 - Math.exp(-7 * dt)) : m; P.mira = V.add(this.p[0], this.mi);   // a fist that holds, not one more link Object.assign(B, Rig.solve(P));
  },
  // What the tongue does on its own: it leaves the water, it falls back into it. Nobody writes these instants down; they come from the movement.
  heard(t, ev) {
    const y = this.p[Rig.links + 1][1], hit = this.bateu || 0, out = []; this.bateu = this.tocou = 0; if (!(t >= this.at)) { this.at = t; this.wet = t; this.fell = -1; this.up = y > 10; } this.at = t;
    if (hit > 250 && t - this.fell > 0.3) { this.fell = t; if (!ev.some(e => ['esmaga', 'pancada', 'baque', 'sino'].includes(e[1]) && Math.abs(e[0] - t) < 0.15)) out.push([t, 'cai', clamp(hit / 900, 0.3, 1)]); }
    if (y < 7) { if (this.up) this.wet = t; this.up = false; } else if (y > 10 && !this.up) { if (t - this.wet > 0.25) out.push([t, 'sai']); this.up = true; } return out;
  },
  // the bell leans on his back; thrown off it, it comes back and rings. -> strength of the stroke, or 0
  step(B, P, dt, wind) {
    this.feel(B, P, dt); B.bell = this.bell(B, P); Nets.step(B, dt, wind); this.links(B, P, dt); let rang = 0;
    const top = Rig.sino.top, ax = Rig.sino.ax, c = M.at(B.chest, Rig.piv.bell); let acc = [0, 0, 0];
    if (this.last) { const v = V.mul(V.sub(c, this.last), 1 / dt); if (this.v) { acc = V.mul(V.sub(v, this.v), 1 / dt); const l = V.len(acc); if (l > 2600) acc = V.mul(acc, 2600 / l); this.sm = this.sm ? V.mix(this.sm, acc, 0.12) : acc; acc = this.sm; } this.v = v; } this.last = c;
    const inv = M.rt(B.chest.r), pull = V.sub(M.rv(inv, [0, -640, 0]), M.rv(inv, acc)), down = V.mul(ax, -1);   // what pulls it, seen from his back
    const arm = M.rv(M.rx(this.a), down), R = 27, back = V.cross([1, 0, 0], arm);                     // angle a opens it away from him (about his left-right axis)
    const spin = (P.roda2 || 0) * 1;                                                     // the pull of a fast turn
    this.va += (V.dot(pull, back) / R / rad + spin) * dt; this.va *= Math.exp(-0.9 * dt); this.a += this.va * dt;
    const side = V.dot(pull, [1, 0, 0]); this.vb += (side / R / rad * 0.55 - 150 * this.b) * dt; this.vb *= Math.exp(-2.4 * dt); this.b = clamp(this.b + this.vb * dt, -13, 13);
    if (this.a < 0) { this.a = 0; if (this.va < 0) { if (this.va < -42) rang = clamp(-this.va / 190, 0.15, 1); this.va *= -0.28; if (Math.abs(this.va) < 9) this.va = 0; } } if (this.a > 16) { this.va -= (this.a - 16) * 70 * dt; this.va *= Math.exp(-2.5 * dt); } if (this.a > 40) { this.a = 40; this.va = Math.min(0, this.va); }
    return rang;
  },
  bell(B, P) {
    const hung = M.mul(B.chest, M.about(Rig.piv.bell, M.rot(this.a || 0, 0, this.b || 0))), w = ease(0, 1, P.solta || 0); if (!w) return hung;
    const up = M.turn(Rig.sino.ax, [0, 1, 0]), r = M.rmul(M.rmul(M.ry(P.sg || 0), M.rx(P.st || 0)), up), t = V.sub(V.add(B.root.t, [P.sx || 0, P.sy || 0, P.sz || 0]), M.rv(r, Rig.sino.lip)), free = { r, t };
    if (w >= 1) return free; const q = M.mix(hung.r, r, w), l0 = V.mix(M.at(hung, Rig.sino.lip), M.at(free, Rig.sino.lip), w); return { r: q, t: V.sub(l0, M.rv(q, Rig.sino.lip)) };
  },
  bones(B, P, out) {
    const n = Rig.links, p = this.p; B.bell = this.bell(B, P);
    let x = M.rv(B.haR.r, [1, 0, 0]), y = M.rv(B.haR.r, [0, 1, 0]); for (let i = 0; i < n; i++) { const d = V.norm(V.sub(p[i], p[i + 1])); x = M.rv(M.turn(y, d), x); y = d; const r = M.basis(d, x), at = V.mix(p[i], p[i + 1], 0.5); B['elo' + i] = { r, t: V.sub(at, M.rv(r, [0, 60 - i * Rig.step, 0])) }; }
    Rig.names.forEach((n2, i) => B[n2] && pack(out, i, B[n2])); Nets.put(B, (i, m) => pack(out, i, m));
  }
};

// ------------------------------------------------------------------------------------------------ his walk
// Every step is a fall he stops with his leg: the foot hangs, comes down all at once, the body drops onto it, and only then he rises again.
const PASSO = { T: 2.7, duty: 0.66, L: 34, h: 10 }, CORRE = { T: 1.3, duty: 0.56, L: 42, h: 13 };      // he does not run: he falls forward, and keeps arriving in time
const fall = (q, d) => { q = ((q - (d || 0)) % 1 + 1) % 1; return q < 0.11 ? ease(0, 0.11, q) : q < 0.24 ? 1 - 0.22 * ease(0.11, 0.24, q) : q < 0.36 ? 0.78 + 0.07 * ease(0.24, 0.36, q) : 0.85 * (1 - ease(0.36, 0.96, q)); };   // 0 up, 1 all his weight down
function walk(P, ph, k, G = PASSO) {
  const add = (c, v) => P[c] = (P[c] || 0) + v * k, off = { L: 0, R: 0.5 }, mid = { L: -4, R: 4 };
  for (const l in off) {
    const q = ((ph - off[l]) % 1 + 1) % 1; let z, y = 0, p = 0;
    if (q < G.duty) { const s = q / G.duty; z = G.L * (0.5 - s); p = s > 0.76 ? 32 * ease(0.76, 1, s) : -4 * (1 - ease(0, 0.05, s)); y = s > 0.76 ? 2.9 * ease(0.76, 1, s) : 0; }
    else { const s = (q - G.duty) / (1 - G.duty), e = ease(0, 0.86, s); z = G.L * (e - 0.5); y = 2.9 * (1 - ease(0, 0.35, s)) + G.h * ease(0, 0.52, s) * (1 - Math.pow(clamp((s - 0.66) / 0.34, 0, 1), 1.7)); p = 32 * (1 - ease(0, 0.45, s)) - 16 * ease(0.45, 0.8, s) + 12 * ease(0.9, 1, s); }
    add(l + 'z', z + mid[l]); add(l + 'y', Math.max(0, y)); add(l + 'p', p);
  }
  const d = fall(2 * ph), late = fall(2 * ph, 0.07), last = fall(2 * ph, 0.13), side = wave(ph, 0.27);                     // the shock climbs: hips, chest, head
  add('by', 0.4 - 6.4 * d); add('bx', 4.4 * side); add('brz', -5.2 * wave(ph, 0.21)); add('bry', -6 * wave(ph, 0.02)); add('brx', 2 + 2.4 * d);
  add('tz', 4.2 * wave(ph, 0.27)); add('ty', 4 * wave(ph, 0.05)); add('cy', 7 * wave(ph, 0.09)); add('cz', 2.8 * wave(ph, 0.33)); add('tx', 1 + 4.2 * late); add('cx', 0.5 + 4.6 * late);
  add('hx', -7 + 9 * last); add('hz', -3.6 * wave(ph, 0.36)); add('ez', -11 * wave(ph, 0.08)); add('ey', 3.2 - 4.6 * last); add('eR', 9 * wave(ph, 0.16)); add('ay', -2.4 * last);
}

// ------------------------------------------------------------------------------------------------ what he does
// c = keyed channels; f = what is added by formula; ev = what happens when; aviso = seconds of warning before it hurts
const k = (...a) => a;
const breath = (P, t, a, T) => { const b = Math.sin(2 * Math.PI * t / (T || 4)), add = (c, v) => P[c] = (P[c] || 0) + v * a; add('cx', -1.9 * b); add('tx', 0.7 * b); add('hx', 1.1 * Math.sin(2 * Math.PI * t / (T || 4) - 0.6)); add('by', -0.6 + 0.35 * b); add('ey', 0.5 * b); add('ay', 0.4 * b); };
const CLIPS = {
  vigilia: {
    nome: 'Vigília', texto: 'Respira pesado, balança sob o sino e vira a cabeça, como quem ouviu alguém.', dur: 8, loop: true, cam: [24, 7, 195],
    c: {
      hy: k([0, 0], [1.0, 2], [2.0, -20], [3.4, -22], [4.0, -6], [4.6, 20], [6.3, 23], [7.3, 2], [8, 0]), hx: k([0, 4], [1.6, 7], [2.6, 2], [3.7, 8], [4.5, -11], [6.2, -9], [7.2, 6], [8, 4]), hz: k([0, 0], [2.2, 5], [3.6, 3], [4.8, -7], [6.2, -6], [7.5, 0], [8, 0]),
      cy: k([0, 0], [2.3, -5], [3.6, -5], [5.0, 6], [6.5, 6], [8, 0]), brz: k([0, 0], [1.8, 1.8], [3.8, 0.6], [5.6, -2.0], [8, 0]), bx: k([0, 0], [1.9, 1.8], [3.8, 0.4], [5.7, -2.0], [8, 0]), tz: k([0, 0], [2.0, -2.2], [4.0, 0], [5.9, 2.2], [8, 0]), cz: k([0, 0], [2.3, -1.4], [4.2, 0], [6.1, 1.4], [8, 0]),
      ez: k([0, 0], [2.2, -3], [4.6, 2], [6.5, 3], [8, 0]), ex: k([0, 0], [2.4, 1.5], [5.6, -1], [8, 0]), eye: k([0, 1], [4.3, 0.9], [4.8, 1.9], [6.2, 1.7], [7.4, 1], [8, 1])
    }, f: (t, P) => breath(P, t, 1), ev: []
  },
  passo: {
    nome: 'Passo', texto: 'Anda devagar e não para. O sino bate nas costas dele a cada passada.', dur: PASSO.T * 2, loop: true, chao: PASSO.L / (PASSO.duty * PASSO.T), cam: [-40, 7, 215],
    c: { gx: k([0, -38]), gz: k([0, -22]), gd: k([0, 190]), ax: k([0, -3]), ay: k([0, 3]), az: k([0, -17]), elR: k([0, 8]), hy: k([0, -4], [PASSO.T, 5], [PASSO.T * 2, -4]) },
    f: (t, P) => { const ph = t / PASSO.T; walk(P, ph, 1); P.gz += 1.8 * wave(ph, 0.3); P.gx += 1.2 * wave(ph, 0.1); P.gd += 5 * wave(ph, 0.2); P.az += 3.5 * wave(ph, 0.1); }, ev: [[0.02, 'pe', 'L', 2.6], [PASSO.T / 2 + 0.02, 'pe', 'R', 2.6], [PASSO.T + 0.02, 'pe', 'L', 2.6], [PASSO.T * 1.5 + 0.02, 'pe', 'R', 2.6]], arrasta: true
  },
  desafio: {
    nome: 'Desafio', texto: 'Ele te notou: arranca o badalo da água e toca o próprio sino.', dur: 5.6, cam: [-24, 6, 215],
    c: {
      bate: k([0, 0], [1.97, 0], [2.12, 1], [2.17, 1], [2.34, 0], [5.6, 0]), livre: k([0, 0], [2.2, 0], [2.3, 0.94], [3.5, 0.94], [3.8, 0], [5.6, 0]), pousa: k([0, 1], [0.85, 1], [1.10, 0], [3.3, 0], [3.62, 1], [5.6, 1]), yaw: k([0, -20], [0.85, -25], [1.25, -72], [1.6, -112], [1.95, -140], [2.12, -192], [2.3, -176], [2.7, -112], [3.1, -60], [3.5, -22], [5.6, -20]), pit: k([0, -40], [0.85, -50], [1.25, -46], [1.6, -8], [1.95, 24], [2.12, -4], [2.3, -10], [2.7, -34], [3.1, -42], [3.5, -44], [5.6, -40]), len: k([0, 40], [1.2, 43], [1.9, 43], [2.12, 36], [2.4, 42], [3.3, 43], [5.6, 40]),
      ax: k([0, 0], [0.6, 0], [0.95, -2], [1.5, -10], [1.95, -10], [2.12, -8], [2.6, -12], [3.3, -5], [4.0, 0], [5.6, 0]), ay: k([0, 0], [0.6, 2], [0.9, 2], [1.5, 32], [1.92, 48], [2.12, 46], [2.6, 32], [3.3, 9], [4.0, 0], [5.6, 0]), az: k([0, 0], [0.6, 0], [1.0, -6], [1.5, -8], [1.92, 2], [2.12, -3], [2.6, -6], [3.3, 0], [4.0, 0], [5.6, 0]), elR: k([0, 0], [1.9, 20], [2.6, 10], [3.4, 0], [5.6, 0]),
      hx: k([0, 3], [0.5, -12], [0.9, -14], [1.5, 2], [2.0, 8], [2.14, -6], [2.5, -26], [3.5, -28], [4.3, -4], [5.6, 4]), hy: k([0, 0], [0.5, -5], [1.5, -14], [2.1, -10], [2.6, 0], [5.6, 0]), hz: k([0, 0], [1.6, 8], [2.3, 0], [5.6, 0]),
      ty: k([0, 0], [0.9, 4], [1.5, -14], [1.95, -19], [2.12, -24], [2.5, -4], [3.4, 2], [4.4, 0], [5.6, 0]), cy: k([0, 0], [0.9, 5], [1.5, -14], [1.95, -20], [2.12, -26], [2.5, -4], [3.4, 2], [4.4, 0], [5.6, 0]), tx: k([0, 0], [0.9, 6], [1.5, 0], [1.95, -4], [2.14, -3], [2.55, -9], [3.5, -9], [3.66, 4], [4.4, 0], [5.6, 0]), cx: k([0, 0], [0.9, 7], [1.5, -3], [2, -5], [2.14, -4], [2.55, -12], [3.5, -12], [3.68, 6], [4.5, 0], [5.6, 0]), cz: k([0, 0], [1.4, -5], [2.1, 4], [2.6, 0], [5.6, 0]),
      by: k([0, 0], [0.5, 0.5], [0.95, -5], [1.5, -1], [2.0, 0.6], [2.14, -3.2], [2.6, -1], [3.5, -1], [3.68, -5], [4.3, -1], [5.6, 0]), bx: k([0, 0], [1.0, -2], [1.9, 2.5], [2.6, 0], [5.6, 0]), brz: k([0, 0], [1.0, 2], [1.9, -3.5], [2.2, 1.5], [2.8, 0], [5.6, 0]),
      ex: k([0, 0], [1.0, 0], [2.0, 4], [2.6, 15], [3.5, 15], [4.2, 2], [5.6, 0]), ey: k([0, 0], [1.0, 0], [2.0, 5], [2.6, 18], [3.5, 19], [4.2, 2], [5.6, 0]), ez: k([0, 0], [1.0, 4], [2.1, -8], [2.6, -2], [3.5, -2], [4.2, 0], [5.6, 0]),
      Lz: k([0, 0], [1.05, 0], [1.4, 6], [3.9, 6], [4.25, 0], [5.6, 0]), Ly: k([0, 0], [1.05, 0], [1.22, 5], [1.4, 0], [3.9, 0], [4.08, 4], [4.25, 0], [5.6, 0]), eye: k([0, 1], [0.5, 2.1], [1.9, 1.7], [2.15, 3], [3.4, 2.6], [4.6, 1.3], [5.6, 1])
    }, f: (t, P) => { const a = ease(2.5, 2.7, t) * (1 - ease(3.2, 3.5, t)); P.hx += a * 2.0 * Math.sin(t * 41); P.hy = (P.hy || 0) + a * 2.4 * Math.sin(t * 33); P.cx += a * 0.9 * Math.sin(t * 41 + 1); breath(P, t, ease(4.2, 4.9, t)); }, ev: [[1.4, 'pe', 'L', 1], [2.17, 'dobre', 1], [4.25, 'pe', 'L', 0.6]]
  },
  martelo: {
    nome: 'Martelo', texto: 'Para quem está na frente, mesmo longe. O badalo dá a volta por trás dele e desce.', dur: 3.9, aviso: 1.5, lugar: 'frente', cam: [-34, 9, 235], alvo: [-3, 92, 65],
    c: {
      firme: k([0, 0], [1.25, 0], [1.4, 1], [1.56, 1], [1.6, 0], [3.9, 0]), livre: k([0, 0], [1.54, 0], [1.57, 1], [2.45, 1], [2.9, 0], [3.9, 0]), pousa: k([0, 1], [0.25, 1], [0.5, 0], [2.5, 0], [3.0, 1], [3.9, 1]), yaw: k([0, -20], [0.5, -6], [0.9, 8], [1.3, 8], [1.56, 9], [2.6, 8], [3.9, 8]), pit: k([0, -40], [0.25, -48], [0.55, -95], [0.9, -152], [1.15, -178], [1.3, -205], [1.42, -262], [1.5, -322], [1.56, -376], [1.62, -384], [2.5, -386], [2.9, -392], [3.9, -400]), len: k([0, 40], [0.5, 42], [1.56, 44.5], [2.3, 44.5], [3.0, 40], [3.9, 40]),
      gx: k([0, -33], [2.4, -33], [2.41, -20], [3.0, -28], [3.9, -33]), gz: k([0, 42], [2.4, 42], [2.41, 62], [3.0, 48], [3.9, 42]),
      ax: k([0, 0], [0.5, -14], [0.95, -6], [1.25, -8], [1.42, 0], [1.56, 17], [2.3, 15], [3.1, 2], [3.9, 0]), ay: k([0, 0], [0.5, 20], [0.95, 14], [1.2, 30], [1.34, 50], [1.45, 54], [1.56, 20], [1.66, 10], [2.3, 9], [3.1, 1], [3.9, 0]), az: k([0, 0], [0.5, -14], [0.95, -24], [1.2, -22], [1.36, -9], [1.47, 12], [1.56, 23], [1.7, 20], [2.3, 15], [3.1, 1], [3.9, 0]), elR: k([0, 0], [1.2, 24], [1.45, 10], [1.6, 0], [3.9, 0]),
      ty: k([0, 0], [0.5, -7], [0.95, -15], [1.3, -13], [1.56, 14], [2.3, 12], [3.3, 0], [3.9, 0]), cy: k([0, 0], [0.5, -9], [0.95, -22], [1.3, -18], [1.56, 20], [2.3, 17], [3.3, 0], [3.9, 0]), tx: k([0, 0], [0.5, 1.86], [1, -4], [1.32, -11], [1.56, 6.96], [1.7, 8.82], [2.3, 6.96], [3.2, 0.93], [3.9, 0]), cx: k([0, 0], [0.5, 1.66], [1, -7], [1.32, -18], [1.56, 8.32], [1.7, 11.23], [2.3, 8.74], [3.2, 0.83], [3.9, 0]), cz: k([0, 0], [1.0, -6], [1.56, 6], [2.5, 2], [3.9, 0]),
      hx: k([0, 3], [0.5, -6], [1, -2], [1.32, 4], [1.56, -20], [2.3, -20], [3.2, 0], [3.9, 4]), hy: k([0, 0], [0.5, 9], [1.0, 24], [1.32, 20], [1.56, -18], [2.3, -14], [3.2, 0], [3.9, 0]),
      by: k([0, 0], [0.5, -2], [0.95, -4.5], [1.3, 1.2], [1.56, -6], [1.7, -8.5], [2.3, -6.5], [3.2, -1], [3.9, 0]), bz: k([0, 0], [0.5, -2], [0.95, -6], [1.3, -5], [1.56, 7], [2.3, 7], [3.2, 0], [3.9, 0]), brx: k([0, 0], [0.95, -2], [1.32, -6], [1.6, 4.2], [2.3, 3], [3.3, 0], [3.9, 0]), bry: k([0, 0], [0.95, -12], [1.3, -9], [1.56, 9], [2.3, 8], [3.3, 0], [3.9, 0]),
      ex: k([0, 0], [0.95, 4], [1.3, 6], [1.56, 8], [2.3, 5], [3.3, 0], [3.9, 0]), ey: k([0, 0], [0.95, 9], [1.3, 22], [1.56, 6], [2.3, 4], [3.3, 0], [3.9, 0]), ez: k([0, 0], [0.95, 14], [1.3, 15], [1.56, -15], [2.3, -11], [3.3, 0], [3.9, 0]),
      Lz: k([0, 0], [1.22, 0], [1.5, 15], [2.9, 15], [3.25, 0], [3.9, 0]), Ly: k([0, 0], [1.22, 0], [1.36, 9], [1.5, 0], [2.9, 0], [3.08, 5], [3.25, 0], [3.9, 0]), Lp: k([0, 0], [1.22, 0], [1.4, -16], [1.5, 0], [3.9, 0]), Rp: k([0, 0], [1.45, 0], [1.6, 26], [2.4, 22], [2.8, 0], [3.9, 0]), Ry: k([0, 0], [1.45, 0], [1.6, 2.6], [2.4, 2.2], [2.8, 0], [3.9, 0]),
      eye: k([0, 1], [0.9, 2.1], [1.6, 2.6], [2.6, 1.3], [3.9, 1])
    }, f: (t, P) => { const a = ease(0.92, 1.0, t) * (1 - ease(1.14, 1.2, t)); P.yaw += a * 1.2 * Math.sin(t * 50); P.cx += a * 0.6 * Math.sin(t * 44); breath(P, t, ease(2.6, 3.4, t)); }, ev: [[1.28, 'corte'], [1.5, 'pe', 'L', 1.5], [1.56, 'esmaga', 1.25, 0.10], [3.25, 'pe', 'L', 0.6]], rastro: [1.16, 1.60]
  },
  giro: {
    nome: 'Roda do Sino', texto: 'Para quem o cerca. Ele torce o corpo, segura, e gira inteiro com o badalo rente à água.', dur: 4.9, aviso: 1.45, lugar: 'em volta', cam: [18, 22, 260], alvo: [56, 30, 110],
    c: {
      firme: k([0, 0], [1.4, 0], [1.55, 0.6], [2.45, 0.6], [2.6, 0], [4.9, 0]), livre: k([0, 0], [2.55, 0], [2.7, 1], [3.3, 1], [3.7, 0], [4.9, 0]), pousa: k([0, 1], [0.3, 1], [0.6, 0], [3.15, 0], [3.6, 1], [4.9, 1]), yaw: k([0, -20], [0.3, -26], [0.75, -95], [1.1, -138], [1.38, -148], [1.6, -96], [1.85, 10], [2.1, 126], [2.35, 236], [2.6, 306], [2.9, 334], [3.3, 340], [4.9, 340]), pit: k([0, -40], [0.5, -34], [0.9, -28], [1.38, -25], [1.7, -24], [2.4, -25], [2.8, -32], [3.2, -42], [4.9, -40]), len: k([0, 40], [0.9, 42], [1.5, 44.5], [2.6, 44.5], [3.4, 40], [4.9, 40]),
      bry: k([0, 0], [0.5, 8], [0.95, -34], [1.38, -42], [1.6, -6], [1.85, 92], [2.1, 206], [2.35, 306], [2.6, 352], [2.85, 366], [3.3, 360], [4.9, 360]), ty: k([0, 0], [0.95, -14], [1.38, -18], [1.7, -6], [2.3, 4], [2.8, 12], [3.5, 0], [4.9, 0]), cy: k([0, 0], [0.95, -22], [1.38, -30], [1.7, -8], [2.3, 6], [2.8, 18], [3.6, 0], [4.9, 0]),
      tx: k([0, 0], [0.9, 6], [1.38, 8], [1.9, 2], [2.5, 2], [2.9, 9], [3.6, 2], [4.9, 0]), cx: k([0, 0], [0.9, 5], [1.38, 7], [1.9, -6], [2.5, -4], [2.95, 12], [3.6, 2], [4.9, 0]), tz: k([0, 0], [1.38, 3], [1.9, 9], [2.4, 8], [2.9, 0], [4.9, 0]), cz: k([0, 0], [1.38, 3], [1.9, 7], [2.4, 6], [2.9, 0], [4.9, 0]), hy: k([0, 0], [0.5, -6], [1.0, 26], [1.38, 32], [1.7, 14], [2.1, 10], [2.7, -14], [3.5, 0], [4.9, 0]), hx: k([0, 3], [1.38, -6], [1.9, -4], [2.9, 12], [3.5, 8], [4.9, 4]),
      by: k([0, 0], [0.9, -5], [1.38, -7], [1.7, -4.5], [2.4, -4], [2.9, -7], [3.6, -1.5], [4.9, 0]), bx: k([0, 0], [1.38, -3], [1.7, 0], [2.9, -2], [3.6, 0], [4.9, 0]),
      ax: k([0, 0], [0.95, -4], [1.38, -6], [1.8, -14], [2.5, -12], [3.1, -3], [4.9, 0]), ay: k([0, 0], [0.95, 9], [1.38, 11], [1.8, 15], [2.5, 13], [3.1, 2], [4.9, 0]), az: k([0, 0], [0.95, -13], [1.38, -16], [1.8, -3], [2.5, 6], [3.1, 1], [4.9, 0]), elR: k([0, 0], [1.4, 14], [2.4, 24], [3.1, 0], [4.9, 0]),
      ex: k([0, 0], [0.95, -6], [1.38, -8], [1.8, 15], [2.5, 16], [3.1, 4], [4.9, 0]), ey: k([0, 0], [0.95, 12], [1.38, 14], [1.8, 22], [2.5, 22], [3.1, 4], [4.9, 0]), ez: k([0, 0], [0.95, 9], [1.38, 11], [1.8, -7], [2.5, -9], [3.1, 2], [4.9, 0]),
      Lr: k([0, 0], [1.46, 0], [1.72, 112], [1.98, 112], [2.22, 300], [2.52, 300], [2.74, 360], [4.9, 360]), Ly: k([0, 0], [1.46, 0], [1.58, 5], [1.72, 0], [1.98, 0], [2.1, 5], [2.22, 0], [2.52, 0], [2.63, 4], [2.74, 0], [4.9, 0]),
      Rr: k([0, 0], [0.62, 0], [0.86, -20], [1.70, -20], [1.98, 206], [2.22, 206], [2.5, 360], [4.9, 360]), Ry: k([0, 0], [0.62, 0], [0.74, 4], [0.86, 0], [1.70, 0], [1.84, 6], [1.98, 0], [2.22, 0], [2.36, 5], [2.5, 0], [4.9, 0]),
      roda2: k([0, 0], [1.45, 0], [1.75, 420], [2.3, 420], [2.6, 0], [4.9, 0]), eye: k([0, 1], [1.2, 2.3], [2.4, 2.3], [3.2, 1.2], [4.9, 1])
    }, f: (t, P) => { const a = ease(1.05, 1.15, t) * (1 - ease(1.36, 1.42, t)); P.yaw += a * 1.3 * Math.sin(t * 52); P.cy += a * 0.7 * Math.sin(t * 46); breath(P, t, ease(3.4, 4.2, t), 2.6); }, ev: [[0.86, 'pe', 'R', 0.8], [1.42, 'corte'], [1.72, 'pe', 'L', 1], [1.97, 'golpe', 1.1, 0.07], [1.98, 'pe', 'R', 1], [2.22, 'pe', 'L', 1], [2.5, 'pe', 'R', 1.1], [2.74, 'pe', 'L', 0.9]], rastro: [1.44, 2.62], risca: [1.5, 2.6]
  },
  punho: {
    nome: 'Punho', texto: 'Para quem está à esquerda ou colado nele. A mão livre sobe aberta e desce no chão.', dur: 2.9, aviso: 0.95, lugar: 'esquerda', cam: [30, 8, 205], alvo: [34, 44, 120],
    c: {
      ex: k([0, 0], [0.4, 5], [0.75, 13], [0.9, 12], [1.0, 9], [1.7, 9], [2.3, 2], [2.9, 0]), ey: k([0, 0], [0.4, 15], [0.75, 48], [0.88, 52], [0.95, 20], [1.0, -19.5], [1.7, -19.5], [2.3, 0], [2.9, 0]), ez: k([0, 0], [0.4, -12], [0.75, -14], [0.88, -6], [0.95, 20], [1.0, 24], [1.7, 24], [2.3, 4], [2.9, 0]), ew: k([0, 0], [0.88, 0], [1.0, 1], [1.7, 1], [2.3, 0], [2.9, 0]), elL: k([0, 0], [0.75, 22], [1.0, 0], [2.9, 0]), eR: k([0, 0], [0.75, 20], [1.0, -14], [1.7, -14], [2.4, 0], [2.9, 0]),
      ty: k([0, 0], [0.4, 8], [0.8, 17], [1.0, -13], [1.7, -11], [2.5, 0], [2.9, 0]), cy: k([0, 0], [0.4, 10], [0.8, 25], [1.0, -17], [1.7, -14], [2.5, 0], [2.9, 0]), tx: k([0, 0], [0.8, -7], [1, 10], [1.12, 12], [1.7, 10.5], [2.5, 0.5], [2.9, 0]), cx: k([0, 0], [0.8, -11], [1, 9.36], [1.12, 12.48], [1.7, 10.4], [2.5, 0.52], [2.9, 0]), tz: k([0, 0], [0.8, 6], [1.0, -8], [1.7, -7], [2.5, 0], [2.9, 0]), cz: k([0, 0], [0.8, 7], [1.0, -7], [1.7, -6], [2.5, 0], [2.9, 0]),
      hy: k([0, 0], [0.4, 14], [0.8, 10], [1.0, 24], [1.7, 20], [2.5, 0], [2.9, 0]), hx: k([0, 3], [0.8, 8], [1, -16], [1.7, -17], [2.5, 2], [2.9, 4]), by: k([0, 0], [0.4, -1.5], [0.82, 1], [1.0, -8], [1.12, -10.5], [1.7, -9], [2.5, -1], [2.9, 0]), bz: k([0, 0], [0.8, -5], [1.0, 5], [1.7, 5], [2.5, 0], [2.9, 0]), bx: k([0, 0], [0.8, -2], [1.0, 3.5], [1.7, 3], [2.5, 0], [2.9, 0]), brx: k([0, 0], [0.8, -4], [1.02, 4], [1.7, 3.5], [2.5, 0], [2.9, 0]),
      aw: k([0, 0], [0.5, 0.35], [1.0, 0.75], [1.7, 0.7], [2.6, 0], [2.9, 0]), ax: k([0, 0], [1.0, -5], [1.8, -4], [2.9, 0]), ay: k([0, 0], [1.0, 3], [1.8, 2], [2.9, 0]), az: k([0, 0], [1.0, -5], [1.8, -3], [2.9, 0]),
      Lz: k([0, 0], [0.66, 0], [0.96, 10], [2.0, 10], [2.35, 0], [2.9, 0]), Ly: k([0, 0], [0.66, 0], [0.82, 7], [0.96, 0], [2.0, 0], [2.18, 4], [2.35, 0], [2.9, 0]), eye: k([0, 1], [0.8, 2.1], [1.8, 1.4], [2.9, 1])
    }, f: (t, P) => { breath(P, t, ease(1.9, 2.5, t)); }, ev: [[0.96, 'pe', 'L', 1.2], [1.0, 'punho', 1, 0.08], [2.35, 'pe', 'L', 0.6]]
  },
  dobre: {
    nome: 'Dobre', texto: 'Gira o badalo sobre a cabeça e bate no sino. O som corre pela água: pule a onda.', dur: 4.8, aviso: 2.0, lugar: 'longe', cam: [-20, 12, 270], alvo: [34, 96, 150], chega: 0.62,
    c: {
      bate: k([0, 0], [1.84, 0], [2.0, 1], [2.05, 1], [2.24, 0], [4.8, 0]), livre: k([0, 0], [2.08, 0], [2.2, 0.94], [3.3, 0.94], [3.6, 0], [4.8, 0]), pousa: k([0, 1], [0.3, 1], [0.6, 0], [3.0, 0], [3.45, 1], [4.8, 1]), yaw: k([0, -20], [0.35, -30], [0.7, -95], [0.95, -180], [1.2, -290], [1.42, -400], [1.62, -490], [1.82, -522], [2.0, -552], [2.2, -536], [2.55, -470], [3.0, -410], [3.4, -382], [4.8, -380]), pit: k([0, -40], [0.5, -40], [0.75, -8], [1.0, 30], [1.25, 36], [1.5, 32], [1.75, 30], [2.0, -4], [2.2, -10], [2.55, -34], [3.0, -44], [4.8, -40]), len: k([0, 40], [0.7, 43], [1.7, 43], [2.0, 36], [2.4, 42], [4.8, 40]),
      ax: k([0, 0], [0.7, -10], [1.0, -2], [1.3, 2], [1.6, -3], [1.84, -9], [2.0, -8], [2.5, -12], [3.2, -4], [3.9, 0], [4.8, 0]), ay: k([0, 0], [0.45, 2], [0.8, 34], [1.05, 62], [1.5, 64], [1.8, 50], [2.0, 46], [2.5, 30], [3.2, 7], [3.9, 0], [4.8, 0]), az: k([0, 0], [0.5, -6], [0.8, -8], [1.05, -8], [1.5, -8], [1.82, 3], [2.0, -3], [2.5, -5], [3.2, 0], [4.8, 0]), elR: k([0, 0], [1.1, 12], [1.9, 20], [2.6, 8], [3.4, 0], [4.8, 0]),
      tx: k([0, 0], [0.45, 6], [0.95, -3], [1.6, -3], [1.84, -6], [2, -4], [2.22, 8], [2.9, 7], [3.8, 1], [4.8, 0]), cx: k([0, 0], [0.45, 6], [0.95, -7], [1.6, -6], [1.84, -9], [2, -6], [2.24, 11], [2.9, 9], [3.8, 1], [4.8, 0]), ty: k([0, 0], [0.8, -8], [1.5, -2], [1.84, -17], [2.0, -22], [2.5, -5], [3.5, 0], [4.8, 0]), cy: k([0, 0], [0.8, -10], [1.5, -3], [1.84, -20], [2.0, -27], [2.5, -5], [3.5, 0], [4.8, 0]), cz: k([0, 0], [1.05, -7], [1.6, -6], [2.0, 4], [2.6, 0], [4.8, 0]),
      hx: k([0, 3], [0.45, 2], [1.0, -12], [1.6, -12], [2.0, 8], [2.2, 14], [2.9, 8], [3.6, 0], [4.8, 4]), hy: k([0, 0], [1.0, -8], [1.9, -14], [2.4, 0], [4.8, 0]), hz: k([0, 0], [1.0, 7], [1.9, 9], [2.3, 0], [4.8, 0]),
      by: k([0, 0], [0.45, -5], [0.95, 0.8], [1.7, 0.8], [2.0, -5], [2.14, -9], [2.9, -7], [3.8, -1], [4.8, 0]), brz: k([0, 0], [1.0, -2], [1.7, -3], [2.05, 2], [2.8, 0], [4.8, 0]), brx: k([0, 0], [1, -2], [2, -1], [2.25, 3], [2.9, 2], [3.8, 0], [4.8, 0]),
      ex: k([0, 0], [0.9, 12], [1.7, 14], [2.05, 7], [2.9, 6], [3.8, 0], [4.8, 0]), ey: k([0, 0], [0.9, 12], [1.7, 15], [2.05, 4], [2.9, 3], [3.8, 0], [4.8, 0]), ez: k([0, 0], [0.9, 2], [1.7, 5], [2.05, 12], [2.9, 9], [3.8, 0], [4.8, 0]), Lz: k([0, 0], [0.55, 0], [0.9, 9], [3.3, 9], [3.65, 0], [4.8, 0]), Ly: k([0, 0], [0.55, 0], [0.72, 6], [0.9, 0], [3.3, 0], [3.48, 4], [3.65, 0], [4.8, 0]), eye: k([0, 1], [1.0, 1.8], [1.95, 2.4], [2.05, 3.2], [3.2, 1.6], [4.8, 1])
    }, f: (t, P) => { const a = ease(0.9, 1.1, t) * (1 - ease(1.6, 1.8, t)), q = (P.yaw + 290) * rad; P.cz += a * 2.5 * Math.sin(q); P.cx += a * 2.5 * Math.cos(q); P.ax += a * 5 * Math.sin(P.yaw * rad); P.az += a * 5 * Math.cos(P.yaw * rad); breath(P, t, ease(3.4, 4.2, t)); }, ev: [[0.9, 'pe', 'L', 1], [1.05, 'corte'], [1.45, 'corte'], [2.04, 'dobre', 1.4], [2.06, 'onda'], [2.62, 'golpe', 1.0, 0.04], [3.65, 'pe', 'L', 0.6]], rastro: [0.8, 1.98]
  },
  sentada: {
    nome: 'Peso do Sino', texto: 'Para quem está atrás. Ele se encolhe e se joga de costas: a boca do sino desce.', dur: 4.6, aviso: 1.2, lugar: 'costas', cam: [128, 9, 225], alvo: [4, -62, 60],
    c: {
      brx: k([0, 0], [0.45, 9], [0.8, 12], [0.95, 2], [1.2, -33], [1.3, -31], [2.5, -31], [3.0, -14], [3.4, 6], [3.9, 0], [4.6, 0]), by: k([0, 0], [0.45, -6], [0.8, -8], [0.95, -3], [1.2, -20], [1.3, -19], [2.5, -19.5], [3.0, -12], [3.5, -3], [4.0, -1], [4.6, 0]), bz: k([0, 0], [0.8, 5], [0.95, 2], [1.2, -15], [2.5, -15], [3.0, -7], [3.5, 2], [4.0, 0], [4.6, 0]),
      tx: k([0, 0], [0.45, 7.8], [0.8, 11.05], [1, 1.3], [1.2, -8], [2.4, -5], [2.9, 9.75], [3.5, 5.85], [4.1, 0], [4.6, 0]), cx: k([0, 0], [0.45, 8.4], [0.8, 13.2], [1, 1.2], [1.2, -10], [2.4, -3], [2.9, 13.2], [3.5, 6], [4.1, 0], [4.6, 0]), hx: k([0, 3], [0.45, 10], [0.8, 14], [1.0, -4], [1.2, 24], [1.5, 16], [2.4, 18], [2.9, 0], [3.5, -4], [4.6, 4]), hy: k([0, 0], [0.4, 26], [0.8, 20], [1.1, 0], [1.6, 0], [2.0, 12], [2.4, -8], [3.0, 0], [4.6, 0]), cy: k([0, 0], [0.4, 9], [0.8, 4], [1.1, 0], [4.6, 0]),
      aw: k([0, 0], [0.5, 0.2], [0.95, 0.5], [1.2, 0.72], [2.6, 0.72], [3.6, 0.2], [4.3, 0], [4.6, 0]), ax: k([0, 0], [0.8, -3], [1.2, -7], [2.6, -5], [4.0, 0], [4.6, 0]), ay: k([0, 0], [0.8, 2], [1.05, 20], [1.2, 15], [1.5, 6], [2.6, 4], [3.6, 2], [4.6, 0]), az: k([0, 0], [0.8, -5], [1.05, 8], [1.2, 5], [2.6, 2], [4.0, 0], [4.6, 0]),
      ex: k([0, 0], [0.8, 3], [1.05, 14], [1.3, 12], [2.3, 9], [2.6, 8], [3.1, 6], [3.8, 0], [4.6, 0]), ey: k([0, 0], [0.8, 4], [1.05, 26], [1.3, 14], [2.1, -15], [2.9, -18], [3.3, -8], [3.8, 0], [4.6, 0]), ez: k([0, 0], [0.8, -12], [1.05, 14], [1.3, 6], [2.1, -24], [2.9, -22], [3.3, -8], [3.8, 0], [4.6, 0]), ew: k([0, 0], [1.3, 0], [2.0, 1], [2.9, 1], [3.5, 0], [4.6, 0]), elL: k([0, 0], [1.4, 0], [2.1, 26], [2.9, 26], [3.5, 0], [4.6, 0]),
      Lp: k([0, 0], [1.05, 0], [1.2, -14], [1.5, -8], [2.5, -4], [2.9, 0], [4.6, 0]), Rp: k([0, 0], [1.05, 0], [1.22, -16], [1.5, -8], [2.5, -4], [2.9, 0], [4.6, 0]), Lz: k([0, 0], [0.95, 0], [1.15, 5], [3.3, 5], [3.65, 0], [4.6, 0]), Ly: k([0, 0], [0.95, 0], [1.05, 3], [1.15, 0], [3.3, 0], [3.48, 4], [3.65, 0], [4.6, 0]),
      roda2: k([0, 0], [0.9, 0], [1.05, 260], [1.2, 0], [4.6, 0]), eye: k([0, 1], [0.7, 2], [1.3, 2], [2.4, 1.1], [4.6, 1])
    }, f: (t, P) => { breath(P, t, ease(1.5, 1.8, t) * (1 - ease(2.3, 2.5, t)) * 1.3, 1.4); breath(P, t, ease(3.7, 4.3, t)); }, ev: [[0.9, 'corte'], [1.2, 'baque', 1.35, 0.12], [2.1, 'mao', 'L'], [3.65, 'pe', 'L', 0.7]]
  },
  quebra: {
    nome: 'Guarda quebrada', texto: 'O peso do sino vence: ele cai de joelhos e a cabeça fica ao alcance.', dur: 7.6, aberto: [1.45, 5.3], cam: [26, 5, 200],
    c: {
      tx: k([0, 0], [0.12, -11], [0.5, -6], [0.95, 2.42], [1.3, 5.14], [1.5, 4.54], [3.2, 4.84], [3.7, 2.12], [4.05, 5.14], [5.2, 4.54], [5.9, 9], [6.6, 2], [7.6, 0]), cx: k([0, 0], [0.12, -18], [0.5, -9], [0.95, 2.16], [1.3, 5.76], [1.5, 4.8], [3.2, 5.28], [3.7, 1.68], [4.05, 6], [5.2, 5.04], [5.9, 9], [6.5, -5], [7.6, 0]), cy: k([0, 0], [0.14, 20], [0.5, 8], [0.9, -8], [1.4, 5], [5.2, 5], [6.2, 0], [7.6, 0]), cz: k([0, 0], [0.14, -9], [0.5, 8], [0.9, -5], [1.4, 4], [5.2, 4], [6.2, 0], [7.6, 0]), tz: k([0, 0], [0.16, -6], [0.55, 7], [0.95, -4], [1.4, 3], [5.2, 3], [6.2, 0], [7.6, 0]),
      hx: k([0, 3], [0.1, -10], [0.24, -24], [0.6, -6], [1.1, -4], [1.35, -2], [1.6, -12], [3.2, -10], [3.7, -20], [4.1, -2], [5.2, -10], [5.9, -14], [6.5, -16], [7.6, 4]), hy: k([0, 0], [0.2, -18], [0.6, 14], [1.1, 0], [1.6, -7], [3.2, -7], [3.7, 4], [4.2, 7], [5.3, 4], [6.2, 0], [7.6, 0]), hz: k([0, 0], [0.2, -10], [0.6, 10], [1.4, -6], [5.2, -6], [6.2, 0], [7.6, 0]),
      by: k([0, 0], [0.16, -1], [0.5, -4], [0.85, -7], [1.05, -14], [1.25, -18], [1.38, -16.8], [1.55, -17.6], [3.2, -17.6], [3.65, -13.5], [4.0, -18], [5.2, -17.6], [5.6, -12], [6.1, -5], [6.7, -1], [7.6, 0]), bz: k([0, 0], [0.16, -6], [0.5, -8], [0.9, -3], [1.3, 4], [5.2, 4], [6.0, 1], [7.0, 0], [7.6, 0]), brz: k([0, 0], [0.16, -5], [0.5, 6], [0.9, -5], [1.3, 2], [5.2, 2], [6.2, 0], [7.6, 0]), brx: k([0, 0], [0.14, -7], [0.5, -4], [1, 3], [1.3, 5.4], [5.2, 5.4], [6, 2.4], [6.7, 0], [7.6, 0]), bx: k([0, 0], [0.2, -3], [0.55, 4], [1.0, -2], [1.4, 0], [7.6, 0]),
      Lz: k([0, 0], [0.22, 0], [0.5, -12], [0.78, -12], [1.05, -21], [5.35, -21], [5.7, 4], [6.6, 4], [6.9, 0], [7.6, 0]), Ly: k([0, 0], [0.22, 0], [0.36, 5], [0.5, 0], [0.78, 0], [0.9, 4], [1.05, 2.4], [5.35, 2.4], [5.52, 7], [5.7, 0], [6.6, 0], [6.75, 3], [6.9, 0], [7.6, 0]), Lp: k([0, 0], [0.78, 0], [1.05, 72], [5.35, 72], [5.7, 0], [7.6, 0]),
      Rz: k([0, 0], [0.9, 0], [1.25, -13], [5.75, -13], [6.1, 0], [7.6, 0]), Ry: k([0, 0], [0.9, 0], [1.08, 4], [1.25, 2.4], [5.75, 2.4], [5.92, 7], [6.1, 0], [7.6, 0]), Rp: k([0, 0], [0.9, 0], [1.25, 72], [5.75, 72], [6.1, 0], [7.6, 0]),
      ew: k([0, 0], [0.8, 0], [1.3, 1], [5.4, 1], [6.0, 0], [7.6, 0]), ex: k([0, 0], [0.16, 14], [0.5, 10], [0.9, 8], [1.3, 2], [5.4, 2], [6.0, 2], [7.0, 0], [7.6, 0]), ey: k([0, 0], [0.16, 20], [0.5, 9], [0.9, 12], [1.3, -18.5], [3.3, -18.5], [5.4, -18.5], [6.0, 2], [7.0, 0], [7.6, 0]), ez: k([0, 0], [0.16, -4], [0.5, 9], [0.9, 16], [1.3, 21], [5.4, 21], [6.0, 4], [7.0, 0], [7.6, 0]), eR: k([0, 0], [1.3, -18], [5.4, -18], [6.1, 0], [7.6, 0]),
      aw: k([0, 0], [0.9, 0.4], [1.3, 0.85], [5.4, 0.85], [6.3, 0], [7.6, 0]), ax: k([0, 0], [0.16, -9], [0.6, -6], [1.3, -4], [5.4, -4], [6.3, 0], [7.6, 0]), ay: k([0, 0], [0.16, 15], [0.6, 7], [1.3, -13], [5.4, -13], [6.3, 1], [7.6, 0]), az: k([0, 0], [0.16, -8], [0.6, 2], [1.3, 6], [5.4, 6], [6.3, 0], [7.6, 0]),
      eye: k([0, 1], [0.1, 2], [0.6, 0.9], [1.3, 0.35], [3.2, 0.35], [3.7, 1.1], [4.1, 0.3], [5.2, 0.4], [6.3, 2.4], [7.6, 1])
    }, f: (t, P) => { const a = ease(1.55, 1.9, t) * (1 - ease(3.1, 3.3, t)) + ease(4.2, 4.5, t) * (1 - ease(5.0, 5.3, t)); breath(P, t, a * 1.5, 1.25); const q = ease(3.35, 3.5, t) * (1 - ease(3.75, 3.95, t)); P.cx += q * 1.1 * Math.sin(t * 47); P.by += q * 0.4 * Math.sin(t * 41); breath(P, t, ease(6.5, 7.2, t)); }, ev: [[0.02, 'golpe', 1.2, 0.13], [0.5, 'pe', 'L', 0.9], [1.05, 'joelho', 'L', 1], [1.25, 'joelho', 'R', 1.5], [1.3, 'mao', 'L'], [4.02, 'joelho', 'L', 0.9], [5.7, 'pe', 'L', 1.1], [6.1, 'pe', 'R', 0.9]]
  },
  queda: {
    nome: 'Silêncio', texto: 'O fim. O sino se solta. Livre do peso, ele endireita as costas, e a água o leva. O sino fica.', dur: 11, cam: [28, 6, 235],
    c: {
      tx: k([0, 0], [0.12, -11], [0.6, -4], [1.2, 4.24], [1.5, 3.63], [2.2, 4.54], [2.6, 2.42], [3.3, 0.61], [4.6, -7], [6, -9], [11, -9]), cx: k([0, 0], [0.12, -18], [0.6, -5], [1.2, 4.8], [1.5, 4.08], [2.2, 5.04], [2.6, 1.92], [3.3, 0], [4.6, -14], [6, -17], [11, -17]), cy: k([0, 0], [0.14, 20], [0.6, -7], [1.3, 4], [2.4, 4], [3.6, 0], [11, 0]), cz: k([0, 0], [0.14, -9], [0.6, 7], [1.3, 3], [2.5, -3], [3.6, 0], [11, 0]),
      hx: k([0, 3], [0.14, -22], [0.7, -4], [1.3, -2], [1.6, -10], [2.3, -7], [2.7, -10], [3.5, -4], [4.8, -10], [6.2, -20], [11, -22]), hy: k([0, 0], [0.2, -16], [0.7, 10], [1.4, 0], [2.65, 24], [3.3, 20], [4.4, 0], [11, 0]), hz: k([0, 0], [0.2, -10], [0.7, 8], [1.5, -5], [2.6, 5], [3.8, 0], [11, 0]),
      by: k([0, 0], [0.16, -1], [0.6, -5], [1.0, -13], [1.25, -18], [1.38, -16.8], [1.55, -17.6], [2.4, -17.8], [2.62, -15.6], [3.2, -17], [4.8, -16], [11, -16]), bz: k([0, 0], [0.16, -6], [0.6, -4], [1.3, 3], [2.4, 3], [2.62, 7], [3.3, 3], [11, 2]), brx: k([0, 0], [0.14, -7], [0.6, -1], [1.3, 5.4], [2.4, 5.4], [2.64, 7.8], [3.4, 3], [4.8, 0], [11, 0]), brz: k([0, 0], [0.16, -5], [0.6, 4], [1.3, 2], [2.4, 2], [3.2, 0], [11, 0]),
      Lz: k([0, 0], [0.7, 0], [1.05, -17], [11, -17]), Ly: k([0, 0], [0.7, 0], [0.88, 4], [1.05, 2.4], [11, 2.4]), Lp: k([0, 0], [0.7, 0], [1.05, 72], [11, 72]), Rz: k([0, 0], [0.9, 0], [1.25, -10], [11, -10]), Ry: k([0, 0], [0.9, 0], [1.08, 4], [1.25, 2.4], [11, 2.4]), Rp: k([0, 0], [0.9, 0], [1.25, 72], [11, 72]),
      ew: k([0, 0], [0.8, 0], [1.3, 1], [2.9, 1], [3.9, 0], [11, 0]), ex: k([0, 0], [0.16, 14], [0.9, 8], [1.3, 2], [2.9, 2], [3.9, -6], [5.2, -9], [11, -9]), ey: k([0, 0], [0.16, 20], [0.9, 12], [1.3, -18.5], [2.9, -18.5], [3.9, 6], [5.2, 9], [11, 8]), ez: k([0, 0], [0.16, -4], [0.9, 16], [1.3, 21], [2.9, 21], [3.9, 13], [5.2, 12], [11, 12]), eR: k([0, 0], [1.3, -18], [2.9, -18], [4.2, -36], [11, -36]),
      aw: k([0, 0], [0.9, 0.4], [1.3, 0.85], [2.9, 0.85], [4.2, 0.6], [11, 0.6]), ax: k([0, 0], [0.16, -9], [0.7, -6], [1.3, -4], [4.2, -4], [11, -4]), ay: k([0, 0], [0.16, 15], [0.7, 7], [1.3, -13], [3.0, -13], [4.4, -12], [11, -12]), az: k([0, 0], [0.16, -8], [0.7, 2], [1.3, 6], [4.2, 2], [11, 2]),
      solta: k([0, 0], [2.36, 0], [2.52, 1], [11, 1]), sx: k([0, 0], [11, 0]), sz: k([0, -48], [2.4, -48], [2.9, -66], [3.3, -67], [11, -67]), sy: k([0, 40], [2.36, 40], [2.55, 33], [2.72, 19], [2.86, -2], [2.94, 1.2], [3.04, -2], [11, -2]), st: k([0, 34], [2.36, 34], [2.6, 26], [2.86, 9], [3.12, -11], [3.5, 8], [3.9, -5], [4.3, 3], [4.7, -1.5], [5.1, 0], [11, 0]), sg: k([0, 0], [2.5, 0], [3.6, 9], [11, 9]),
      eye: k([0, 1], [0.1, 2], [0.8, 0.9], [1.4, 0.4], [2.7, 0.5], [3.4, 1.5], [5.0, 1.7], [6.6, 0.5], [7.4, 0], [11, 0]), some: k([0, 0], [6.4, 0], [10.2, 1], [11, 1])
    }, f: (t, P) => { breath(P, t, ease(1.5, 1.7, t) * (1 - ease(2.1, 2.3, t)) * 1.5, 1.2); breath(P, t, ease(4.4, 5.2, t) * 0.8, 3.6); }, ev: [[0.02, 'golpe', 1.2, 0.13], [1.05, 'joelho', 'L', 1], [1.25, 'joelho', 'R', 1.5], [1.3, 'mao', 'L'], [2.4, 'solta'], [2.86, 'sino', 1.3], [3.3, 'dobre2', 0.5], [3.9, 'dobre2', 0.25], [6.6, 'some']]
  }
};
// The way of his hand, blow by blow, found by sineiro_mao.js: what it adds to the movement so that weight and chain take the tongue where it must fall.
const MAO = { // where the hand goes so that the tongue, left to its weight, arrives where the blow needs it: found by search (sineiro_mao.js)
  desafio: [[[0.5,0],[0.846,-10.2],[1.192,-14.3],[1.538,1.3],[1.885,25.7],[2.231,0.7],[2.577,-12.9],[2.923,-5.9],[3.269,-21.8],[3.615,2.7],[3.962,5.8],[4.308,9.5],[4.654,-10.3],[5,0]],[[0.5,0],[0.846,13.9],[1.192,24.2],[1.538,18.6],[1.885,8.1],[2.231,11],[2.577,-4.9],[2.923,-16.8],[3.269,6.7],[3.615,25.5],[3.962,22],[4.308,19.2],[4.654,14.1],[5,0]],[[0.5,0],[0.846,1.8],[1.192,9.2],[1.538,-10.9],[1.885,-7.3],[2.231,9],[2.577,2.7],[2.923,-8.1],[3.269,-2.4],[3.615,11.9],[3.962,4.7],[4.308,-11.2],[4.654,-10.3],[5,0]]],
  martelo: [[[0.15,0],[0.482,9.2],[0.814,4.5],[1.145,-14.3],[1.477,-11.6],[1.809,-13.6],[2.141,-34.4],[2.473,-26.4],[2.805,-7.1],[3.136,-9.2],[3.468,-2.2],[3.8,0]],[[0.15,0],[0.482,-21.8],[0.814,19.4],[1.145,35.3],[1.477,-9.8],[1.809,17],[2.141,13.5],[2.473,10.1],[2.805,29.1],[3.136,15.9],[3.468,9.1],[3.8,0]],[[0.15,0],[0.482,17.5],[0.814,-22.7],[1.145,31.9],[1.477,11],[1.809,-0.7],[2.141,14.5],[2.473,25.5],[2.805,27.1],[3.136,10.9],[3.468,-16.3],[3.8,0]]],
  giro: [[[0.15,0],[0.585,-15.1],[1.02,-26.8],[1.455,-34.1],[1.89,-13.4],[2.325,-8],[2.76,-3.8],[3.195,2.6],[3.63,-13.3],[4.065,-13.3],[4.5,0]],[[0.15,0],[0.585,8.1],[1.02,8.7],[1.455,14.9],[1.89,-1.7],[2.325,2.9],[2.76,12.3],[3.195,10.3],[3.63,11],[4.065,5.1],[4.5,0]],[[0.15,0],[0.585,17.1],[1.02,18],[1.455,1.9],[1.89,-1.9],[2.325,-6],[2.76,4.4],[3.195,8.9],[3.63,-8.4],[4.065,-12.8],[4.5,0]]],
  dobre: [[[0.1,0],[0.446,-9.2],[0.792,-2.1],[1.138,13.7],[1.485,-5.1],[1.831,-1],[2.177,-7.3],[2.523,-14.3],[2.869,-8.2],[3.215,-8.6],[3.562,-0.9],[3.908,1.3],[4.254,-0.2],[4.6,0]],[[0.1,0],[0.446,15.4],[0.792,10.6],[1.138,-1.7],[1.485,1.6],[1.831,-4.6],[2.177,1.2],[2.523,-4.9],[2.869,-8],[3.215,-0.1],[3.562,5.9],[3.908,6.8],[4.254,7.4],[4.6,0]],[[0.1,0],[0.446,12.8],[0.792,-15.9],[1.138,1.4],[1.485,11.6],[1.831,-21.8],[2.177,2.1],[2.523,12.4],[2.869,9.8],[3.215,18.5],[3.562,18.6],[3.908,8.6],[4.254,-9.9],[4.6,0]]],
  arrasto: [[[0.15,0],[0.477,-13.1],[0.804,-1.5],[1.131,9.6],[1.458,-14.7],[1.785,-11.6],[2.112,-27.7],[2.438,-15.5],[2.765,-6.1],[3.092,-5.2],[3.419,8.3],[3.746,2.2],[4.073,-3.4],[4.4,0]],[[0.15,0],[0.477,-1.9],[0.804,14.4],[1.131,38.4],[1.458,-10],[1.785,-1.7],[2.112,7.9],[2.438,13.6],[2.765,10],[3.092,11.9],[3.419,-0.2],[3.746,19.5],[4.073,5.9],[4.4,0]],[[0.15,0],[0.477,15.1],[0.804,-23.8],[1.131,0.9],[1.458,15.7],[1.785,-21.1],[2.112,0.1],[2.438,6],[2.765,1.3],[3.092,13.1],[3.419,15.7],[3.746,27],[4.073,12.8],[4.4,0]]],
  cheia: [[[2.5,0],[2.9,-21.2],[3.3,10.9],[3.7,12.5],[4.1,7.3],[4.5,19],[4.9,11.4],[5.3,3.7],[5.7,-5.4],[6.1,-14.1],[6.5,7],[6.9,0]],[[2.5,0],[2.9,-0.8],[3.3,-19.6],[3.7,7.7],[4.1,12.2],[4.5,12.9],[4.9,17.3],[5.3,9.4],[5.7,10.2],[6.1,6.1],[6.5,7.1],[6.9,0]],[[2.5,0],[2.9,-15.6],[3.3,-29.9],[3.7,9],[4.1,-15.4],[4.5,7.4],[4.9,14.2],[5.3,-3.1],[5.7,-25.4],[6.1,-10.4],[6.5,-4.6],[6.9,0]]],
  carrilhao: [[[0.1,0],[0.4,-19.4],[0.7,-7.4],[1,27.4],[1.3,-3],[1.6,-8.7],[1.9,11.8],[2.2,-8.1],[2.5,1.7],[2.8,20.9],[3.1,7.8],[3.4,12.7],[3.7,-3.9],[4,-7.3],[4.3,10.9],[4.6,5.5],[4.9,14.3],[5.2,-6.5],[5.5,-0.3],[5.8,-2.9],[6.1,-13.2],[6.4,-15.4],[6.7,-23],[7,-2.9],[7.3,19.5],[7.6,0],[7.9,0.7],[8.2,0]],[[0.1,0],[0.4,16.9],[0.7,10.6],[1,0.2],[1.3,-7.7],[1.6,2.6],[1.9,-7.3],[2.2,7.9],[2.5,13.6],[2.8,-0.4],[3.1,2.1],[3.4,-7.4],[3.7,17.2],[4,5.8],[4.3,9.8],[4.6,-7],[4.9,-17.5],[5.2,7.2],[5.5,0.8],[5.8,10.5],[6.1,1.8],[6.4,-12.8],[6.7,-3.8],[7,-8.7],[7.3,22.7],[7.6,3.7],[7.9,4.8],[8.2,0]],[[0.1,0],[0.4,23.8],[0.7,-0.8],[1,-2.2],[1.3,8.9],[1.6,7.4],[1.9,-18.8],[2.2,-6.2],[2.5,-32.5],[2.8,2],[3.1,17.4],[3.4,-21.1],[3.7,-18],[4,15.7],[4.3,-14.9],[4.6,-13.4],[4.9,-3.8],[5.2,11.6],[5.5,-21.4],[5.8,6.9],[6.1,9.1],[6.4,9.6],[6.7,16.2],[7,8],[7.3,11.1],[7.6,7.7],[7.9,11.7],[8.2,0]]]
};
const TURNS = ['yaw', 'bry', 'Lr', 'Rr', 'pit', 'gd'];
function pose(name, t) { const c = CLIPS[name], P = { ...REST }; for (const q in c.c) P[q] = curve(c.c[q], t); if (c.f) c.f(t, P); P.chao = c.chao || 0; if (MAO[name]) for (let i = 0; i < 3; i++) P['m' + 'xyz'[i]] = curve(MAO[name][i], t); return P; }
function crossfade(a, b, w) { // turns go the short way round
  if (w <= 0) return a; if (w >= 1) return b; const o = {};
  for (const q of new Set([...Object.keys(a), ...Object.keys(b)])) { let x = a[q] === undefined ? REST[q] || 0 : a[q]; const y = b[q] === undefined ? REST[q] || 0 : b[q]; if (TURNS.includes(q)) x = y + ((x - y + 540) % 360 + 360) % 360 - 180; o[q] = x + (y - x) * w; }
  return o;
}

// ------------------------------------------------------------------------------------------------ the second half of the fight
// A longer movement made of stretches of the ones he already has: [when it begins, movement, from which instant, pace, seconds of passage].
// Between two stretches a foot that has to change place is lifted, it does not slide.
function pisa(A, Q, w) { const o = crossfade(A, Q, w), v = (P, q) => P[q] || 0; if (w > 0 && w < 1) for (const l of ['L', 'R']) { const d = Math.hypot(v(A, l + 'x') - v(Q, l + 'x'), v(A, l + 'z') - v(Q, l + 'z')), s = 4 * w * (1 - w) * clamp(d / 5, 0, 1); if (d > 0.4) { o[l + 'y'] = v(o, l + 'y') + 5 * s; o[l + 'p'] = v(o, l + 'p') + 16 * s; } } return o; }
function emenda(t, L) {
  let A = null;
  for (let i = 0; i < L.length && (!i || t >= L[i][0]); i++) { const [at, nome, de, passo, troca] = L[i], ate = i + 1 < L.length ? L[i + 1][0] + (L[i + 1][4] || 0.2) : 1e9; let Q = pose(nome, clamp(de + (Math.min(t, ate) - at) * passo, 0, CLIPS[nome].dur)); A = A ? pisa(A, Q, ease(0, troca || 0.2, t - at)) : Q; }
  return A;
}
const salta = (t, a, b) => t <= a || t >= b ? 0 : 4 * (t - a) * (b - t) / ((b - a) * (b - a));                                 // 0..1..0, as things fall

const CHEIA = [[0, 'quebra', 0.45, 1], [0.95, 'quebra', 1.4, 0.3], [2.2, 'desafio', 0.55, 1, 0.7]];
const CARRILHAO = [[0, 'dobre', 0, 1], [2.3, 'dobre', 0.6, 1, 0.35], [4.0, 'dobre', 0.35, 1, 0.4], [5.9, 'dobre', 2.25, 1, 0.25]];   // each toll has the whole turn of the tongue: no arm rings it again in less
const ARRASTO = [[0, 'martelo', 0, 1], [1.72, 'martelo', 1.72, 0.45], [2.05, 'punho', 0.3, 1, 0.45]];
const AFOGADOS = [[0, 'punho', 0, 1], [1.06, 'punho', 1.06, 0.06], [3.35, 'punho', 1.22, 1]];
Object.assign(CLIPS, {
  cheia: {
    nome: 'A cheia', texto: 'Ele cai de joelhos, e a água sobe para buscá-lo. Quando levanta, ela vem junto.', dur: 7.25, cam: [-26, 6, 225], fase: 1, c: {},
    f: (t, P) => { Object.assign(P, emenda(t, CHEIA)); const a = ease(1.0, 1.3, t) * (1 - ease(2.0, 2.3, t)), b = ease(4.15, 4.35, t) * (1 - ease(4.9, 5.2, t)); P.cx = (P.cx || 0) + a * 1.2 * Math.sin(t * 47); P.by = (P.by || 0) + a * 0.4 * Math.sin(t * 41); P.hx = (P.hx || 0) + b * 2 * Math.sin(t * 41); P.eye = Math.max(P.eye || 0, 2.2 * ease(1.6, 2.4, t)); },
    ev: [[0.6, 'joelho', 'L', 1], [0.8, 'joelho', 'R', 1.5], [0.86, 'mao', 'L'], [1.5, 'puxa'], [3.05, 'pe', 'L', 1], [3.83, 'dobre', 1.4], [3.85, 'onda'], [5.9, 'pe', 'L', 0.6]]
  },
  carrilhao: {
    nome: 'Carrilhão', texto: 'Três toques, e nenhum no tempo do outro. Três ondas para pular.', dur: 8.4, aviso: 2.0, lugar: 'longe', cam: [-20, 13, 280], alvo: [34, 96, 150], chega: 0.62, fase: 2, c: {},
    f: (t, P) => { Object.assign(P, emenda(t, CARRILHAO)); P.eye = Math.max(1.8, P.eye || 0); },
    ev: [[0.9, 'pe', 'L', 1], [1.05, 'corte'], [1.45, 'corte'], [2.09, 'dobre', 1.3], [2.11, 'onda'], [2.6, 'pe', 'L', 1], [2.75, 'corte'], [3.15, 'corte'], [3.59, 'dobre', 1.2], [3.61, 'onda'], [4.55, 'pe', 'L', 1], [4.7, 'corte'], [5.1, 'corte'], [5.71, 'dobre', 1.5], [5.73, 'onda'], [7.3, 'pe', 'L', 0.6]], rastro: [0.8, 5.65]
  },
  arrasto: {
    nome: 'Arrasto', texto: 'O badalo prende quem acerta e volta para ele. A outra mão já está no alto.', dur: 4.6, aviso: 1.5, lugar: 'frente', cam: [-38, 9, 235], alvo: [34, 50, 120], fase: 2, c: {},
    f: (t, P) => { Object.assign(P, emenda(t, ARRASTO)); P.eye = Math.max(1.8, P.eye || 0); },
    ev: [[1.28, 'corte'], [1.5, 'pe', 'L', 1.5], [1.56, 'pancada', 1], [2.71, 'pe', 'L', 1.2], [2.75, 'punho', 1.25, 0.1], [4.1, 'pe', 'L', 0.6]], rastro: [1.16, 1.60]
  },
  afogados: {
    nome: 'Os que ficaram', texto: 'A mão entra na água e chama. Onde você pisa, a água borbulha antes de subir. Não pare.', dur: 5.0, aviso: 1.0, lugar: 'em volta', cam: [-64, 20, 300], alvo: [60, 104, 150], chega: 0.5, olha: 62, fase: 2, c: {},
    f: (t, P) => { Object.assign(P, emenda(t, AFOGADOS)); const a = ease(1.1, 1.4, t) * (1 - ease(3.1, 3.35, t)); P.cx = (P.cx || 0) + a * (0.9 * Math.sin(t * 44) + 2.5 * Math.sin(t * 5.7)); P.hx = (P.hx || 0) + a * 1.4 * Math.sin(t * 38); P.eye = Math.max(1.8 + a, P.eye || 0); },
    ev: [[0.96, 'pe', 'L', 1.2], [1.0, 'punho', 0, 0.08], [1.1, 'marca', 0], [1.65, 'marca', 1], [1.9, 'jorro', 0], [2.2, 'marca', 2], [2.45, 'jorro', 1], [2.75, 'marca', 3], [3.0, 'jorro', 2], [3.02, 'golpe', 1, 0.05], [3.55, 'jorro', 3], [4.45, 'pe', 'L', 0.6]]
  }
});

// ------------------------------------------------------------------------------------------------ what keeps them from walking around him
// Short ones, with the free hand, a foot and a shoulder, and the one that crosses the whole field: he throws himself into the air, turns, and lands on the bell.
const chega = (P, z, L, R) => { P.z = z; P.Lz = L - z; P.Rz = R - z; };                // he goes forward over feet that stay where they stepped: L and R are places on the ground
const degrau = (t, a, b, h) => t <= a || t >= b ? 0 : h * Math.sin(Math.PI * Math.pow((t - a) / (b - a), 0.8));
Object.assign(CLIPS, {
  corrida: {
    nome: 'Corrida', texto: 'Ele se deixa cair para a frente e não para mais de cair. O sino vem batendo atrás.', dur: CORRE.T * 4, loop: true, chao: CORRE.L / (CORRE.duty * CORRE.T), cam: [-40, 7, 215],
    c: { gx: k([0, -38]), gz: k([0, -30]), gd: k([0, 190]), ax: k([0, -4]), ay: k([0, 5]), az: k([0, -20]), elR: k([0, 10]), eye: k([0, 1.5]) },
    f: (t, P) => { const ph = t / CORRE.T; walk(P, ph, 1, CORRE); P.tx += 6; P.cx += 7; P.hx -= 11; P.by -= 2.5; P.bz = 3; P.ey += 6; P.ez += 5; P.gd += 5 * wave(ph, 0.2); P.az += 3 * wave(ph, 0.1); },
    ev: [0, 1, 2, 3].flatMap(i => [[CORRE.T * i + 0.02, 'pe', 'L', 3.0], [CORRE.T * (i + 0.5) + 0.02, 'pe', 'R', 3.0]]), arrasta: true
  },
  tapa: {
    nome: 'Mão aberta', texto: 'Para quem fica na frente batendo. A mão livre varre de um lado ao outro, quase sem aviso.', dur: 1.9, aviso: 0.36, lugar: 'frente', cam: [26, 8, 205], alvo: [10, 46, 130],
    c: {
      ex: k([0, 0], [0.20, 16], [0.25, 16], [0.36, 5], [0.47, -22], [0.58, -33], [0.72, -33], [1.4, -6], [1.9, 0]), ey: k([0, 0], [0.22, 20], [0.27, 20], [0.37, 15], [0.47, 15], [0.58, 20], [0.72, 21], [1.4, 4], [1.9, 0]), ez: k([0, 0], [0.20, -10], [0.25, -8], [0.36, 20], [0.47, 28], [0.58, 20], [0.72, 17], [1.4, 4], [1.9, 0]),
      elL: k([0, 0], [0.24, 24], [0.5, 24], [0.7, 24], [1.5, 0], [1.9, 0]), eR: k([0, 0], [0.24, 14], [0.4, -20], [0.7, -26], [1.5, 0], [1.9, 0]),
      ty: k([0, 0], [0.24, 12], [0.42, -8], [0.6, -14], [0.75, -13], [1.5, 0], [1.9, 0]), cy: k([0, 0], [0.24, 17], [0.42, -10], [0.6, -20], [0.75, -18], [1.5, 0], [1.9, 0]), tx: k([0, 0], [0.24, -3], [0.44, 7], [0.75, 6], [1.5, 0], [1.9, 0]), cx: k([0, 0], [0.24, -5], [0.44, 7], [0.75, 6], [1.5, 0], [1.9, 0]), cz: k([0, 0], [0.24, 4], [0.5, -5], [1.5, 0], [1.9, 0]),
      hy: k([0, 0], [0.24, -12], [0.45, 10], [0.75, 14], [1.5, 0], [1.9, 0]), hx: k([0, 3], [0.24, 5], [0.45, -10], [0.8, -9], [1.5, 2], [1.9, 4]),
      by: k([0, 0], [0.24, -3], [0.4, -4], [0.52, -6.5], [0.8, -5], [1.5, 0], [1.9, 0]), bz: k([0, 0], [0.24, -4], [0.44, 5], [0.8, 5], [1.5, 0], [1.9, 0]), bx: k([0, 0], [0.24, 2.5], [0.5, -2], [1.5, 0], [1.9, 0]), bry: k([0, 0], [0.24, 7], [0.5, -8], [0.8, -7], [1.5, 0], [1.9, 0]),
      Lz: k([0, 0], [0.14, 0], [0.36, 10], [1.1, 10], [1.4, 0], [1.9, 0]), Ly: k([0, 0], [0.14, 0], [0.25, 5], [0.36, 0], [1.1, 0], [1.25, 4], [1.4, 0], [1.9, 0]),
      ax: k([0, 0], [0.3, -3], [0.6, -5], [1.5, 0], [1.9, 0]), az: k([0, 0], [0.3, -4], [0.6, -6], [1.5, 0], [1.9, 0]), ay: k([0, 0], [0.5, 3], [1.5, 0], [1.9, 0]), eye: k([0, 1], [0.24, 2.2], [0.8, 1.5], [1.9, 1])
    }, f: (t, P) => { breath(P, t, ease(1.2, 1.7, t)); }, ev: [[0.28, 'corte'], [0.36, 'pe', 'L', 1.1], [0.42, 'golpe', 0.8, 0.05], [1.4, 'pe', 'L', 0.5]]
  },
  pisao: {
    nome: 'Pisão', texto: 'Para quem anda colado nele, de qualquer lado. Um pé sobe, e a água inteira pula.', dur: 1.7, aviso: 0.42, lugar: 'colado', cam: [-30, 8, 205], alvo: [-30, 20, 110],
    c: {
      Ry: k([0, 0], [0.22, 21], [0.31, 23], [0.42, 0], [1.7, 0]), Rz: k([0, 0], [0.22, 11], [0.31, 12], [0.42, 6], [1.0, 6], [1.3, 0], [1.7, 0]), Rp: k([0, 0], [0.22, 8], [0.31, -10], [0.42, 0], [1.7, 0]),
      bx: k([0, 0], [0.24, 7.5], [0.31, 7], [0.44, -2], [0.9, -1], [1.4, 0], [1.7, 0]), brz: k([0, 0], [0.24, 6], [0.31, 6], [0.44, -3], [0.9, -1], [1.4, 0], [1.7, 0]), by: k([0, 0], [0.12, -2], [0.28, 1.2], [0.42, -8], [0.5, -10], [0.68, -7], [0.95, -7.5], [1.4, -1], [1.7, 0]),
      tx: k([0, 0], [0.28, -5], [0.44, 9], [0.52, 11], [0.95, 8], [1.45, 0], [1.7, 0]), cx: k([0, 0], [0.28, -8], [0.44, 7], [0.54, 11], [0.95, 8], [1.45, 0], [1.7, 0]), cz: k([0, 0], [0.28, -6], [0.48, 4], [1.3, 0], [1.7, 0]), hx: k([0, 3], [0.28, 8], [0.42, -2], [0.56, 12], [0.8, -6], [1.4, 2], [1.7, 4]),
      ex: k([0, 0], [0.28, 11], [0.46, 7], [1.3, 0], [1.7, 0]), ey: k([0, 0], [0.28, 15], [0.46, -2], [0.56, -4], [0.95, -2], [1.4, 0], [1.7, 0]), ez: k([0, 0], [0.28, -4], [0.46, 5], [1.4, 0], [1.7, 0]),
      ax: k([0, 0], [0.28, -6], [0.5, -5], [1.4, 0], [1.7, 0]), ay: k([0, 0], [0.28, 8], [0.48, -2], [1.4, 0], [1.7, 0]), elR: k([0, 0], [0.28, 12], [0.6, 4], [1.4, 0], [1.7, 0]), eye: k([0, 1], [0.28, 2.2], [0.8, 1.4], [1.7, 1])
    }, f: (t, P) => { if (t > 1.0 && t < 1.3) P.Ry = Math.max(P.Ry || 0, degrau(t, 1.0, 1.3, 4)); breath(P, t, ease(1.1, 1.6, t)); }, ev: [[0.42, 'pe', 'R', 1.9], [0.43, 'pisa', 1, 0.06], [1.3, 'pe', 'R', 0.5]]
  },
  ombro: {
    nome: 'Ombrada', texto: 'Para quem bate e recua. Ele deixa o peso ir, e o ombro chega antes dos pés.', dur: 2.3, aviso: 0.40, lugar: 'recuando', cam: [48, 8, 225], alvo: [6, 84, 180],
    c: {
      ty: k([0, 0], [0.24, 9], [0.44, -20], [0.9, -18], [1.6, 0], [2.3, 0]), cy: k([0, 0], [0.24, 12], [0.44, -28], [0.9, -24], [1.6, 0], [2.3, 0]), tx: k([0, 0], [0.24, 7], [0.46, 9], [0.8, 11], [1.7, 1], [2.3, 0]), cx: k([0, 0], [0.24, 6], [0.46, 9], [0.8, 12], [1.7, 1], [2.3, 0]), cz: k([0, 0], [0.24, -3], [0.46, -7], [0.9, -4], [1.6, 0], [2.3, 0]),
      hy: k([0, 0], [0.24, -10], [0.46, 26], [0.9, 22], [1.7, 0], [2.3, 0]), hx: k([0, 3], [0.24, -6], [0.46, -14], [0.9, -14], [1.7, 2], [2.3, 4]),
      by: k([0, 0], [0.22, -8], [0.36, -4], [0.52, -6], [0.66, -10], [0.9, -8], [1.7, -1], [2.3, 0]), bz: k([0, 0], [0.22, -5], [0.44, 6], [0.9, 4], [1.6, 0], [2.3, 0]), brx: k([0, 0], [0.22, 3], [0.46, 8], [0.9, 5], [1.7, 0], [2.3, 0]),
      ex: k([0, 0], [0.24, 9], [0.46, 2], [0.9, 2], [1.7, 0], [2.3, 0]), ey: k([0, 0], [0.24, 15], [0.46, 22], [0.9, 13], [1.7, 0], [2.3, 0]), ez: k([0, 0], [0.24, -6], [0.46, -2], [0.9, 3], [1.7, 0], [2.3, 0]), elL: k([0, 0], [0.24, 10], [0.46, 34], [0.9, 24], [1.7, 0], [2.3, 0]),
      ax: k([0, 0], [0.46, -7], [1.0, -6], [1.8, 0], [2.3, 0]), ay: k([0, 0], [0.46, 5], [1.0, 3], [1.8, 0], [2.3, 0]), az: k([0, 0], [0.46, -14], [1.0, -12], [1.8, 0], [2.3, 0]), gz: k([0, 42], [0.5, 8], [1.2, 2], [2.3, 30]), gx: k([0, -33], [0.5, -37], [2.3, -35]), eye: k([0, 1], [0.24, 2.3], [0.9, 1.5], [2.3, 1])
    }, f: (t, P) => {
      const z = curve(k([0, 0], [0.2, 0], [0.34, 9], [0.56, 40], [0.72, 46], [2.3, 46]), t); chega(P, z, 56 * ease(0.24, 0.50, t) - 10 * ease(1.45, 1.75, t), 46 * ease(0.34, 0.68, t));
      P.Ly = degrau(t, 0.24, 0.50, 8) + degrau(t, 1.45, 1.75, 3); P.Ry = degrau(t, 0.34, 0.68, 9); P.Rp = 26 * ease(0.28, 0.42, t) * (1 - ease(0.5, 0.66, t)); breath(P, t, ease(1.4, 2.0, t));
    }, ev: [[0.26, 'corte'], [0.44, 'golpe', 1.1, 0.06], [0.50, 'pe', 'L', 1.6], [0.68, 'pe', 'R', 1.0], [1.75, 'pe', 'L', 0.5]]
  }
});
const TOMBO = [[0, 'sentada', 0, 1], [0.95, 'sentada', 0.95, 0.3125, 0.05], [1.75, 'sentada', 1.2, 1, 0.05]];
const RESSACA = [[0, 'tapa', 0, 1], [0.70, 'tapa', 0.62, -0.95, 0.06], [1.10, 'punho', 0.55, 1, 0.22]];
Object.assign(CLIPS, {
  tombo: {
    nome: 'Queda do Sino', texto: 'Para quem está longe ou no alto. Ele salta, vira no ar e cai de costas: o sino chega primeiro.', dur: 5.3, aviso: 1.75, lugar: 'longe', cam: [-66, 9, 330], alvo: [0, 182, 90], chega: 0.5, olha: 90, fase: 1, c: {},
    f: (t, P) => {
      Object.assign(P, emenda(t, TOMBO)); const air = salta(t, 0.95, 1.75), g = ease(0.97, 1.66, t), v = ease(3.95, 4.75, t);
      P.z = 120 * clamp((t - 0.95) / 0.8, 0, 1); P.y = 60 * air; P.bry = 180 * g + 180 * v;
      P.Lr = 180 * g + 180 * ease(4.22, 4.5, t); P.Rr = 180 * g + 90 * ease(3.95, 4.18, t) + 90 * ease(4.54, 4.78, t);
      P.Ly = (P.Ly || 0) + 7 * air + degrau(t, 4.22, 4.5, 6); P.Ry = (P.Ry || 0) + 4 * air + degrau(t, 3.95, 4.18, 5) + degrau(t, 4.54, 4.78, 5); P.Lp = (P.Lp || 0) + 24 * air; P.Rp = (P.Rp || 0) + 30 * air;
      P.eye = Math.max(1.6, P.eye || 0);
    }, ev: [[0.9, 'corte'], [0.97, 'pe', 'L', 1.8], [1.3, 'corte'], [1.75, 'baque', 1.6, 0.12], [1.78, 'onda2'], [2.65, 'mao', 'L'], [4.18, 'pe', 'R', 0.8], [4.5, 'pe', 'L', 1], [4.78, 'pe', 'R', 0.8]]
  },
  ressaca: {
    nome: 'Ressaca', texto: 'A mão vai, volta, e desce fechada. A água corre do lugar onde ela caiu.', dur: 3.45, aviso: 0.36, lugar: 'frente', cam: [28, 9, 215], alvo: [20, 46, 125], fase: 2, c: {},
    f: (t, P) => { Object.assign(P, emenda(t, RESSACA)); P.eye = Math.max(1.8, P.eye || 0); },
    ev: [[0.28, 'corte'], [0.36, 'pe', 'L', 1.1], [0.42, 'golpe', 0.8, 0.04], [0.82, 'corte'], [0.94, 'golpe', 0.8, 0.04], [1.51, 'pe', 'L', 1.2], [1.55, 'punho', 1.1, 0.08], [1.57, 'onda'], [2.9, 'pe', 'L', 0.6]]
  }
});

// the heavy ones: seen coming, and whoever they catch goes down and rolls
for (const n of ['martelo', 'sentada', 'arrasto', 'tombo']) CLIPS[n].pesado = 1;
