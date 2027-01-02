// Measures every clip of a last guardian, frame by frame: what goes through him, hands that do not reach, what goes under the ground, feet that slide, anything that jumps.
// usage: node ultimos_mede.js <page.html> [clip]. What is particular to one of them is in his own anim file (Rig.mede).
const fs = require('fs'), vm = require('vm'), path = require('path');
const data = JSON.parse(fs.readFileSync(process.argv[2], 'utf8').match(/id="dados">(.*?)<\/script>/s)[1]);
vm.runInThisContext(['motor.js', 'ultimos_motor.js', ...(data.anim || [data.quem + '_anim.js'])].map(f => fs.readFileSync(path.join(__dirname, f), 'utf8')).join('\n') + '\nObject.assign(globalThis, { V, M, clamp, rad, Rig, Nets, Hang, CLIPS, pose, raw });');
Rig.load(data); Nets.load(data, Rig.names);
const near = (p, a, b) => { const ab = V.sub(b, a), t = clamp(V.dot(V.sub(p, a), ab) / (V.dot(ab, ab) || 1), 0, 1); return V.len(V.sub(p, V.add(a, V.mul(ab, t)))); };
const NAME = { hips: 'quadril', belly: 'cintura', chest: 'peito', head: 'cabeça', thL: 'coxa E', thR: 'coxa D', shL: 'canela E', shR: 'canela D', upL: 'braço E', upR: 'braço D', foL: 'antebraço E', foR: 'antebraço D' };
const WATCH = [['haL', 24, 'mão E salta'], ['haR', 24, 'mão D salta'], ['foL', 18, 'cotovelo E salta'], ['foR', 18, 'cotovelo D salta'], ['head', 15, 'cabeça salta'], ['shL', 16, 'joelho E salta'], ['shR', 16, 'joelho D salta'],
  ['maR', 30, 'punho D salta'], ['maL', 30, 'punho E salta'], ['anR', 22, 'cotovelo D salta'], ['anL', 22, 'cotovelo E salta'], ['cara', 14, 'cara salta'], ['base', 16, 'bigorna salta'], ['palmaR', 30, 'mão D salta'], ['palmaL', 30, 'mão E salta'], ['olho', 20, 'olho salta']];
for (const n in CLIPS) {
  if (process.argv[3] && process.argv[3] !== n) continue;
  const c = CLIPS[n], worst = {}, note = (k, v, t) => { const w = worst[k] = worst[k] || [0, 0, 0]; w[2]++; if (v > w[0]) { w[0] = v; w[1] = t; } }; let prev = null, ready = false;
  for (let i = 0; i <= c.dur * 120; i++) {
    const t = i / 120, P = pose(n, t); if (P.some > 0.02) break; const B = Rig.solve(P); if (!ready) { Hang.reset(B); ready = true; } Hang.step(B, P, 1 / 120, [20, 0, -12]); if (i % 2) continue; for (const k in B) if (B[k] && B[k].t && B[k].t.some(Number.isNaN)) note('NaN ' + k, 99, t);
    const solid = Rig.solid.map(([b, p, q, r]) => [b, M.at(B[b], p), M.at(B[b], q), r]), test = (who, pts, only, k, slack) => { for (const [b, p, q, r] of solid) if (only.includes(b)) for (const x of pts) { const d = r + k - near(x, p, q); if (d > slack) note(who + ' x ' + (NAME[b] || b), d, t); } };
    if (Rig.mede) Rig.mede(B, P, t, { note, solid, test, near, c, prev });
    const now = {}; for (const [k] of WATCH) if (B[k]) now[k] = M.at(B[k], k === 'head' ? V.add(Rig.piv[k], [0, 6, 8]) : Rig.piv[k]);
    for (const k of ['L', 'R']) if (B['ft' + k]) { const p = Rig.piv['ft' + k], f = now['f' + k] = M.at(B['ft' + k], [p[0], 0, p[2]]); if (f[1] < -3) note('pé no chão', -f[1], t); const q = prev && prev['f' + k]; if (!c.chao && q && f[1] < 0.5 && q[1] < 0.5) { const d = Math.hypot(f[0] - q[0], f[2] - q[2]) * 60; if (d > 16) note('pé ' + k + ' escorrega', d, t); } }
    if (prev) for (const [k, lim, w] of WATCH) if (now[k] && prev[k]) { const d = V.len(V.sub(now[k], prev[k])); if (d > lim) note(w, d, t); } prev = now;
  }
  console.log((c.nome + ' ').padEnd(20), '|', Object.keys(worst).length ? Object.entries(worst).map(([k, [v, t, q]]) => k + ' ' + v.toFixed(1) + ' (' + t.toFixed(2) + (q > 1 ? ', ' + q + 'x' : '') + ')').join(' | ') : 'limpo');
}
