// Keeps the scythe off him. His whole body, straw, hat, cape and crows, is a cloud of points; the scythe is a field of distances. Instant by instant the grip and the
// angle give way until nothing touches, smoothly, and the corrections are written down for the page and for the game (espantalho_foice.js).
// usage: node espantalho_livre.js <page.html> <cloud.json> mede|<turns> <out.json> <clip>...
const fs = require('fs'), vm = require('vm'), path = require('path');
const [, , page, cloud, mode, out, ...only] = process.argv, data = JSON.parse(fs.readFileSync(page, 'utf8').match(/id="dados">(.*?)<\/script>/s)[1]), C = JSON.parse(fs.readFileSync(cloud, 'utf8'));
const files = ['motor.js', 'espantalho_anim.js'].concat(mode === 'mede' && fs.existsSync(path.join(__dirname, 'espantalho_foice.js')) ? ['espantalho_foice.js'] : []);
vm.runInThisContext(files.map(f => fs.readFileSync(path.join(__dirname, f), 'utf8')).join('\n') + '\nObject.assign(globalThis, { V, M, clamp, Rig, Nets, Hang, CLIPS, pose, Corvos, FOLGA, LIVRE });');
Rig.load(data); Nets.load(data, Rig.names);
const raw = s => { const b = Buffer.from(s, 'base64'); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length); }, N = C.N, P0 = new Float32Array(raw(C.P)), BI = new Uint8Array(raw(C.B)), WI = new Float32Array(raw(C.W)), SOFT = new Uint8Array(raw(C.S));
const D = new Uint8Array(raw(C.foice.d)), [nx, ny, nz] = C.foice.n, [ox, oy, oz] = C.foice.o, FAR = 9, names = Rig.names, id = n => names.indexOf(n), R_ARM = [id('upR'), id('foR')], HAND = id('haR'), NB = names.length;
const main = new Uint8Array(N), group = new Uint8Array(N); for (let i = 0; i < N; i++) { main[i] = BI[i * 4]; group[i] = BI[i * 4] === HAND ? 9 : R_ARM.includes(BI[i * 4]) || R_ARM.includes(BI[i * 4 + 1]) && WI[i * 4 + 1] > 0.05 ? 1 : 0; }
const wrist = Rig.piv.haR; for (let i = 0; i < N; i++) if (group[i] === 1 && Math.hypot(P0[i * 3] - wrist[0], P0[i * 3 + 1] - wrist[1], P0[i * 3 + 2] - wrist[2]) < 13) group[i] = 9;      // the hand that holds it, and its cuff, do touch it
const FIXED = [], ARM = []; for (let i = 0; i < N; i++) if (group[i] === 0) FIXED.push(i); else if (group[i] === 1) ARM.push(i);
function table(B) { const t = new Float32Array(Rig.count * 12); names.forEach((n, i) => { if (B[n]) put(t, i, B[n]); }); Nets.put(B, (i, m) => put(t, i, m)); return t; }
const put = (t, i, m) => { const o = i * 12; for (let r = 0; r < 3; r++) { t[o + r * 4] = m.r[r * 3]; t[o + r * 4 + 1] = m.r[r * 3 + 1]; t[o + r * 4 + 2] = m.r[r * 3 + 2]; t[o + r * 4 + 3] = m.t[r]; } };
function skin(list, t, dst) { for (let j = 0; j < list.length; j++) { const i = list[j], x = P0[i * 3], y = P0[i * 3 + 1], z = P0[i * 3 + 2]; let X = 0, Y = 0, Z = 0; for (let k = 0; k < 4; k++) { const w = WI[i * 4 + k]; if (!w) continue; const o = BI[i * 4 + k] * 12; X += w * (t[o] * x + t[o + 1] * y + t[o + 2] * z + t[o + 3]); Y += w * (t[o + 4] * x + t[o + 5] * y + t[o + 6] * z + t[o + 7]); Z += w * (t[o + 8] * x + t[o + 9] * y + t[o + 10] * z + t[o + 11]); } dst[j * 3] = X; dst[j * 3 + 1] = Y; dst[j * 3 + 2] = Z; } return dst; }
function dist(m, x, y, z) { // from a place in the world to the scythe
  const r = m.r, a = x - m.t[0], b = y - m.t[1], c = z - m.t[2], X = r[0] * a + r[3] * b + r[6] * c - ox - 0.5, Y = r[1] * a + r[4] * b + r[7] * c - oy - 0.5, Z = r[2] * a + r[5] * b + r[8] * c - oz - 0.5; if (!(X >= 0 && Y >= 0 && Z >= 0 && X < nx - 1 && Y < ny - 1 && Z < nz - 1)) return FAR;
  const i = X | 0, j = Y | 0, k = Z | 0, u = X - i, v = Y - j, w = Z - k, o = (i * ny + j) * nz + k, A = ny * nz;
  return ((1 - u) * ((1 - v) * ((1 - w) * D[o] + w * D[o + 1]) + v * ((1 - w) * D[o + nz] + w * D[o + nz + 1])) + u * ((1 - v) * ((1 - w) * D[o + A] + w * D[o + A + 1]) + v * ((1 - w) * D[o + A + nz] + w * D[o + A + nz + 1]))) / 16;
}
const ploughs = (n, t) => CLIPS[n].ara || n === 'debulha' && t > 1.18 && t < 2.3 || n === 'furia' && t > 2.68 && t < 3.9;       // when the blade is meant to be in the ground
const flies = (P, t) => (P.voa || 0) > 0.15 || (P.y || 0) < -3 || P.some > 0.02;
// everything that does not depend on the scythe, at every instant
function run(n, fps, each) {
  const c = CLIPS[n], sub = 120 / fps, roll = c.loop ? Math.ceil(c.dur * 120) : 60, F = Math.round(c.dur * fps); let first = true;
  for (let i = -roll; i <= F * sub; i++) { const t = c.loop ? ((i / 120) % c.dur + c.dur) % c.dur : clamp(i / 120, 0, c.dur), P = pose(n, t), B = Rig.solve(P); if (first) { Hang.reset(B); first = false; } Hang.step(B, P, 1 / 120, [13, 0, -18 - 1.9 * (c.chao || 0)]); Corvos.put(B, c, t); if (i >= 0 && i % sub === 0) each(i / sub, t, P, B); }
}
const label = i => i >= NB ? (data.softs.find(s => i >= s.first && i < s.first + s.rows * s.cols) || { name: '?' }).name : names[i];
if (mode === 'mede') for (const n of only.length ? only : Object.keys(CLIPS)) { // what still goes through, in cubes, and where the blade goes under the ground
  const worst = {}, hurt = new Set(); let total = 0, frames = 0, low = [0, 0];
  run(n, 60, (i, t, P, B) => {
    frames++; if (flies(P, t)) return; const T = table(B), all = FIXED.concat(ARM), X = skin(all, T, new Float32Array(all.length * 3)), now = {}; let sum = 0;
    for (let j = 0; j < all.length; j++) { const q = all[j]; if (X[j * 3 + 1] < -50) continue; if (dist(B.scythe, X[j * 3], X[j * 3 + 1], X[j * 3 + 2]) < 0.35) { const k = label(main[q]); now[k] = (now[k] || 0) + 1; sum++; } }
    for (const k in now) if (!worst[k] || now[k] > worst[k][0]) worst[k] = [now[k], t]; if (sum > 1) hurt.add(i); total += sum; if (!ploughs(n, t)) for (const p of C.foice.p) { const y = -M.at(B.scythe, p)[1]; if (y > low[0]) low = [y, t]; }
  });
  console.log(n.padEnd(11), 'quadros ruins', String(hurt.size).padStart(4), 'de', String(frames).padStart(4), '| chão', low[0] > 0.6 ? low[0].toFixed(1) + ' (' + low[1].toFixed(2) + ')' : '-', '|', Object.entries(worst).sort((a, b) => b[1][0] - a[1][0]).map(([k, [v, t]]) => `${k} ${v} (${t.toFixed(2)})`).join(', ') || 'limpo');
}
else {
  const FPS = 30, GAP = +process.env.FOLGA || 2.6, K = 7, UNIT = [1, 1, 1, 1.4, 1.4, 1.4, 2.5], STEP = 0.5, HOLD = [1, 1, 1, 1, 1, 1, 0.6], res = fs.existsSync(out) ? JSON.parse(fs.readFileSync(out, 'utf8')) : {}; LIVRE.fps = FPS;
  for (const n of only) {
    const c = CLIPS[n], F = Math.round(c.dur * FPS) + 1, x = Array.from({ length: F }, () => new Float64Array(K)), T0 = Date.now(); let fr = [];
    const gather = () => { fr = []; run(n, FPS, (i, t, P, B) => { if (i >= F) return; const T = table(B), X = skin(FIXED, T, new Float32Array(FIXED.length * 3)), near = [], w = []; for (let j = 0; j < FIXED.length; j++) { if (dist3(B.scythe, X[j * 3], X[j * 3 + 1], X[j * 3 + 2])) { near.push(X[j * 3], X[j * 3 + 1], X[j * 3 + 2]); w.push(SOFT[FIXED[j]] ? 0.35 : 1); } } const raw = { ...P }; FOLGA.forEach(q => { raw[q] = 0; }); fr[i] = { t, P: raw, X: Float32Array.from(near), w, skip: flies(P, t), dig: ploughs(n, t) }; }); };
    const dist3 = (m, x, y, z) => { const r = m.r, a = x - m.t[0], b = y - m.t[1], c = z - m.t[2], X = r[0] * a + r[3] * b + r[6] * c - ox, Y = r[1] * a + r[4] * b + r[7] * c - oy, Z = r[2] * a + r[5] * b + r[8] * c - oz; return X > -14 && Y > -14 && Z > -14 && X < nx + 14 && Y < ny + 14 && Z < nz + 14; };
    const scratch = new Float32Array(Rig.count * 12), arm = new Float32Array(ARM.length * 3);
    const look = (f, v) => { const P = f.P; FOLGA.forEach((q, k) => { P[q] = v[k]; }); const B = Rig.solve(P); return B; };
    const dists = (f, B, sel) => { const m = B.scythe, o = []; put(scratch, R_ARM[0], B.upR); put(scratch, R_ARM[1], B.foR); skin(ARM, scratch, arm); if (!sel) { sel = { a: [], b: [], g: [] }; for (let j = 0; j < f.w.length; j++) if (dist(m, f.X[j * 3], f.X[j * 3 + 1], f.X[j * 3 + 2]) < GAP + 1.5) sel.a.push(j); for (let j = 0; j < ARM.length; j++) if (dist(m, arm[j * 3], arm[j * 3 + 1], arm[j * 3 + 2]) < GAP + 1.5) sel.b.push(j); if (!f.dig) C.foice.p.forEach((p, j) => { if (M.at(m, p)[1] < 2.5) sel.g.push(j); }); f.sel = sel; }
      for (const j of sel.a) o.push(f.w[j] * Math.max(0, (f.w[j] < 1 ? 1.2 : GAP) - dist(m, f.X[j * 3], f.X[j * 3 + 1], f.X[j * 3 + 2]))); for (const j of sel.b) o.push(Math.max(0, GAP * 0.7 - dist(m, arm[j * 3], arm[j * 3 + 1], arm[j * 3 + 2]))); for (const j of sel.g) o.push(0.8 * Math.max(0, 1 - M.at(m, C.foice.p[j])[1])); return o; };
    let ker, ks; const soft = sig => { ker = Array.from({ length: 13 }, (_, i) => Math.exp(-0.5 * ((i - 6) / sig) ** 2)); ks = ker.reduce((a, b) => a + b); }, at = i => c.loop ? ((i % (F - 1)) + F - 1) % (F - 1) : clamp(i, 0, F - 1);
    const blur = a => a.map((_, i) => { const o = new Float64Array(K); for (let d = -6; d <= 6; d++) { const s = a[at(i + d)]; for (let k = 0; k < K; k++) o[k] += s[k] * ker[d + 6] / ks; } return o; });
    const push = (f, v) => { // which way out, from this hold at this instant
      const o = new Float64Array(K); if (!f || f.skip) return [o, 0, 0]; const r = dists(f, look(f, v)); let e = 0; for (const q of r) e += q * q; if (e < 0.05) return [o, e, 0];
      const J = []; for (let k = 0; k < K; k++) { const w = Float64Array.from(v); w[k] += STEP * UNIT[k]; const q = dists(f, look(f, w), f.sel); J.push(q.map((a, j) => (a - r[j]) / STEP)); }
      const A = J.map((a, i) => J.map((b, j) => { let s = i === j ? 0.15 + 0.03 * e / HOLD[i] : 0; for (let q = 0; q < a.length; q++) s += a[q] * b[q]; return s; })), g = J.map(a => { let s = 0; for (let q = 0; q < a.length; q++) s -= a[q] * r[q]; return s; }), s = solve(A, g), cap = Math.min(1, 3 / (Math.hypot(...s) || 1)); for (let k = 0; k < K; k++) o[k] = s[k] * cap * UNIT[k]; return [o, e, Math.max(...r)];
    };
    // first one hold for the whole movement: the start that leaves the least to be solved instant by instant
    const some = a => a.filter((_, i) => i % Math.max(1, Math.round(F / 40)) === 0), least = { e: 1e18 };
    for (const s0 of [[0, 0, 0, 0, 0, 0, 0], [-7, 0, 5, 0, 0, 10, 0], [-10, 2, -6, 0, 0, 14, 15], [-5, 0, 12, 12, 0, 6, -10], [8, 0, 12, 14, 0, -8, 0]]) {
      const v = Float64Array.from(s0); LIVRE[n] = x.map(() => Array.from(v, q => q * 10)); gather(); const g = some(fr);
      for (let it = 0; it < 16; it++) { let sum = 0; const d = new Float64Array(K); for (const f of g) { const [o, e] = push(f, v), w = Math.sqrt(e); sum += Math.min(e, 400); for (let k = 0; k < K; k++) d[k] += o[k]; } let cost = sum / g.length; for (let k = 0; k < K; k++) cost += (k < 3 ? 0.12 : 0.05) * v[k] * v[k] * (k < 6 ? 1 : 0.2); if (cost < least.e) { least.e = cost; least.v = Float64Array.from(v); } for (let k = 0; k < K; k++) v[k] = clamp(v[k] + 2.5 * d[k] / g.length, k < 3 ? -18 : -28, k < 3 ? 18 : 28); }
    }
    for (const v of x) v.set(least.v); const base = least.v;
    const turns = +mode; for (let it = 0; it < turns; it++) {
      soft(it < turns * 0.5 ? 2.2 : it < turns * 0.8 ? 1.6 : 1.2); if (it % 20 === 0) { LIVRE[n] = x.map(v => Array.from(v, q => q * 10)); gather(); }
      const stuck = []; let bad = 0, worst = 0, dl = x.map((v, i) => { const [o, e, w] = push(fr[i], v); if (e >= 0.05) bad++; worst = Math.max(worst, w); if (e > 12) stuck.push([i, e]); return o; });
      if (it % 8 === 7 && it < turns * 0.8) for (const [i, e] of stuck) { // a neighbour may already know the way round
        let best = e * 0.7, v = null; for (const d of [-8, -6, -4, -3, -2, 2, 3, 4, 6, 8]) { const u = x[at(i + d)], r = dists(fr[i], look(fr[i], u)); let q = 0; for (const a of r) q += a * a; if (q < best) { best = q; v = u; } } if (v) { x[i] = Float64Array.from(v); dl[i].fill(0); }
      }
      dl = blur(dl); const ease = it > turns * 0.75 ? 1 : 0.992; for (let i = 0; i < F; i++) for (let k = 0; k < K; k++) x[i][k] = clamp((c.loop ? base[k] + (x[i][k] - base[k]) * ease : x[i][k] * ease) + 1.5 * dl[i][k], k < 3 ? -28 : -45, k < 3 ? 28 : 45); if (c.loop) x[F - 1] = Float64Array.from(x[0]);
      if (it % 10 === 9 && it < turns - 12) { const y = blur(x); for (let i = 0; i < F; i++) for (let k = 0; k < K; k++) x[i][k] = 0.5 * (x[i][k] + y[i][k]); }
      if (it === turns - 1) console.log(n.padEnd(11), 'quadros que ainda encostam', bad, 'de', F, 'pior', worst.toFixed(1), 'maior correção', 'pegada', Array.from(base, q => q.toFixed(0)).join(' '), 'até', FOLGA.map((_, k) => Math.max(...x.map(v => Math.abs(v[k]))).toFixed(0)).join(' '), ((Date.now() - T0) / 1000).toFixed(0) + 's');
    }
    res[n] = x.map(v => Array.from(v, q => Math.round(q * 10)));
  }
  fs.writeFileSync(out, JSON.stringify(res));
}
function solve(A, b) { const n = b.length; A = A.map((r, i) => [...r, b[i]]); for (let i = 0; i < n; i++) { let p = i; for (let j = i + 1; j < n; j++) if (Math.abs(A[j][i]) > Math.abs(A[p][i])) p = j; [A[i], A[p]] = [A[p], A[i]]; for (let j = i + 1; j < n; j++) { const f = A[j][i] / A[i][i]; for (let k = i; k <= n; k++) A[j][k] -= f * A[i][k]; } } const x = new Array(n); for (let i = n - 1; i >= 0; i--) { let s = A[i][n]; for (let k = i + 1; k < n; k++) s -= A[i][k] * x[k]; x[i] = s / A[i][i]; } return x; }
