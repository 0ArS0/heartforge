// The body of Vareth while he still has the shape of a man: two legs, two arms, and a sword that leads them. No drawing here: this file goes to the game with his anim file.
// Space: px, x = his left, y up, z = where he looks. A pose is a bag of channels (all 0 at rest); the anim file brings REST, CLIPS and VOLTAS.
// The sword: px py pz = where the middle of its grip is, from under his feet; rumo el = where the point looks (rumo to his left, el up); ro = how the edge is turned (0 cuts up and down, 90 sideways); pw = 1 it obeys the ground, 0 his chest.
// The hands: gR gL = 1 on the grip (hR hL slide along it), 0 loose (e.. left, a.. right, as in the guardians before him).
'use strict';
const NIL = { r: [0, 0, 0, 0, 0, 0, 0, 0, 0], t: [0, -900, 0] };
const giro = (u, deg) => { const c = Math.cos(deg * rad), s = Math.sin(deg * rad), t = 1 - c, [x, y, z] = u; return [t * x * x + c, t * x * y - s * z, t * x * z + s * y, t * x * y + s * z, t * y * y + c, t * y * z - s * x, t * x * z - s * y, t * y * z + s * x, t * z * z + c]; };
const chance = n => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5; return s - Math.floor(s); };
const Rig = {
  load(d) {
    this.names = d.bones.map(b => b[0]); this.piv = {}; d.bones.forEach(b => { this.piv[b[0]] = b[2]; });
    this.softs = d.softs; this.count = d.bones.length + d.softs.reduce((a, s) => a + s.rows * s.cols, 0); this.solid = d.solid; this.raio = d.raio; this.punho = d.punho; this.lamina = d.lamina; this.k = d.vezes || 1; this.grosso = d.grosso || { L: 4, R: 4 };
    const P = this.piv; this.limb = {}; for (const k of ['L', 'R']) { this.limb['a' + k] = Limb.make(P, 'up' + k, 'fo' + k, 'ha' + k, [k === 'L' ? 0.35 : -0.35, 0, -1]); this.limb['l' + k] = Limb.make(P, 'th' + k, 'sh' + k, 'ft' + k, [k === 'L' ? 0.22 : -0.22, 0, 1]); }
    this.palma = d.palma; this.dedo = {}; for (const k of ['L', 'R']) { // every finger closes towards the palm; the thumb comes round from its side
      const [n, u, h] = d.palma[k], ax = V.norm(V.cross(u, n)), at = (a, b, c) => V.norm(V.add(V.add(V.mul(u, a), V.mul(h, b)), V.mul(n, c))), vai = (a, b) => [V.norm(V.cross(a, b)), Math.acos(clamp(V.dot(a, b), -1, 1)) / rad];
      this.dedo[k] = d.dedos[k].map(([f, a, b, c], i) => i < 4 ? { a: f + k + 'a', b: f + k + 'b', A: a, B: b, C: c, ra: [ax, 88], rb: [ax, 104], n } : { a: f + k + 'a', b: f + k + 'b', A: a, B: b, C: c, ra: vai(V.norm(V.sub(b, a)), at(0.50, 0.30, 0.82)), rb: vai(V.norm(V.sub(c, b)), at(0.50, -0.66, 0.55)), n });
    }
    this.corpo = d.solid.filter(q => ['hips', 'belly', 'chest', 'head'].includes(q[0]));
  },
  fecha(P, k) { const q = k === 'L' ? 'e' : 'a', g = c => P[q + c] === undefined ? REST[q + c] || 0 : P[q + c], h = clamp(P['g' + k] === undefined ? REST['g' + k] || 0 : P['g' + k], 0, 1), C = g('C'), O = g('O'); return [0, 1, 2, 3, 4].map(i => { const solto = clamp(C + (i < 4 ? O * (1.5 - i) / 3 + 0.05 * (1.5 - i) * Math.min(1, C * 3) * (1 - C) - (i === 3 ? g('I') * C : 0) : -0.3 * O), -0.18, 1); return solto + ((i < 4 ? 0.84 : 0.72) - solto) * h; }); },
  dedos(B, P, k, c) { const H = B['ha' + k], s = k === 'L' ? 1 : -1, A = P[(s > 0 ? 'e' : 'a') + 'A'] || 0; this.dedo[k].forEach((d, i) => { const ab = giro(d.n, s * (i < 4 ? (i - 1.5) * 7 : 14) * A * (1 - Math.max(0, c[i]))), one = B[d.a] = M.mul(H, M.about(d.A, M.rmul(ab, giro(d.ra[0], d.ra[1] * c[i])))); B[d.b] = M.mul(one, M.about(d.B, giro(d.rb[0], d.rb[1] * c[i]))); }); },
  lado(az, el, ro) { const a = az * rad, e = el * rad, r = ro * rad, d = [Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)], up = [-Math.sin(a) * Math.sin(e), Math.cos(e), -Math.cos(a) * Math.sin(e)], sd = V.cross(d, up), x = V.add(V.mul(up, Math.cos(r)), V.mul(sd, Math.sin(r))); return M.cols(x, d, V.cross(x, d)); },      // the sword drawn standing: its edge is x, its point y
  tronco(B, g, foot, turn, root) { // hips, and no further from the ground than the legs allow
    const pv = this.piv, L = this.limb, joint = (up, name, x, y, z) => M.mul(up, M.about(pv[name], M.rot(x, y, z))); let hips, down = 0;
    for (let i = 0; i < 4; i++) { hips = M.mul(root, M.mul(M.move([g('bx'), g('by') - down, g('bz')]), M.about(pv.hips, M.rot(g('brx'), g('bry'), g('brz'))))); let most = 0; for (const k of ['L', 'R']) { const l = L['l' + k], H = M.at(hips, l.H), d = V.sub(foot[k].at, H), flat = Math.hypot(d[0], d[2]), reach = l.a + l.b - 0.3, e = Math.sqrt(Math.max(1, reach * reach - flat * flat)); most = Math.max(most, (-d[1] - e) * foot[k].firme); } if (most < 0.02) break; down += most; }
    B.hips = hips; const belly = B.belly = joint(hips, 'belly', g('tx'), g('ty'), g('tz')), chest = B.chest = joint(belly, 'chest', g('cx'), g('cy'), g('cz')); B.neck = joint(chest, 'neck', g('nx'), g('ny'), g('nz')); B.head = joint(B.neck, 'head', g('hx'), g('hy'), g('hz')); B.coracao = chest;
    for (const k of ['L', 'R']) { const l = L['l' + k], F = Limb.bend(B, l, M.at(hips, l.H), foot[k].at, M.rv(M.rmul(turn, M.ry(g('f' + k + 'g') * 0.7 + g('j' + k))), l.pole), 0), r = foot[k].r; B['ft' + k] = { r, t: V.sub(F, M.rv(r, pv['ft' + k])) }; }
  },
  solve(P) {
    const B = {}, g = k => P[k] === undefined ? REST[k] || 0 : P[k], pv = this.piv, L = this.limb, turn = M.ry(g('gi')), root = B.root = { r: turn, t: [g('x'), g('y'), g('z')] }, foot = {};
    for (const k of ['L', 'R']) { const f = 'f' + k, up = Math.max(0, g(f + 'y')), p = pv['ft' + k], pit = g(f + 'p'), r = M.rmul(turn, M.rot(pit, g(f + 'g'), 0)); foot[k] = { r, firme: 1 - ease(1, 7, up), at: M.at(root, [p[0] + g(f + 'x'), p[1] + up + (pit > 0 ? 9.5 : 4) * this.k * Math.abs(Math.sin(pit * rad)) * (up < 6 ? 1 : 0.4), p[2] + g(f + 'z')]) }; }
    this.tronco(B, g, foot, turn, root); const chest = B.chest;
    // the sword, and the hands on it
    const pw = clamp(g('pw'), 0, 1), R = M.rmul(M.mix(chest.r, turn, pw), this.lado(g('rumo'), g('el'), g('ro'))), off = [g('px'), g('py'), g('pz')], held = { L: clamp(g('gL'), 0, 1), R: clamp(g('gR'), 0, 1) }, Z = this.k, slide = { R: Z * 4.6 + g('hR'), L: Z * -5.2 + g('hL') }; let G = V.mix(M.at(chest, off), M.at(root, off), pw);
    const d = M.rv(R, [0, 1, 0]), fwd = M.rv(turn, [0, 0, 1]), wrist = (k, el) => { const s = k === 'L' ? 1 : -1, C = V.add(G, V.mul(d, slide[k])), f = V.add(V.norm(V.sub(C, el)), V.add(V.mul(fwd, 0.28), [0, 0.12, 0])); let u = V.norm(V.sub(f, V.mul(d, V.dot(f, d)))); const inv = g('i' + k) > 0.5 ? -1 : 1, n = V.mul(V.cross(u, V.mul(d, inv)), s); return { W: V.sub(C, V.add(V.mul(u, 4.0 * Z), V.mul(n, 2.7 * Z))), u, n, h: V.mul(d, inv) }; };
    const casca = this.corpo.map(([b, p, q, r]) => [M.at(B[b], p), M.at(B[b], q), r]), desvia = (k, H, W, pole, l) => { // the elbow goes round the body: every way it could point, weighed by how much steel it would cross
      const ax = V.norm(V.sub(W, H)), p0 = V.norm(V.sub(pole, V.mul(ax, V.dot(pole, ax)))), q0 = V.cross(ax, p0), L0 = V.len(V.sub(W, H)), len = clamp(L0, 4, l.a + l.b - 0.1), c = clamp((l.a * l.a + len * len - l.b * l.b) / (2 * l.a * len), -1, 1), hh = l.a * Math.sqrt(1 - c * c); let sx = 0, sy = 0;
      for (let i = -7; i <= 7; i++) { const a = i * 17 * rad, d = V.add(V.mul(p0, Math.cos(a)), V.mul(q0, Math.sin(a))), K = V.add(H, V.add(V.mul(ax, l.a * c), V.mul(d, hh))); let pen = 0; for (const [u, v, r] of casca) { const uv = V.sub(v, u), n = V.dot(uv, uv) || 1; for (const e of [0, 0.3, 0.6, 0.9]) { const x = V.mix(K, W, e), t = clamp(V.dot(V.sub(x, u), uv) / n, 0, 1); pen = Math.max(pen, r + this.grosso[k] * Z - V.len(V.sub(x, V.add(u, V.mul(uv, t))))); } } const w = Math.exp(-pen * pen * (pen > 0 ? 0.16 : 0) - (i * 17 / 62) ** 2); sx += w * Math.cos(a); sy += w * Math.sin(a); }
      return V.norm(V.add(V.mul(p0, sx), V.mul(q0, sy)));
    };
    const elbow = (k, W) => { const l = L['a' + k], H = M.at(chest, l.H), s = k === 'L' ? 1 : -1, pole0 = M.rv(M.mix(chest.r, turn, 0.3), M.rv(M.rz(s * g('el' + k)), V.norm([s * 0.55, -0.45, -0.70 + g('fr' + k)]))), pole = desvia(k, H, W, pole0, l); const C = {}; Limb.bend(C, l, H, W, pole, 2); return { K: M.at(C['fo' + k], pv['fo' + k]), pole, H, l }; };
    const mao = {}; for (let i = 0; i < 6; i++) for (const k of ['L', 'R']) if (held[k] > 0.5) { let w = mao[k] || wrist(k, M.at(chest, pv['fo' + k])); const e = elbow(k, w.W); w = mao[k] = wrist(k, e.K); const q = V.sub(w.W, e.H), len = V.len(q), most = e.l.a + e.l.b - 0.5 + 2; if (len > most) { G = V.sub(G, V.mul(q, (len - most) / len * 0.95)); w.W = V.sub(w.W, V.mul(q, (len - most) / len * 0.95)); } }
    B.arma = g('sem') > 0.5 ? NIL : { r: R, t: V.sub(G, M.rv(R, this.punho)) }; B.cabo = G; B.fio = d; B.ponta = V.add(G, V.mul(d, this.lamina[1])); B.raiz = V.add(G, V.mul(d, this.lamina[0] + 8 * Z));
    for (const k of ['L', 'R']) {
      const l = L['a' + k], H = M.at(chest, l.H), q = k === 'L' ? 'e' : 'a', s = k === 'L' ? 1 : -1, w = clamp(g(q + 'w'), 0, 1), rest = V.add(pv['ha' + k], [g(q + 'x'), g(q + 'y'), g(q + 'z')]), loose = V.mix(M.at(chest, rest), M.at(root, rest), w), h = held[k], on = mao[k] || (h > 0 ? wrist(k, M.at(chest, pv['fo' + k])) : null), to = h > 0 ? V.mix(loose, on.W, h) : loose, pole = desvia(k, H, to, M.rv(M.mix(chest.r, turn, 0.3), M.rv(M.rz(s * g('el' + k)), V.norm([s * 0.55, -0.45, -0.70 + g('fr' + k)]))), l);
      const F = Limb.bend(B, l, H, to, pole, 2), Q = this.palma[k], dir = V.norm(V.sub(F, M.at(B['fo' + k], pv['fo' + k]))), dobra = V.norm(V.sub(H, F));
      const olha = V.norm(M.rv(M.mix(chest.r, turn, w), [s * g(q + 'X'), g(q + 'Y'), g(q + 'Z')])), lado = V.sub(olha, V.mul(dir, V.dot(olha, dir))), rt = V.sub(dobra, V.mul(dir, V.dot(dobra, dir))), m = V.norm(V.add(lado, V.mul(rt, 0.5 * (1 - ease(0.05, 0.35, V.len(lado))))));
      const f = (g(q + 'F') + clamp(g(q + 'N') * Math.atan2(-V.dot(olha, dir), V.dot(olha, m)) / rad, -78, 78)) * rad, u = V.add(V.mul(dir, Math.cos(f)), V.mul(m, Math.sin(f))), n = V.sub(V.mul(m, Math.cos(f)), V.mul(dir, Math.sin(f))), fr = (n, u, hh) => { const W = [n, u, hh]; return [0, 1, 2].flatMap(i => [0, 1, 2].map(j => W[0][i] * Q[0][j] + W[1][i] * Q[1][j] + W[2][i] * Q[2][j])); };
      const solta = fr(n, u, V.mul(V.cross(n, u), s)), r = h > 0 ? M.mix(solta, fr(on.n, on.u, on.h), h) : solta; B['ha' + k] = { r, t: V.sub(F, M.rv(r, pv['ha' + k])) }; this.dedos(B, P, k, this.fecha(P, k));
      // a shoulder plate goes half way with the arm, a tasset half way with the thigh
      const half = (a, b, p, q2, w2) => { const r2 = M.mix(a.r, b.r, w2), c = M.at(a, p); return { r: r2, t: V.sub(c, M.rv(r2, q2)) }; };
      B['omb' + k] = half(chest, B['up' + k], pv['up' + k], pv['up' + k], 0.42); const tp = pv['tas' + k]; B['tas' + k] = half(B.hips, B['th' + k], tp, tp, 0.55);
    }
    B.fogo = M.at(chest, pv.coracao); if (this.resto) this.resto(B, P, g, root, turn); return B;
  },
  fio(who, B) { return [B.ponta, B.raiz]; },
  mede(B, P, t, { note, solid, test, near }) { // the sword through him, hands off the grip, arms through the chest
    const pt = [0.15, 0.35, 0.6, 0.85, 1].map(q => V.mix(V.add(B.cabo, V.mul(B.fio, this.lamina[0])), B.ponta, q)); if (!((P.sem || 0) > 0.5)) { test('espada', pt, ['head', 'chest', 'belly', 'hips', 'thL', 'thR', 'shL', 'shR'], 1.6, 2.5); const low = Math.min(...pt.map(q => q[1])); if (low < -1 && !(P.finca > 0.3)) note('espada no chão', -low, t); }
    for (const k of ['L', 'R']) {
      const e = M.at(B['fo' + k], this.piv['fo' + k]), h = M.at(B['ha' + k], this.piv['ha' + k]); test('antebraço ' + k, [0.4, 0.7, 1].map(q => V.mix(e, h, q)), ['hips', 'belly', 'chest', 'head', 'thL', 'thR'], k === 'L' ? this.grosso.L * this.k - 1 : 3.0 * this.k, 2.5 * this.k); if (h[1] < 2) note('mão ' + k + ' no chão', 2 - h[1], t); if (e[1] < 4) note('cotovelo ' + k + ' no chão', 4 - e[1], t);
      const held = P['g' + k] === undefined ? REST['g' + k] || 0 : P['g' + k]; if (held > 0.99) { const p = V.sub(M.at(B['ha' + k], V.add(this.piv['ha' + k], V.add(V.mul(this.palma[k][1], 4.0 * this.k), V.mul(this.palma[k][0], 2.7 * this.k)))), B.cabo), off = V.len(V.sub(p, V.mul(B.fio, V.dot(p, B.fio)))); if (off > 1.2) note('mão ' + k + ' fora do cabo', off, t); }
    }
    for (const [b, p] of [['chest', [0, 62, 8]], ['head', [0, 80, 8]], ['hips', [0, 46, -6]]]) { const y = M.at(B[b], V.mul(p, this.k))[1]; if (y < 0) note(b + ' no chão', -y, t); }
  },
  onde(kind, B, arg, x) {
    const pe = k => { const p = M.at(B['ft' + k], [this.piv['ft' + k][0], 0, this.piv['ft' + k][2] + 4]); return [p[0], 0, p[2]]; };
    if (kind === 'passo' || kind === 'pisa') return pe(x || 'L'); if (['brado', 'suspira', 'geme'].includes(kind)) return M.at(B.head, V.mul([0, 84, 8], this.k)); if (kind === 'punho') return M.at(B['ha' + (x || 'R')], this.piv['ha' + (x || 'R')]);
    if (kind === 'apara') return V.mix(B.raiz, B.ponta, 0.5); if (['crava', 'racha', 'risca'].includes(kind)) return [B.ponta[0], 0, B.ponta[2]]; return B.fogo;
  }
};
const Hang = {
  reset(B) { this.a = [0, 0, 0]; this.v = [0, 0, 0]; this.m = null; this.sm = null; this.mao = {}; this.time = 0; Nets.floor = 0.8; Nets.reset(B); for (let i = 0; i < 40; i++) Nets.step(B, 1 / 120, [0, 0, 0]); },
  step(B, P, dt, wind) { // the head comes a little after the rest
    if (this.onde && V.len(V.sub(B.root.t, this.onde)) > 40) this.reset(B); this.onde = B.root.t.slice();                  // the scene cut to another place: the cloth goes with him
    this.time += dt; const p = M.at(B.chest, Rig.piv.neck); let f = [0, 0, 0]; if (this.m) { const v = V.mul(V.sub(p, this.m.p), 1 / dt); if (this.m.v) { f = V.mul(V.sub(v, this.m.v), -1 / dt); const l = V.len(f); if (l > 2500) f = V.mul(f, 2500 / l); } this.sm = V.mix(this.sm || [0, 0, 0], f, 0.1); this.m = { p, v }; } else { this.m = { p }; this.sm = [0, 0, 0]; }
    const q = M.rv(M.rt(B.chest.r), this.sm), w = [q[2] * 1.0 + q[1] * 0.4, q[0] * 0.3, -q[0] * 0.8]; for (let i = 0; i < 3; i++) { this.v[i] = (this.v[i] + (w[i] * 0.10 - 300 * this.a[i]) * dt) * Math.exp(-11 * dt); this.a[i] = clamp(this.a[i] + this.v[i] * dt, -7, 7); }
    const c = M.at(B.neck, Rig.piv.head), t = M.rmul(M.rmul(B.chest.r, M.rot(...this.a)), M.rt(B.chest.r)); B.head = M.mul(M.about(c, t), B.head); for (const k of ['L', 'R']) this.pulso(B, P, k, dt); Nets.step(B, dt, wind);
  },
  pulso(B, P, k, dt) { // the wrist comes after the arm, each finger in its own time
    const solta = 1 - clamp(P['g' + k] === undefined ? REST['g' + k] || 0 : P['g' + k], 0, 1), H = B['ha' + k], p = M.at(H, Rig.piv['ha' + k]), quer = Rig.fecha(P, k), m = this.mao[k] || (this.mao[k] = { c: quer.slice(), w: [0, 0, 0, 0, 0], a: [0, 0, 0], v: [0, 0, 0], f: [0, 0, 0], p, u: null });
    const u = V.mul(V.sub(p, m.p), 1 / dt); let f = m.u ? V.mul(V.sub(u, m.u), -1 / dt) : [0, 0, 0]; const l = V.len(f); if (l > 5000) f = V.mul(f, 5000 / l); m.f = V.mix(m.f, f, 0.12); m.p = p; m.u = u;
    const dir = M.rv(H.r, Rig.palma[k][1]), tq = V.cross(dir, m.f); for (let i = 0; i < 3; i++) { m.v[i] = (m.v[i] + (tq[i] * 1.3 - 420 * m.a[i]) * dt) * Math.exp(-17 * dt); m.a[i] = clamp(m.a[i] + m.v[i] * dt, -13, 13); }
    const ang = V.len(m.a) * solta; if (ang > 0.01) B['ha' + k] = M.mul(M.about(p, giro(V.norm(m.a), ang)), H);
    const palma = V.dot(m.f, M.rv(H.r, Rig.palma[k][0])) * 0.018; for (let i = 0; i < 5; i++) { const w = 30 - 2.6 * i; m.w[i] = (m.w[i] + (w * w * (quer[i] - m.c[i]) + solta * (1 - Math.max(0, quer[i])) * palma) * dt) * Math.exp(-1.45 * w * dt); m.c[i] = clamp(m.c[i] + m.w[i] * dt, -0.2, 1); }
    Rig.dedos(B, P, k, m.c);
  },
  bones(B, out) { Rig.names.forEach((n, i) => B[n] && pack(out, i, B[n])); Nets.put(B, (i, m) => pack(out, i, m)); }
};
