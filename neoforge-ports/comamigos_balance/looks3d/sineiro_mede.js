// Measures every clip, frame by frame: does the tongue, the chain or an arm go through him, do feet or bell sink, do planted feet slide,
// does a hand miss what it should reach, does anything jump. usage: node sineiro_mede.js <page.html> [clip]
const fs = require('fs'), vm = require('vm'), path = require('path');
const data = JSON.parse(fs.readFileSync(process.argv[2], 'utf8').match(/id="dados">(.*?)<\/script>/s)[1]);
vm.runInThisContext(['motor.js', 'sineiro_anim.js'].map(f => fs.readFileSync(path.join(__dirname, f), 'utf8')).join('\n') + '\nObject.assign(globalThis, { V, M, clamp, Rig, Nets, Hang, CLIPS, pose });');
Rig.load(data); Nets.load(data, Rig.names);
const near = (p, a, b) => { const ab = V.sub(b, a), t = clamp(V.dot(V.sub(p, a), ab) / (V.dot(ab, ab) || 1), 0, 1); return V.len(V.sub(p, V.add(a, V.mul(ab, t)))); };
const NAME = { body: 'quadril', belly: 'barriga', chest: 'peito', head: 'cabeça', thL: 'coxa E', thR: 'coxa D', shL: 'canela E', shR: 'canela D', upL: 'braço E', upR: 'braço D', foL: 'antebraço E', foR: 'antebraço D' };
for (const n in CLIPS) {
  if (process.argv[3] && process.argv[3] !== n) continue;
  const c = CLIPS[n], worst = {}, note = (k, v, t) => { if (!worst[k] || v > worst[k][0]) worst[k] = [v, t]; }; let prev = null, most = 0, ready = false;
  for (let i = 0; i <= c.dur * 120; i++) {
    const t = i / 120, P = pose(n, t); if (P.some > 0.15) break; const B = Rig.solve(P); if (!ready) { Hang.reset(B, P); ready = true; } Hang.step(B, P, 1 / 120, [14, 0, -20]); most = Math.max(most, Hang.a); if (i % 2) continue;
    const solid = Rig.solid.map(([b, p, q, r]) => [b, M.at(B[b], p), M.at(B[b], q), r]);
    const test = (who, pts, skip, slack) => { for (const [b, p, q, r] of solid) if (!skip.includes(b)) for (const [x, k] of pts) { const d = r + k - near(x, p, q); if (d > slack) note(who + ' x ' + NAME[b], d, t); } };
    test('badalo', [[B.ball, 7.5], [B.ring, 1.5]], [], 1.5);
    test('corrente', Hang.p.slice(2, -1).map(p => [p, 0.8]), ['foR', 'upR', 'foL'], 1.5);
    const arm = k => [0.35, 0.7, 1].map(q => [V.mix(M.at(B['fo' + k], Rig.piv['fo' + k]), M.at(B['ha' + k], Rig.piv['ha' + k]), q), 4.5]);
    test('antebraço E', arm('L'), ['foL', 'upL', 'chest', 'belly'], 3.5); test('antebraço D', arm('R'), ['foR', 'upR', 'chest', 'belly'], 3.5);
    for (const k of ['L', 'R']) { const h = M.at(B['ha' + k], Rig.piv['ha' + k]); if (h[1] < 2.5) note('mão ' + k + ' enterrada', 2.5 - h[1], t); const kn = M.at(B['sh' + k], Rig.piv['sh' + k]); if (kn[1] < 3) note('joelho ' + k + ' enterrado', 3 - kn[1], t); }
    const lip = M.at(B.bell, Rig.sino.lip), e = M.rv(B.bell.r, [0, -Rig.sino.ax[2], Rig.sino.ax[1]]), low = lip[1] - 24 * Math.hypot(M.rv(B.bell.r, [1, 0, 0])[1], e[1]); if (low < -5) note('sino enterrado', -low, t);
    const off = V.len(V.sub(B.ring, B.hold)); if (off > Rig.chain + 0.5) note('corrente esticada', off - Rig.chain, t);
    const now = { ball: B.ball, hL: M.at(B.haL, Rig.piv.haL), hR: M.at(B.haR, Rig.piv.haR), eL: M.at(B.foL, Rig.piv.foL), eR: M.at(B.foR, Rig.piv.foR), kL: M.at(B.shL, Rig.piv.shL), kR: M.at(B.shR, Rig.piv.shR) };
    for (const k of ['L', 'R']) { const a = Rig.piv['ft' + k], p = M.at(B['ft' + k], [a[0], 0, a[2] + 1]); now['f' + k] = p; now['y' + k] = P[k + 'y'] || 0; if (p[1] - now['y' + k] > 1) note('pé ' + k + ' não alcança o chão', p[1] - now['y' + k], t); if (prev && !c.chao && now['y' + k] < 0.1 && prev['y' + k] < 0.1) { const d = Math.hypot(p[0] - prev['f' + k][0], p[2] - prev['f' + k][2]) * 60; if (d > 10) note('pé ' + k + ' escorrega', d, t); } }
    if (prev) for (const [k, lim, w] of [['ball', 34, 'badalo salta'], ['hL', 17, 'mão E salta'], ['hR', 17, 'mão D salta'], ['eL', 12, 'cotovelo E salta'], ['eR', 12, 'cotovelo D salta'], ['kL', 9, 'joelho E salta'], ['kR', 9, 'joelho D salta']]) { const d = V.len(V.sub(now[k], prev[k])); if (d > lim) note(w, d, t); }
    prev = now;
  }
  console.log((c.nome + ' ').padEnd(17), 'sino abre ' + most.toFixed(0) + '°', '|', Object.keys(worst).length ? Object.entries(worst).map(([k, [v, t]]) => k + ' ' + v.toFixed(1) + ' (' + t.toFixed(2) + ')').join(' | ') : 'limpo');
}
