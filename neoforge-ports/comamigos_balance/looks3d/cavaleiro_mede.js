// Measures every clip, frame by frame: does the weapon or the shield go through the body, do hooves or blade sink in the ground,
// do planted hooves slide, does a hand lose the weapon. usage: node cavaleiro_mede.js <page.html>
const fs = require('fs'), vm = require('vm'), path = require('path');
const html = fs.readFileSync(process.argv[2], 'utf8'), data = JSON.parse(html.match(/id="dados">(.*?)<\/script>/s)[1]);
const read = f => fs.readFileSync(path.join(__dirname, f), 'utf8'), pe = !!data.pe;
vm.runInThisContext(['cavaleiro_anim.js', 'andante_anim.js'].map(read).join(`\n${pe ? 'Rig.pe = true;' : ''}\n`) + '\nObject.assign(globalThis, { Rig, Cloth, CLIPS, M, V, pose });');
Rig.load(data);
const BODY = [['barriga', 'body', [0, 28.5, -8], [0, 28, 15], 8.2], ['garupa', 'rump', [0, 29.5, -18], [0, 28.5, -8], 8.2], ['pescoço', 'neck1', [0, 35, 17], [0, 42, 21], 4.6], ['pescoço', 'neck2', [0, 42, 21], [0, 50, 25], 3.8], ['cabeça do cavalo', 'hhead', [0, 51, 26], [0, 41, 38], 3.4],
['peito', 'chest', [0, 47, -3], [0, 53, -3], 6.2], ['elmo', 'head', [0, 62, -2], [0, 67, -2], 4.4], ['perna', 'thR', [-6, 38, -1], [-11, 33.5, 8.5], 2.8], ['perna', 'shR', [-11.5, 31, 8.6], [-11.8, 20, 6.4], 2.2], ...(pe ? [['quadril', 'seat', [0, 32, -3], [0, 42, -3], 6.0], ['coxa E', 'thL', [5.4, 38, -2], [11.2, 33.4, 9], 3.2], ['canela E', 'shL', [11.3, 32, 9], [11.8, 20, 6.4], 2.4]] : [])].filter(b => Rig.ix[b[1]] !== undefined);
const PES = pe ? ['pL', 'pR'] : ['FL', 'FR', 'HL', 'HR'], sola = (B, q) => pe ? M.at(B['ft' + q[1]], [Rig.piv['ft' + q[1]][0], 15, Rig.piv['ft' + q[1]][2] + 5]) : M.at(B['f' + q], [Rig.piv['f' + q][0], 0, Rig.piv['f' + q][2] + 1]);
function gap(p, a, b) { const ab = V.sub(b, a), t = Math.min(1, Math.max(0, V.dot(V.sub(p, a), ab) / V.dot(ab, ab))); return V.len(V.sub(p, V.add(a, V.mul(ab, t)))); }
const arma = []; for (let h = -40; h <= 52; h += 2) arma.push([0, 46 + h, 0, 1.2]); for (const [h, a] of [[24, 9], [28, 11], [31, 12], [36, 11], [41, 9], [30, -9]]) arma.push([0, 46 + h, a, 0.5]);
const shield = []; for (let y = 24; y <= 53; y += 3) for (let z = -6; z <= 10; z += 4) shield.push([17.2, y, z, 0.8]);
for (const n in CLIPS) {
  const c = CLIPS[n], worst = {}, note = (k, v, t) => { if (!worst[k] || v > worst[k][0]) worst[k] = [v, t]; }; let prev = null;
  for (let t = 0; t <= c.dur; t += 1 / 60) {
    const P = pose(n, t); if (P.some > 0.2) break; const B = Rig.solve(P);
    for (const [who, pts, bone] of [['arma', arma, 'arma'], ['escudo', shield, 'esc']]) for (const q of pts) { const p = M.at(B[bone], q); if (who === 'arma' && -p[1] - (P.crava || 0) > 2) note('arma enterrada', -p[1], t); for (const [name, b, a, e, r] of BODY) { const d = r + q[3] - gap(p, M.at(B[b], a), M.at(B[b], e)); if (d > 1) note(who + ' x ' + name, d, t); } }
    const held = (() => { const h = M.at(B.foR, Rig.limb.aR.F); return gap(h, M.at(B.arma, [0, 5, 0]), M.at(B.arma, [0, 70, 0])); })(); if (held > 0.8) note('mão longe da arma', held, t);
    const tip = M.at(B.arma, [0, 98, 0]), el = B.foR.t; if (prev && prev.tip) { const a = V.len(V.sub(tip, prev.tip)); if (a > 30) note('ponta salta', a, t); const e = V.len(V.sub(M.at(B.esc, [17, 40, 2]), prev.sh)); if (e > 9) note('escudo salta', e, t); }
    const now = { tip, sh: M.at(B.esc, [17, 40, 2]) }; for (const l of PES) { const p = V.sub(sola(B, l), [0, pe ? P.y || 0 : 0, 0]); now[l] = p; if (p[1] < -0.8) note('casco enterrado ' + l, -p[1], t); const wanted = (P[l + 'y'] || 0) * (1 - (P[l + 'b'] || 0)); if (!(P[l + 'b'] > 0) && p[1] - wanted > 1) note('casco fora do chão ' + l, p[1] - wanted, t); if (prev && !c.chao && n !== 'investida' && !(P[l + 'b'] > 0) && wanted < 0.1 && prev.y[l] < 0.1) { const d = Math.hypot(p[0] - prev[l][0], p[2] - prev[l][2]) * 60; if (d > 14) note('casco escorrega ' + l, d, t); } (now.y = now.y || {})[l] = wanted; } prev = now;
  }
  console.log(c.nome.padEnd(16), Object.keys(worst).length ? Object.entries(worst).map(([k, [v, t]]) => k + ' ' + v.toFixed(1) + ' (' + t.toFixed(2) + 's)').join(' | ') : 'limpo');
}
