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
  if (kind === 'martelada') { quake(8 * k); if (window.Arena && Arena.ev) Arena.ev('martelada', arg, q); }
};
// how hurt he is: in the whole fight it goes up by itself, and it can be chosen to see any blow in any state
Rig.estado = 0;
if (typeof document !== 'undefined') addEventListener('DOMContentLoaded', () => {
  const box = document.querySelectorAll('footer .linha')[1], b = document.createElement('button'), N = ['Inteiro', '90%: rachado', '80%: sem a ombreira', '70%: sangrando']; if (!box || !CLIPS.racha) return;
  b.textContent = 'Armadura: ' + N[0]; b.onclick = () => { Rig.manual = true; Rig.estado = (Rig.estado + 1) % 4; }; box.append(b); setInterval(() => { if (!Rig.manual && window.palco) { const s = palco.S; Rig.estado = s.demo === null ? Rig.estado : s.demo < 5 ? 0 : s.demo < 8 ? 1 : 0; } b.textContent = 'Armadura: ' + N[Rig.estado]; }, 200);
});
Rig.sempre = (S, B, P, h, q) => { // the point dragged over stone
  const p = B.ponta, v = S.pt ? V.len([p[0] - S.pt[0], 0, p[2] - S.pt[2]]) / h + (CLIPS[S.nome].chao || 0) : 0; S.pt = p;
  if (p[1] < 2.6 && v > 16 && Math.random() < Math.min(0.7, v / 160)) q.put({ p: [p[0], 1.2, p[2]], v: [q.rnd(-26, 26), q.rnd(14, 62), q.rnd(-26, 26) - 20], g: 300, d: 0.99, s: q.rnd(0.6, 1.3), life: q.rnd(0.2, 0.6), a: 1, c: [2.6, 1.3, 0.4] });
};
