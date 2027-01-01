// Finds the way of the Ringer's hand. The tongue is a weight on a chain: nothing moves it but the chain, so a blow only falls where it must if the
// hand goes the right way. First an arm that chases the wanted path gives a start; then a search (sep-CMA-ES) tries ways of the hand in the same
// physics the game gets, and keeps what hits the place at the instant, without passing through him. The arm is firm: few, wide movements (one knot
// every 0.4 s), and every time elbow or hand turns back on its way costs. Only the chain is loose.
// usage: node sineiro_mao.js <page.html with the data> <clip> <out.json> [generations] [start.json]
const fs = require('fs'), vm = require('vm'), path = require('path'), [, , page, clip, out, gens, from] = process.argv;
const data = JSON.parse(fs.readFileSync(page, 'utf8').match(/id="dados">(.*?)<\/script>/s)[1]);
vm.runInThisContext(['motor.js', 'sineiro_anim.js'].map(f => fs.readFileSync(path.join(__dirname, f), 'utf8')).join('\n') + '\nObject.assign(globalThis, { V, M, clamp, ease, curve, rad, Rig, Nets, Hang, CLIPS, MAO, pose, G0 });');
Rig.load(data); Nets.load(data, Rig.names); Nets.reset = () => {};
Nets.step = function (B) { const s = {}; for (const [b, p, q, r] of this.solid) (s[b] = s[b] || []).push([M.at(B[b], p), M.at(B[b], q), r]); this.now = s; };   // only what the chain may not go through
const H = 1 / 120, c = CLIPS[clip], REPOUSO = [-30, 6.4, 57], sq = x => x * x, over = (x, a) => Math.max(0, x - a), N = Rig.links + 1;
// what each blow asks of the tongue: hit = [instant, place (x, z; or the bell), speed]; via = [instant, x, y, z, how wide]; fica = it stays where it fell until then
const PEDE = {
  martelo: { hit: [1.56, [-4, 90], 900], via: [[0.95, -42, 22, -60, 24], [1.33, -28, 112, -8, 26]], t: [0.15, 3.8], fica: [1.62, 2.3] },
  desafio: { bell: 2.12, via: [[1.75, -78, 52, -20, 32]], t: [0.5, 5.0] },
  dobre: { bell: 2.0, via: [[0.95, -70, 66, -46, 30], [1.25, 40, 96, -40, 34], [1.5, 30, 92, 62, 34], [1.72, -70, 88, 40, 34]], t: [0.1, 4.6] },
  giro: { roda: [1.55, 2.6], via: [[1.3, -62, 7, -46, 26]], t: [0.15, 4.5] },
  carrilhao: { bells: [2.09, 3.59, 5.71], via: [[0.95, -70, 66, -46, 30], [1.25, 40, 96, -40, 34], [1.5, 30, 92, 62, 34], [1.72, -70, 88, 40, 34], [2.65, -70, 66, -46, 30], [2.95, 40, 96, -40, 55], [3.2, 30, 92, 62, 45], [4.6, -70, 66, -46, 30], [4.9, 40, 96, -40, 34], [5.15, 30, 92, 62, 34], [5.37, -70, 88, 40, 34]], t: [0.1, 8.2] },
  arrasto: { hit: [1.56, [-4, 90], 900], via: [[0.95, -42, 22, -60, 24], [1.33, -28, 112, -8, 26]], t: [0.15, 4.4], puxa: [1.62, 2.1, 46] },
  cheia: { bell: 3.77, via: [[3.4, -78, 52, -20, 32]], t: [2.5, 6.9] }
}[clip];
const [T0, T1] = PEDE.t, gap = +process.env.GAP || 0.4, K = Math.round((T1 - T0) / gap), at = Array.from({ length: K + 1 }, (_, i) => T0 + (T1 - T0) * i / K), D = (K - 1) * 3;
const table = x => [0, 1, 2].map(a => at.map((t, i) => [+t.toFixed(3), i === 0 || i === K ? 0 : +x[(i - 1) * 3 + a].toFixed(1)]));
const STEPS = Math.round(c.dur / H), BASE = (delete MAO[clip], Array.from({ length: STEPS + 1 }, (_, i) => pose(clip, i * H)));
function run(tab, each) { let ready = false; for (let i = 0; i <= STEPS; i++) { const t = i * H, P = { ...BASE[i] }; if (tab) { P.mx = curve(tab[0], t); P.my = curve(tab[1], t); P.mz = curve(tab[2], t); } const B = Rig.solve(P); if (!ready) { Hang.reset(B, P); Hang.bateu = Hang.tocou = 0; ready = true; } const r = Hang.step(B, P, H, [14, 0, -20]); each(t, P, B, r); } }
function cost(x, tell) {
  let J = 0, hit = null, prev = null, pv = null, bells = [], turned = 0, was = null, folga = 0, pe = null, el1 = null, el2 = null, dr = [0, 0, 0, 0], ex = null; const parts = {}, add = (k, v) => { J += v; parts[k] = (parts[k] || 0) + v; }, near = {}, vias = PEDE.via.map(() => 1e9), want = PEDE.bells || (PEDE.bell ? [PEDE.bell] : []), miss = want.map(() => 1e9); let last;
  run(table(x), (t, P, B) => {
    const b = Hang.p[N], h = Hang.p[0], v = V.mul(V.sub(b, Hang.q[N]), 480), sp = V.len(v); last = b;
    if (prev) { const hv = V.mul(V.sub(h, prev), 120); if (pv) { const ac = V.len(V.sub(hv, pv)) * 120; add('tranco', 2e-10 * ac * ac * (1 + 3 * (ac > 14000))); } add('pressa', 3e-7 * sq(over(V.len(hv), 420))); pv = hv; } prev = h;
    { const s = M.at(B.chest, Rig.limb.aR.H), e = M.at(B.foR, Rig.piv.foR), w = M.at(B.haR, Rig.piv.haR), el = Math.acos(clamp(V.dot(V.norm(V.sub(s, e)), V.norm(V.sub(w, e))), -1, 1)) / rad, q = [el * 0.6, ...M.rv(M.rt(B.chest.r), V.sub(w, s))];
      if (el2 !== null) add('mole', 4e-9 * sq((el - 2 * el1 + el2) * 14400) * 0.25); el2 = el1; el1 = el; if (!ex) ex = q.slice();
      q.forEach((v, i) => { const d = v - ex[i]; if (dr[i] * d >= 0) { ex[i] = v; if (!dr[i] && Math.abs(d) > 1) dr[i] = Math.sign(d); } else if (Math.abs(d) > 3) { add('volta', (i ? 0.25 : 0.9) + 0.02 * Math.min(40, Math.abs(d))); dr[i] = -dr[i]; ex[i] = v; } }); }
    if (PEDE.hit) { if (!hit && t > 0.9 && Hang.bateu > 250) hit = [t, b.slice(), Hang.bateu]; } Hang.bateu = 0;
    PEDE.via.forEach(([w, px, py, pz, wide], i) => { if (Math.abs(t - w) < H * 0.6) vias[i] = sq(Math.max(0, Math.hypot(b[0] - px, b[1] - py, b[2] - pz) - wide) / 12); });
    const rang = Hang.tocou || 0; Hang.tocou = 0; let due = false;
    want.forEach((w, i) => { const T = M.at(B.chest, [-21.5, 67, -31]), d = Math.hypot(b[0] - T[0], b[1] - T[1], b[2] - T[2]), off = Math.abs(t - w); if (off < 0.12) due = true; if (off < 0.05) miss[i] = Math.min(miss[i], 3 + sq(d / 5)); if (off < 0.12 && rang > 60) miss[i] = Math.min(miss[i], sq(over(0.008, off) / 0.03) + 0.2 * sq(over(d, 7) / 5) + sq(over(260, rang) / 90)); });
    if (rang > 90 && !due) add('toca', sq(rang / 160));
    if (!(P.solta > 0)) { const e = M.at(B.foR, Rig.piv.foR); if (pe) add('cotovelo', 0.05 * sq(over(V.len(V.sub(e, pe)), 5))); pe = e; }
    for (let n = 3; n < N; n += 2) for (const k of ['belly', 'chest', 'head']) for (const [p, q, r] of Nets.now[k]) { const ab = V.sub(q, p), u = clamp(V.dot(V.sub(Hang.p[n], p), ab) / (V.dot(ab, ab) || 1), 0, 1), d = V.len(V.sub(Hang.p[n], V.add(p, V.mul(ab, u)))); if (d < r - 0.5) add('corrente', 0.01 * sq(r - 0.5 - d)); }
    if (PEDE.roda && t > PEDE.roda[0] && t < PEDE.roda[1]) { const o = B.root.t, x = b[0] - o[0], z = b[2] - o[2], r = Math.hypot(x, z), a = Math.atan2(x, z); add('raio', 0.02 * sq(over(82, r) / 8)); add('altura', 0.02 * sq(over(b[1], 30) / 6) + 0.01 * sq(over(9, b[1]) / 2)); if (was !== null) turned += Math.atan2(Math.sin(a - was), Math.cos(a - was)); was = a; }
    if (PEDE.fica && t > PEDE.fica[0] && t < PEDE.fica[1] && hit) add('fica', 2e-5 * sq(over(Math.hypot(b[0] - hit[1][0], b[2] - hit[1][2]), 6)));
    if (PEDE.puxa && Math.abs(t - PEDE.puxa[1]) < 0.3 && t > PEDE.puxa[1]) add('puxa', 1e-3 * sq(over(b[2], PEDE.puxa[2]) / 4));
    for (const k of ['upR', 'foR']) for (const [b0, p, q, r] of Rig.solid) if (b0 === k) { const A = M.at(B[k], p), ab = V.sub(M.at(B[k], q), A), u = clamp(V.dot(V.sub(b, A), ab) / (V.dot(ab, ab) || 1), 0, 1), d = V.len(V.sub(b, V.add(A, V.mul(ab, u)))); if (d < r + 7.5) add('braco', 0.03 * sq(r + 7.5 - d)); }
    for (const e of [0.5, 1]) { const at = V.mix(M.at(B.foR, Rig.piv.foR), M.at(B.haR, Rig.piv.haR), e); for (const [b0, p, q, r] of Rig.solid) if (['thR', 'shR', 'head', 'body'].includes(b0)) { const A = M.at(B[b0], p), ab = V.sub(M.at(B[b0], q), A), u = clamp(V.dot(V.sub(at, A), ab) / (V.dot(ab, ab) || 1), 0, 1), d = V.len(V.sub(at, V.add(A, V.mul(ab, u)))); if (d < r + 3) add('membro', 0.02 * sq(r + 3 - d)); } }
    for (const k of ['chest', 'head', 'belly', 'body', 'thR', 'thL']) for (const [p, q, r] of Nets.now[k]) { const ab = V.sub(q, p), u = clamp(V.dot(V.sub(b, p), ab) / (V.dot(ab, ab) || 1), 0, 1), d = V.len(V.sub(b, V.add(p, V.mul(ab, u)))); if (d < r + 9) add('corpo', 0.02 * sq(r + 9 - d)); }
  });
  for (const q of x) J += 2e-5 * q * q + 0.02 * sq(over(Math.abs(q), 34)); for (let i = 3; i < x.length; i++) J += 1.2e-5 * sq(x[i] - x[i - 3]);
  if (PEDE.hit) { const [w, [px, pz], s] = PEDE.hit; if (!hit) add('golpe', 400); else { add('hora', 3 * sq((hit[0] - w) / 0.02)); add('lugar', sq(hit[1][0] - px) / 36 + sq(hit[1][2] - pz) / 36); add('forca', 4 * sq(over(s, hit[2]) / 150)); } }
  vias.forEach((v, i) => add('via' + i, v)); miss.forEach((m, i) => add('sino' + i, 3 * m)); if (PEDE.roda) add('voltas', 8 * sq(over(5.6, turned)));
  add('fim', sq(over(Math.hypot(last[0] - REPOUSO[0], last[2] - REPOUSO[2]), 9) / 7));
  if (tell) console.log(clip, 'custo', J.toFixed(2), Object.entries(parts).map(([k, v]) => k + ' ' + v.toFixed(2)).join(' | '), hit ? '| bateu ' + hit[0].toFixed(2) + ' ' + hit[1].map(v => v.toFixed(0)) + ' v' + hit[2].toFixed(0) : '', PEDE.roda ? '| voltas ' + (turned / 6.283).toFixed(2) : '', '| fim', last.map(v => v.toFixed(0)).join());
  return J;
}
// the start: an arm that chases the wanted path
function chase() {
  const keep = [], feel = Hang.feel; let mao = [0, 0, 0], vm = [0, 0, 0], quer = null;
  Hang.feel = function (B, P, dt) {
    const b = this.p[N], v = V.mul(V.sub(b, this.q[N]), this.SUB / dt), want = B.ball, o = quer, po = ease(0, 1, clamp(P.pousa, 0, 1)), vT = o ? V.mix(o.v, V.mul(V.sub(want, o.at), 1 / dt), 0.5) : [0, 0, 0], aT = o ? V.mix(o.a, V.mul(V.sub(vT, o.v), 1 / dt), 0.15) : [0, 0, 0]; quer = { at: want, v: vT, a: aT };
    const grip = (1 - po) * (1 - clamp(P.livre || 0, 0, 1)), turn = M.ry(P.bry || 0); let to = [0, 0, 0];
    if (grip > 0.01) { const a = V.add(V.mul(aT, 0.9), V.add(V.mul(V.sub(want, b), 300), V.mul(V.sub(vT, v), 28))); to = V.sub(V.add(b, V.mul(V.norm(V.add(a, [0, G0, 0])), 64)), B.hold); const l = V.len(to); if (l > 20) to = V.mul(to, 20 / l); to = V.mul(to, grip); }
    vm = V.add(vm, V.mul(V.add(V.mul(V.sub(to, mao), 500), V.mul(vm, -45)), dt)); mao = V.add(mao, V.mul(vm, dt)); const l = M.rv(M.rt(turn), mao); P.mx = l[0]; P.my = l[1]; P.mz = l[2]; keep.push(l); feel.call(this, B, P, dt);
  };
  run(null, () => {}); Hang.feel = feel; const x = []; for (let i = 1; i < K; i++) x.push(...keep[Math.round(at[i] / H)]); return x;
}
let seed = +process.env.SEED || 7; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }, gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(6.283185 * rnd());
let m; if (from && fs.existsSync(from)) { const o = JSON.parse(fs.readFileSync(from, 'utf8')); m = []; for (let i = 1; i < K; i++) for (let a = 0; a < 3; a++) m.push(curve(o[a], at[i])); } else m = chase();
const lam = 22, mu = 9, w0 = Array.from({ length: mu }, (_, i) => Math.log(mu + 0.5) - Math.log(i + 1)), ws = w0.reduce((a, b) => a + b), w = w0.map(v => v / ws), me = 1 / w.reduce((a, b) => a + b * b, 0), cs = (me + 2) / (D + me + 3), ds = 1 + cs, cc = 4 / (D + 4), cm = Math.min(1, (D + 2) / 3 * 2 / (sq(D + 1.3) + me) * 2.5), chi = Math.sqrt(D) * (1 - 1 / (4 * D));
let sg = +process.env.SG || (from ? 2 : 4.5), C = new Array(D).fill(1), ps = new Array(D).fill(0), pc = new Array(D).fill(0), best = [cost(m), m.slice()]; const begun = Date.now(); cost(m, true);
for (let g = 0; g < (+gens || 150); g++) {
  const pop = []; for (let i = 0; i < lam; i++) { const z = Array.from({ length: D }, gauss), x = z.map((v, k) => m[k] + sg * Math.sqrt(C[k]) * v); pop.push([cost(x), x, z]); } pop.sort((a, b) => a[0] - b[0]); if (pop[0][0] < best[0]) best = [pop[0][0], pop[0][1].slice()];
  const zm = new Array(D).fill(0), nm = new Array(D).fill(0); for (let i = 0; i < mu; i++) for (let k = 0; k < D; k++) { zm[k] += w[i] * pop[i][2][k]; nm[k] += w[i] * pop[i][1][k]; }
  const ym = nm.map((v, k) => (v - m[k]) / sg); m = nm; let l = 0; for (let k = 0; k < D; k++) { ps[k] = (1 - cs) * ps[k] + Math.sqrt(cs * (2 - cs) * me) * zm[k]; l += ps[k] * ps[k]; } l = Math.sqrt(l);
  for (let k = 0; k < D; k++) { pc[k] = (1 - cc) * pc[k] + Math.sqrt(cc * (2 - cc) * me) * ym[k]; let r = 0; for (let i = 0; i < mu; i++) r += w[i] * sq(pop[i][2][k]) * C[k]; C[k] = (1 - cm) * C[k] + cm * (pc[k] * pc[k] / me + (1 - 1 / me) * r); }
  sg = Math.min(9, sg * Math.exp(cs / ds * (l / chi - 1))); if (Date.now() - begun > (+process.env.SEG || 55) * 1000) { console.log(clip, 'gerações', g + 1); break; }
}
cost(best[1], true); fs.writeFileSync(out, JSON.stringify(table(best[1]).map(k => k.map(([t, v]) => [t, +v.toFixed(1)]))));
