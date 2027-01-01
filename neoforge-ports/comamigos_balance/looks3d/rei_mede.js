// Measures every clip, frame by frame: sword or arms through him, hands that do not reach, what goes under the ground, feet and hands that slide, anything that jumps.
// usage: node rei_mede.js <page.html> [clip]
const fs = require('fs'), vm = require('vm'), path = require('path');
const data = JSON.parse(fs.readFileSync(process.argv[2], 'utf8').match(/id="dados">(.*?)<\/script>/s)[1]);
vm.runInThisContext(['motor.js', 'rei_anim.js'].map(f => fs.readFileSync(path.join(__dirname, f), 'utf8')).join('\n') + '\nObject.assign(globalThis, { V, M, clamp, Rig, Nets, Hang, CLIPS, pose });');
Rig.load(data); Nets.load(data, Rig.names);
const near = (p, a, b) => { const ab = V.sub(b, a), t = clamp(V.dot(V.sub(p, a), ab) / (V.dot(ab, ab) || 1), 0, 1); return V.len(V.sub(p, V.add(a, V.mul(ab, t)))); };
const NAME = { hips: 'quadril', belly: 'cintura', chest: 'peito', head: 'cabeça', legs: 'pernas', litter: 'andor', upL: 'braço E', upR: 'braço D', foL: 'antebraço E', foR: 'antebraço D' };
const blade = Array.from({ length: 24 }, (_, i) => [0, 4 + 94 * i / 23, 0]), halo = Array.from({ length: 11 }, (_, i) => { const a = -2.1 + 0.42 * i; return [17 * Math.sin(a), 111.5 + 17 * Math.cos(a), 10]; });
for (const n in CLIPS) {
  if (process.argv[3] && process.argv[3] !== n) continue;
  const c = CLIPS[n], worst = {}, note = (k, v, t) => { if (!worst[k] || v > worst[k][0]) worst[k] = [v, t]; }; let prev = null, ready = false;
  for (let i = 0; i <= c.dur * 120; i++) {
    const t = i / 120, P = pose(n, t); if (P.some > 0.02) break; const B = Rig.solve(P); if (!ready) { Hang.reset(B); ready = true; } Hang.step(B, P, 1 / 120, [20, 0, -12]); if (i % 2) continue; for (const k in B) if (B[k].t && B[k].t.some(Number.isNaN)) { note('NaN ' + k, 99, t); }
    const solid = Rig.solid.map(([b, p, q, r]) => [b, M.at(B[b], p), M.at(B[b], q), r]), test = (who, pts, skip, k, slack) => { for (const [b, p, q, r] of solid) if (!skip.includes(b) && !(b === 'litter' && P.leito > 0.5)) for (const x of pts) { const d = r + k - near(x, p, q); if (d > slack) note(who + ' x ' + NAME[b], d, t); } };
    const sw = blade.map(p => M.at(B.sword, p)); test('espada', sw.slice(8), [], 2, 1.5); for (const p of sw.slice(8)) for (const q of halo) { const d = 4 - V.len(V.sub(p, M.at(B.head, q))); if (d > 0) note('espada x coroa', d, t); }
    for (const k of ['L', 'R']) { const e = M.at(B['fo' + k], Rig.piv['fo' + k]), h = M.at(B['ha' + k], Rig.piv['ha' + k]); test('antebraço ' + (k === 'L' ? 'E' : 'D'), [0.3, 0.65, 1].map(q => V.mix(e, h, q)), ['fo' + k, 'up' + k, 'litter'], 3.6, 2); for (const q of halo) { const d = 6 - V.len(V.sub(h, M.at(B.head, q))); if (d > 0) note('mão ' + k + ' x coroa', d, t); } if (h[1] < 2) note('mão ' + k + ' no chão', 2 - h[1], t); if (e[1] < 3) note('cotovelo ' + k + ' no chão', 3 - e[1], t); }
    for (const p of sw) if (p[1] < 0.5) note('espada no chão', 0.5 - p[1], t);
    const want = V.sub(M.at(B.haR, Rig.grip), M.at(B.sword, Rig.piv.sword)); if (!(P.larga > 0) && V.len(want) > 1) note('mão solta da espada', V.len(want), t);
    for (const [b, p] of [['chest', [0, 79, 9]], ['head', [0, 98, 26]], ['legs', [14, 58, 12]], ['legs', [-14, 58, 12]], ['hips', [0, 56, -9]]]) { const y = M.at(B[b], p)[1]; if (y < 0) note((NAME[b]) + ' no chão', -y, t); }
    const spin = P.gi && Math.abs(P.gi) > 0.5, now = { hL: M.at(B.haL, Rig.piv.haL), hR: M.at(B.haR, Rig.piv.haR), eL: M.at(B.foL, Rig.piv.foL), eR: M.at(B.foR, Rig.piv.foR), nose: M.at(B.head, [0, 105, 28]), tip: sw[23] };
    if (!(P.leito > 0.5)) for (const [q, , s] of data.carro) for (const k of ['a', 'b']) { const a = M.at(B['ft' + q + k], [Rig.piv['ft' + q + k][0], 0, Rig.piv['ft' + q + k][2] + 1]); now['f' + q + k] = a; if (a[1] < -2 && !(P.m0 > 0)) note('pé no chão', -a[1], t); const d = prev && prev['f' + q + k] ? Math.hypot(a[0] - prev['f' + q + k][0], a[2] - prev['f' + q + k][2]) * 60 : 0; if (!c.chao && !spin && a[1] < 0.5 && prev && prev['f' + q + k][1] < 0.5 && d > 14 && !(P.m0 > 0)) note('pé escorrega', d, t); }
    if (prev && !spin) for (const [k, lim, w] of [['hL', 19, 'mão E salta'], ['hR', 19, 'mão D salta'], ['eL', 15, 'cotovelo E salta'], ['eR', 15, 'cotovelo D salta'], ['nose', 13, 'cabeça salta'], ['tip', 66, 'ponta salta']]) { const d = V.len(V.sub(now[k], prev[k])); if (d > lim && !(P.larga > 0 && k === 'tip')) note(w, d, t); }
    prev = now;
  }
  console.log((c.nome + ' ').padEnd(20), '|', Object.keys(worst).length ? Object.entries(worst).map(([k, [v, t]]) => k + ' ' + v.toFixed(1) + ' (' + t.toFixed(2) + ')').join(' | ') : 'limpo');
}
