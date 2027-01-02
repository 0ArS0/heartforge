// Only for looking: what flies and shines when Vareth does what he does.
Rig.faz = (kind, B, arg, x, q) => {
  const k = typeof arg === 'number' ? arg : 1, t = [B.ponta[0], 0, B.ponta[2]], meio = V.mix(B.ponta, B.raiz, 0.4), { S, put, dust, sparks, stones, ring, print, quake, flash, rnd } = q;
  if (kind === 'crava') { dust(t, 1.3 * k); sparks([t[0], 2, t[2]], 26 * k, 170); print(t[0], t[2], 11, 1); ring(t[0], t[2], 0.5 * k, 120, 0.6); quake(3.5 * k); flash([t[0], 10, t[2]], 0.7); }
  if (kind === 'racha') { const d = V.norm([B.fio[0], 0, B.fio[2]]); for (let i = 0; i < 7; i++) { const p = V.add(t, V.mul(d, -50 + i * 17)); dust(p, 0.55 * k); print(p[0], p[2], 8 + 4 * k, 1); } sparks([t[0], 2, t[2]], 44 * k, 210); stones([t[0], 3, t[2]], 18 * k, 170); ring(t[0], t[2], 1.1 * k, 230, 0.9); quake(6 * k); flash([t[0], 14, t[2]], 1.1 * k); }
  if (kind === 'risca') sparks([t[0], 1, t[2]], 14 * k, 90);
  if (kind === 'apara') { sparks(meio, 34 * k, 190); flash(meio, 1.1 * k); quake(2.6 * k); S.stop = Math.max(S.stop, 0.06); }
  if (kind === 'estala') { const c = B.fogo; for (let i = 0; i < 26 * k; i++) put({ p: V.add(c, [rnd(-9, 9), rnd(-12, 12), rnd(-2, 7)]), v: [rnd(-60, 60), rnd(-10, 90), rnd(0, 90)], g: 380, d: 0.99, s: rnd(0.6, 1.8), life: rnd(0.4, 1.0), a: 1, c: Math.random() < 0.5 ? [2.6, 1.0, 0.25] : [0.05, 0.055, 0.07] }); flash(c, 0.9 * k); quake(2.2 * k); }
  if (kind === 'quebra') { const c = M.at(B.chest, Rig.piv.ombL); for (let i = 0; i < 40; i++) put({ p: V.add(c, [rnd(-5, 7), rnd(-5, 6), rnd(-6, 6)]), v: [rnd(10, 130), rnd(10, 130), rnd(-70, 70)], g: 400, d: 0.992, s: rnd(0.8, 2.6), life: rnd(0.7, 1.5), a: 1, c: Math.random() < 0.7 ? [0.05, 0.055, 0.07] : [0.16, 0.10, 0.04] }); sparks(c, 26, 170); flash(c, 1.2); quake(5); }
  if (kind === 'estoura') { const c = B.fogo; for (let i = 0; i < 90; i++) { const d = V.norm([rnd(-1, 1), rnd(-0.4, 1), rnd(-0.4, 1)]); put({ p: V.add(c, V.mul(d, 6)), v: V.mul(d, rnd(90, 260)), g: 90, d: 0.98, s: rnd(0.8, 2.2), life: rnd(0.5, 1.4), a: 1, c: [2.8, 1.0, 0.22] }); } ring(c[0], c[2], 2, 300, 1.1); q.wheel(q.low(c), 24, 22, 0.35, 150); flash(c, 3); quake(10); }
  if (kind === 'tira') { const c = M.at(B.haL, Rig.piv.haL); sparks(c, 60, 200); flash(c, 2.4); quake(4); S.stop = 0.05; if (typeof Arena !== 'undefined' && Arena.on) for (let i = 0; i < 26; i++) Arena.gota([c[0] + rnd(-8, 8), c[1], c[2] + rnd(-8, 8) + Arena.rolo], [rnd(-90, 90), rnd(20, 150), rnd(-90, 90)], rnd(0.9, 2)); }
  if (kind === 'martelada') { quake(8 * k); if (window.Arena && Arena.ev) Arena.ev('martelada', arg, q); }
};
// how hurt he is: in the whole fight it goes up by itself, and it can be chosen to see any blow in any state
Rig.estado = 0;
if (typeof document !== 'undefined') addEventListener('DOMContentLoaded', () => {
  const box = document.querySelectorAll('footer .linha')[1], b = document.createElement('button'), N = ['Inteiro', '90%: rachado', '80%: sem a ombreira', '70%: sangrando']; if (!box || !CLIPS.racha) return;
  b.textContent = 'Armadura: ' + N[0]; b.onclick = () => { Rig.manual = true; Rig.estado = (Rig.estado + 1) % 4; }; box.append(b); setInterval(() => { if (!Rig.manual && window.palco) { const s = palco.S; Rig.estado = s.demo === null ? Rig.estado : s.demo < 6 ? 0 : s.demo < 9 ? 1 : 0; } b.textContent = 'Armadura: ' + N[Rig.estado]; }, 200);
});
Rig.sempre = (S, B, P, h, q) => { // the point dragged over stone
  const p = B.ponta, v = S.pt ? V.len([p[0] - S.pt[0], 0, p[2] - S.pt[2]]) / h + (CLIPS[S.nome].chao || 0) : 0; S.pt = p;
  if (p[1] < 2.6 && v > 16 && Math.random() < Math.min(0.7, v / 160)) q.put({ p: [p[0], 1.2, p[2]], v: [q.rnd(-26, 26), q.rnd(14, 62), q.rnd(-26, 26) - 20], g: 300, d: 0.99, s: q.rnd(0.6, 1.3), life: q.rnd(0.2, 0.6), a: 1, c: [2.6, 1.3, 0.4] });
};
// ---- what only the second body does
{ const antes = Rig.faz, sempre = Rig.sempre, A = () => typeof Arena !== 'undefined' && Arena.on ? Arena : null, ACO = [0.17, 0.18, 0.22];
  const joga = (p, n, f) => { const a = A(); if (a) for (let i = 0; i < n; i++) a.peca({ meia: [rnd(2.5, 6), rnd(0.8, 1.6), rnd(3, 8)], cor: ACO, brasa: rnd(0.2, 1), dura: 9 }, V.add(p, [rnd(-9, 9), rnd(-9, 9), rnd(-7, 7)]), [rnd(-0.3, 1) * f, rnd(0.4, 1.3) * f, rnd(-0.7, 0.8) * f], [rnd(-500, 500), rnd(-500, 500), rnd(-500, 500)]); };
  const gota = (p, v, s) => { const a = A(); if (a) a.gota([p[0], p[1], p[2] + a.rolo], v, s); };
  Rig.faz = (kind, B, arg, x, q) => {
    antes(kind, B, arg, x, q); const k = typeof arg === 'number' ? arg : 1, { S, put, dust, sparks, ring, print, quake, flash } = q, p = Rig.onde(kind, B, arg, x), G = Rig.garras ? Rig.garras(B) : null;
    if (kind === 'rompe') { joga(p, 9 * k, 170); sparks(p, 30 * k, 190); for (let i = 0; i < 16 * k; i++) gota(p, [rnd(-90, 130), rnd(40, 190), rnd(-90, 110)], rnd(1, 2.2)); flash(p, 1.6 * k); quake(6 * k); S.stop = Math.max(S.stop, 0.05); }
    if (kind === 'arranca') { sparks(p, 40, 180); joga(p, 4, 120); for (let i = 0; i < 12; i++) gota(p, [rnd(-60, 90), rnd(20, 120), rnd(0, 90)], rnd(0.8, 1.6)); flash(p, 1.4); quake(5); }
    if (kind === 'rasga') { for (const g of G) { sparks(g, 9 * k, 150); if (g[1] < 12) print(g[0], g[2], 6, 1); } quake(3 * k); flash(p, 0.5 * k); }
    if (kind === 'esguicha') { const v = S.garra || [0, 0, 60]; for (let i = 0; i < 24 * k; i++) { const g = G[i % 4], u = rnd(0.25, 0.75); gota(g, [v[0] * u + rnd(-46, 46), v[1] * u * 0.6 + rnd(30, 130), v[2] * u + rnd(-30, 70)], rnd(0.9, 2.1)); } sparks(p, 8 * k, 90); flash(p, 0.5 * k); }
    if (kind === 'agarra') { quake(4); sparks(p, 12, 90); }
    if (kind === 'suga') { const de = S.nome === 'banquete' ? p : S.foe ? [S.foe.at[0], 22 + S.foe.y, S.foe.at[1]] : p; for (let i = 0; i < 30 * k; i++) { const a = V.add(de, [rnd(-9, 9), rnd(-12, 12), rnd(-9, 9)]), d = V.sub(B.fogo, a); put({ p: a, v: V.add(V.mul(d, rnd(1.5, 2.4)), [rnd(-22, 22), rnd(-14, 30), rnd(-22, 22)]), g: 0, d: 1, s: rnd(0.8, 2), life: rnd(0.36, 0.55), a: 1, c: [2.7, 0.9, 0.2] }); } flash(B.fogo, 0.9 * k); quake(1.6 * k); }
    if (kind === 'pulsa') { const c = B.fogo; for (let i = 0; i < 46 * k; i++) { const a = rnd(0, 6.28), v = rnd(170, 330); put({ p: [c[0] + Math.cos(a) * 10, rnd(4, c[1]), c[2] + Math.sin(a) * 10], v: [Math.cos(a) * v, rnd(-6, 40), Math.sin(a) * v], g: 24, d: 0.985, s: rnd(1, 2.6), life: rnd(0.5, 1.1), a: 1, c: [2.6, 0.9, 0.22] }); } ring(c[0], c[2], 1.6 * k, 300, 1.2); ring(c[0], c[2], 0.9 * k, 210, 1.3); q.wheel(q.low(c), 26, 26, 0.3 * k, 170); flash(c, 2.4 * k); quake(7 * k); const a = A(); if (a) a.abala(0.6 * k); }
    if (kind === 'fissura') { const o = [M.at(B.haL, Rig.piv.haL)[0], 0, M.at(B.haL, Rig.piv.haL)[2]]; S.fendas = Array.from({ length: 7 }, (_, i) => ({ p: o.slice(), a: -1.9 + i * 0.63 + rnd(-0.12, 0.12), v: rnd(250, 330), age: 0, n: 0 })); }
    if (kind === 'quebra2') { const c = B.ponta; joga(c, 7, 190); sparks(c, 70, 260); flash(c, 3); quake(13); const a = A(); if (a) a.abala(1.2); }
  };
  const poca = [];
  Rig.sempre = (S, B, P, h, q) => {
    sempre(S, B, P, h, q); if (!Rig.garras) return; const c = CLIPS[S.nome], G = Rig.garras(B), m = V.mix(G[1], G[2], 0.5); if (S.gm) S.garra = V.mix(S.garra || [0, 0, 0], V.mul(V.sub(m, S.gm), 1 / h), 0.3); S.gm = m;
    if (c.risca && S.t > c.risca[0] && S.t < c.risca[1]) for (const g of G) if (g[1] < 9 && Math.random() < 0.30) { q.put({ p: [g[0], 1.5, g[2]], v: [rnd(-40, 40), rnd(20, 110), rnd(-60, 10)], g: 340, d: 0.99, s: rnd(0.7, 1.7), life: rnd(0.25, 0.7), a: 1, c: Math.random() < 0.6 ? [2.6, 1.3, 0.4] : any(TM.pedra) }); if (Math.random() < 0.3) print(g[0], g[2], 5, 1); }
    if (S.foe && S.boneco && c.prende && S.t > c.prende[0] && S.t < c.prende[1] && !S.foe.hit) { const at = V.add(M.at(B.haL, V.add(Rig.piv.haL, V.add(V.mul(Rig.palma.L[1], 11), V.mul(Rig.palma.L[0], 10)))), [0, -20, 0]), w = Math.min(1, h * 26); S.foe.at = [S.foe.at[0] + (at[0] - S.foe.at[0]) * w, S.foe.at[1] + (at[2] - S.foe.at[1]) * w]; S.foe.y += (Math.max(0, at[1]) - S.foe.y) * w; S.foe.r = 10 * Math.sin(S.t * 14); }
    if (P.abre !== undefined && A()) { const a = A(), o = B.root.t; let best = 0, d0 = 1e9; a.A.fornos.forEach(([x, z], i) => { const d = Math.hypot(x - o[0], z - o[2] - a.rolo); if (d < d0) { d0 = d; best = i; } }); S.P['forno' + best] = P['forno' + best] = P.abre; if (a.tampas) a.tampas[best] = Math.max(a.tampas[best], P.abre); }
    if (S.fendas) { for (const f of S.fendas) { f.age += h; if (f.age > 0.75) continue; f.a += rnd(-2.4, 2.4) * h * 5; f.p = V.add(f.p, [Math.sin(f.a) * f.v * h, 0, Math.cos(f.a) * f.v * h]); f.n += f.v * h; if (f.n > 7) { f.n = 0; print(f.p[0], f.p[2], 6.5, 1); q.stones([f.p[0], 1, f.p[2]], 2, 90); gota([f.p[0], 2, f.p[2]], [rnd(-16, 16), rnd(50, 170), rnd(-16, 16)], rnd(1, 2)); if (Math.random() < 0.4) dust(f.p, 0.3); } } if (S.fendas[0].age > 1) S.fendas = null; }
    if (Math.random() < h * 5 && P.fd1 > 0.5) { const f = M.at(B.foL, V.mix(Rig.piv.foL, Rig.piv.haL, Math.random())); gota(f, [rnd(-6, 6), 0, rnd(-6, 6)], rnd(0.8, 1.5)); }
  };
}
