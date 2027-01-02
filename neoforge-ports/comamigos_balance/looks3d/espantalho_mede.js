// Measures every clip, frame by frame: scythe, sickles or arms through him, feet that slide or do not reach, what goes under the ground,
// anything that jumps. usage: node espantalho_mede.js <page.html> [clip]
const fs = require('fs'), vm = require('vm'), path = require('path');
const data = JSON.parse(fs.readFileSync(process.argv[2], 'utf8').match(/id="dados">(.*?)<\/script>/s)[1]);
vm.runInThisContext(['motor.js', 'espantalho_anim.js', 'espantalho_foice.js'].map(f => fs.readFileSync(path.join(__dirname, f), 'utf8')).join('\n') + '\nObject.assign(globalThis, { V, M, clamp, Rig, Nets, Hang, CLIPS, pose });');
Rig.load(data); Nets.load(data, Rig.names);
const near = (p, a, b) => { const ab = V.sub(b, a), t = clamp(V.dot(V.sub(p, a), ab) / (V.dot(ab, ab) || 1), 0, 1); return V.len(V.sub(p, V.add(a, V.mul(ab, t)))); };
const NAME = { hips: 'quadril', belly: 'cintura', chest: 'peito', head: 'cabeça', thL: 'coxa E', thR: 'coxa D', shL: 'canela E', shR: 'estaca', upL: 'braço E', upR: 'braço D', foL: 'antebraço E', foR: 'antebraço D' };
const along = (a, b, n) => Array.from({ length: n + 1 }, (_, i) => V.mix(a, b, i / n));
const shaft = along(Rig.shaft[0], Rig.shaft[1], 22), blade = Rig.blade.slice(1).concat([Rig.blade[0]]), claws = Rig.claws.flatMap(q => [q, V.mix(q, Rig.piv.haL, 0.45)]), brim = Array.from({ length: 12 }, (_, i) => { const a = i * Math.PI / 6; return [21 * Math.sin(a) - 2, 118 - 5 * Math.abs(Math.sin(a)), 24 + 20 * Math.cos(a)]; });
for (const n in CLIPS) {
  if (process.argv[3] && process.argv[3] !== n) continue;
  const c = CLIPS[n], worst = {}, note = (k, v, t) => { if (!worst[k] || v > worst[k][0]) worst[k] = [v, t]; }; let prev = null, ready = false;
  for (let i = 0; i <= c.dur * 120; i++) {
    const t = i / 120, P = pose(n, t); if (P.some > 0.02) break; const B = Rig.solve(P); if (!ready) { Hang.reset(B); ready = true; } Hang.step(B, P, 1 / 120, [13, 0, -18]); if (i % 2) continue;
    const under = (P.y || 0) < -3, solid = Rig.solid.filter(q => q[0] !== 'scythe').map(([b, p, q, r]) => [b, M.at(B[b], p), M.at(B[b], q), r]), test = (who, pts, skip, slack) => { for (const [b, p, q, r] of solid) if (!skip.includes(b)) for (const [x, k] of pts) { const d = r + k - near(x, p, q); if (d > slack) note(who + ' x ' + NAME[b], d, t); } };
    const sh = shaft.map(p => M.at(B.scythe, p)), bl = blade.map(p => M.at(B.scythe, p)); test('cabo', sh.map(p => [p, 1.6]), ['foR', 'upR'], 1.5); test('cabo', sh.slice(0, 4).concat(sh.slice(13)).map(p => [p, 1.6]), ['foL', 'hips', 'belly', 'chest', 'head', 'thL', 'thR', 'shL', 'shR', 'upL'], 1.5); test('lâmina', bl.map(p => [p, 2]), [], 1.5);
    for (const p of sh) for (const q of brim) if (V.len(V.sub(p, M.at(B.head, q))) < 4) note('cabo x chapéu', 4 - V.len(V.sub(p, M.at(B.head, q))), t);
    const cl = claws.map(p => M.at(B.haL, p)); test('foices da mão', cl.map(p => [p, 1]), ['foL', 'upL'], 1.5); for (const a of cl) for (const q of brim) { const d = V.len(V.sub(a, M.at(B.head, q))); if (d < 5) note('foices da mão x chapéu', 5 - d, t); } for (const a of cl) { const d = Math.min(...sh.slice(1).map((q, j) => near(a, q, sh[j]))); if (d < 3) note('foices x cabo', 3 - d, t); }
    for (const k of ['L', 'R']) { test('antebraço ' + (k === 'L' ? 'E' : 'D'), [0.3, 0.65, 1].map(q => [V.mix(M.at(B['fo' + k], Rig.piv['fo' + k]), M.at(B['ha' + k], Rig.piv['ha' + k]), q), 3.6]), ['fo' + k, 'up' + k], 2); const e = M.at(B['fo' + k], Rig.piv['fo' + k]); for (const q of brim) { const d = V.len(V.sub(M.at(B['ha' + k], Rig.piv['ha' + k]), M.at(B.head, q))); if (d < 7) note('mão ' + k + ' x chapéu', 7 - d, t); } }
    if (!under) { for (const p of sh) if (p[1] < 1) note('cabo no chão', 1 - p[1], t); for (const p of bl) if (p[1] < 0) note('lâmina no chão', -p[1], t); for (const p of cl) if (p[1] < 0) note('mão no chão', -p[1], t); for (const k of ['L', 'R']) { const j = M.at(B['sh' + k], Rig.piv['sh' + k]); if (j[1] < 3.5) note('joelho ' + k + ' no chão', 3.5 - j[1], t); } }
    const reach = V.len(V.sub(M.at(B.haR, Rig.piv.haR), M.at(B.chest, Rig.limb.aR.H))); const want = V.sub(M.at(B.haR, Rig.grip), M.at(B.scythe, Rig.piv.scythe)); if (!(P.voa > 0) && V.len(want) > 1) note('mão solta da foice', V.len(want), t);
    const now = { hL: M.at(B.haL, Rig.piv.haL), hR: M.at(B.haR, Rig.piv.haR), eL: M.at(B.foL, Rig.piv.foL), eR: M.at(B.foR, Rig.piv.foR), kL: M.at(B.shL, Rig.piv.shL), kR: M.at(B.shR, Rig.piv.shR), nose: M.at(B.head, [0, 105, 38]), tipS: bl[3], sR: M.at(B.shR, Rig.tip), sL: M.at(B.ftL, [Rig.piv.ftL[0], 0, Rig.piv.ftL[2]]) };
    const spin = P.gi && Math.abs(P.gi) > 0.5; for (const [k, p, y] of [['R', now.sR, P.Ry || 0], ['L', now.sL, P.Ly || 0]]) { now['y' + k] = y; if (under) continue; if (p[1] - y - Math.max(0, P.y || 0) > 1.2) note('pé ' + k + ' não alcança', p[1] - y, t); if (prev && !c.chao && !spin && !P.solto && y < 0.1 && prev['y' + k] < 0.1) { const d = Math.hypot(p[0] - prev['s' + k][0], p[2] - prev['s' + k][2]) * 60; if (d > 12) note('pé ' + k + ' escorrega', d, t); } }
    if (prev && !spin && !under) for (const [k, lim, w] of [['hL', 17, 'mão E salta'], ['hR', 17, 'mão D salta'], ['eL', 13, 'cotovelo E salta'], ['eR', 13, 'cotovelo D salta'], ['kL', 9, 'joelho E salta'], ['kR', 9, 'joelho D salta'], ['nose', 12, 'cabeça salta'], ['tipS', 62, 'lâmina salta']]) { const d = V.len(V.sub(now[k], prev[k])); if (d > lim && !(P.voa > 0 && k === 'tipS')) note(w, d, t); }
    prev = now;
  }
  console.log((c.nome + ' ').padEnd(17), '|', Object.keys(worst).length ? Object.entries(worst).map(([k, [v, t]]) => k + ' ' + v.toFixed(1) + ' (' + t.toFixed(2) + ')').join(' | ') : 'limpo');
}
