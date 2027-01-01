// Measures every clip, frame by frame: antlers, head or tail through him or the ground, feet that slide or do not reach, joints under the
// ground, anything that jumps. usage: node coroado_mede.js <page.html> [clip]
const fs = require('fs'), vm = require('vm'), path = require('path');
const data = JSON.parse(fs.readFileSync(process.argv[2], 'utf8').match(/id="dados">(.*?)<\/script>/s)[1]);
vm.runInThisContext(['motor.js', 'coroado_anim.js'].map(f => fs.readFileSync(path.join(__dirname, f), 'utf8')).join('\n') + '\nObject.assign(globalThis, { V, M, clamp, Rig, Nets, Hang, CLIPS, pose });');
Rig.load(data); Nets.load(data, Rig.names);
const near = (p, a, b) => { const ab = V.sub(b, a), t = clamp(V.dot(V.sub(p, a), ab) / (V.dot(ab, ab) || 1), 0, 1); return V.len(V.sub(p, V.add(a, V.mul(ab, t)))); };
const NAME = { hips: 'quadril', loin: 'lombo', chest: 'peito', neck1: 'pescoço', neck2: 'nuca', head: 'cabeça', upFL: 'braço E', upFR: 'braço D', loFL: 'antebraço E', loFR: 'antebraço D', upHL: 'coxa E', upHR: 'coxa D', loHL: 'canela E', loHR: 'canela D' };
const horn = []; for (const b of Rig.horns) for (let i = 1; i < b.length; i++) for (const t of [0, 0.5]) horn.push(V.mix(b[i], b[i - 1], t)); horn.push(...Rig.tines);
const snout = [[0, 64, 71], [3, 62, 66], [-3, 62, 66], [0, 80, 46]], chin = [[0, 57.5, 62], [0, 60, 54]];
for (const n in CLIPS) {
  if (process.argv[3] && process.argv[3] !== n) continue;
  const c = CLIPS[n], worst = {}, note = (k, v, t) => { if (!worst[k] || v > worst[k][0]) worst[k] = [v, t]; }; let prev = null, ready = false;
  for (let i = 0; i <= c.dur * 120; i++) {
    const t = i / 120, P = pose(n, t); if (P.some > 0.02) break; const B = Rig.solve(P); if (!ready) { Hang.reset(B); ready = true; } Hang.step(B, P, 1 / 120, [14, 0, -20]); if (i % 2) continue;
    const solid = Rig.solid.map(([b, p, q, r]) => [b, M.at(B[b], p), M.at(B[b], q), r]);
    const test = (who, pts, skip, slack) => { for (const [b, p, q, r] of solid) if (!skip.includes(b)) for (const [x, k] of pts) { const d = r + k - near(x, p, q); if (d > slack) note(who + ' x ' + NAME[b], d, t); } };
    const H = horn.map(p => M.at(B.head, p)); test('chifre', H.map(p => [p, 1]), ['head', 'neck2', 'neck1'], 1.5); for (const p of H) if (p[1] < 0.5) note('chifre no chão', -p[1], t);
    const S = snout.map(p => M.at(B.head, p)).concat(chin.map(p => M.at(B.jaw, p))); test('focinho', S.map(p => [p, 1.5]), ['head', 'neck2', 'neck1'], 1.5); for (const p of S) if (p[1] < 1) note('focinho no chão', 1 - p[1], t);
    for (let j = 1; j < 5; j++) { const p = M.at(B['tail' + j], Rig.piv['tail' + j]); if (p[1] < 2) note('cauda no chão', 2 - p[1], t); if (j > 1) test('cauda', [[p, 1.2]], ['hips'], 1); } const tip = M.at(B.tail4, [0, 28, -74]); if (tip[1] < 1) note('ponta da cauda no chão', 1 - tip[1], t);
    for (const [b, p, q, r] of solid) if (['hips', 'loin', 'chest'].includes(b)) for (const x of [p, q]) if (x[1] - r < -1) note(NAME[b] + ' no chão', r - x[1], t);
    const now = {};
    for (const k in Rig.limb) {
      const f = Rig.foot[k], lo = M.at(B['lo' + k], Rig.piv['lo' + k]); if (lo[1] < 3.5) note('cotovelo/joelho ' + k + ' enterrado', 3.5 - lo[1], t); now['j' + k] = lo; now['w' + k] = M.at(B['pa' + k], f.an);
      const sole = [f.toe, f.heel].map(p => M.at(B['pa' + k], p)), low = Math.min(sole[0][1], sole[1][1]), y = P[k + 'y'] || 0, b = P[k + 'b'] || 0; if (low < -1.2) note('pata ' + k + ' enterrada', -low, t);
      if (b < 0.02 && y < 0.1) { if (low > 1) note('pata ' + k + ' não alcança', low, t); const p = sole[sole[0][1] < sole[1][1] ? 0 : 1], q = prev && prev['s' + k]; now['s' + k] = sole; if (q && !c.chao && !(n === 'investida' && t < 3.7)) { const d = Math.min(Math.hypot(sole[0][0] - q[0][0], sole[0][2] - q[0][2]), Math.hypot(sole[1][0] - q[1][0], sole[1][2] - q[1][2])) * 60; if (d > 14) note('pata ' + k + ' escorrega', d, t); } }
    }
    now.nose = M.at(B.head, snout[0]); now.tail = tip; now.horn = H[6];
    if (prev) for (const [q, lim, w] of [['nose', 17, 'focinho salta'], ['horn', 26, 'galhada salta'], ['tail', 24, 'cauda salta'], ...Object.keys(Rig.limb).flatMap(l => [['j' + l, n === 'investida' ? 15 : 10, 'junta ' + l + ' salta'], ['w' + l, 18, 'pulso ' + l + ' salta']])]) { const d = V.len(V.sub(now[q], prev[q])); if (d > lim) note(w, d, t); }
    prev = now;
  }
  console.log((c.nome + ' ').padEnd(17), '|', Object.keys(worst).length ? Object.entries(worst).map(([k, [v, t]]) => k + ' ' + v.toFixed(1) + ' (' + t.toFixed(2) + ')').join(' | ') : 'limpo');
}
