// What the Eye remembers of whoever waits at the Forge: Vareth himself, his own bones, nets and movements, in a place and an hour of their own. Runs in the same room as his scripts
// (ultimos_rig.py, dentro), so nothing of his is seen from outside; azhur_anim.js only says when. c = seconds since the memory began.
'use strict';
const CENA = { de: [-186, 30], rumo: 82, vira: -50, golpe: 3.15, volta: [7.50, 8.20, 8.90], olha: 9.55, sai: 10.5 }, PESADO = { T: 1.34, duty: 0.63, L: 32, h: 6 };      // the walk of his arrival
const ANDA = c => 38 * Math.min(c, 2.5) + (c > 2.5 ? 38 * (Math.min(c, 3.4) - 2.5) - 38 / 1.8 * (Math.min(c, 3.4) - 2.5) ** 2 : 0);
const arrasta = (c, mais) => { const P = { ...REST, ...ARRASTA, tx: 3, cx: 5, hx: 5, cor: 0.6, ...mais }; idle(P, c, 0.5); return P; };
function passa(P, d, w) { anda(P, PESADO, d / DIST(PESADO) + 0.1, w, 1.3); add(P, 'ez', 5 * w * Math.cos(2 * Math.PI * d / DIST(PESADO))); return P; }
// from one way of standing to another without dragging his feet: first the left one goes, then the right
function troca(A, B, c, t0, t1) { const m = (t0 + t1) / 2, P = pisa(A, B, ease(t0, t1, c)); for (const [f, a, b] of [['fL', t0, m], ['fR', m, t1]]) { const w = ease(a, b, c); for (const q of 'xyzpg') { const n = f + q, u = A[n] === undefined ? REST[n] || 0 : A[n], v = B[n] === undefined ? REST[n] || 0 : B[n]; P[n] = u + (v - u) * w; } P[f + 'y'] += 4.5 * Math.sin(Math.PI * w); } return P; }
function cena(c) { // in his own line first: z ahead of where he came in
  const fim = ANDA(9), G = CENA.golpe, u = clamp(c - G, 0, CLIPS.ruina.dur); let P;
  const marcha = passa(arrasta(c), ANDA(c), 1 - ease(2.75, 3.35, c)); marcha.z = ANDA(c); if (c < G) P = marcha;
  else {
    const R = pose('ruina', u); R.z += fim; P = troca({ ...marcha, z: fim }, R, c, G, G + 0.42);
    if (c > 6.55) { // the blade goes back to where it is dragged, and only then does he turn to whoever is looking
      const ergue = ease(CENA.olha - 0.45, CENA.olha + 0.25, c), F = arrasta(c, { hx: 11 - 15 * ergue, hy: 4 + 10 * (1 - ergue) * ease(7.6, 8.6, c) - 24 * ergue, cx: 6 - 4 * ergue, tx: 3 - 2 * ergue }), d = 19 * Math.max(0, c - CENA.sai) ** 2 / (0.5 + Math.max(0, c - CENA.sai)) * 2;
      F.z = fim + 104; P = troca(P, F, c, 6.55, 7.5);
      const z = P.z; P.z = 0; if (c > CENA.volta[0]) volta(P, CENA.vira, CENA.volta, c); const k = ease(CENA.sai, CENA.sai + 0.3, c); if (k > 0) { passa(P, d, k); const a = CENA.vira * rad; P.x = (P.x || 0) + Math.sin(a) * d; P.z += Math.cos(a) * d; } P.z += z;
    }
  }
  const a = CENA.rumo * rad, x = P.x || 0, z = P.z || 0; P.x = CENA.de[0] + x * Math.cos(a) + z * Math.sin(a); P.z = CENA.de[1] - x * Math.sin(a) + z * Math.cos(a); P.gi = (P.gi || 0) + CENA.rumo; P.cora = 0; P.tro = 0; return P;
}
return {
  B: null, c: 0, cena, Rig, Nets, Hang, V, M,
  load(d) { Rig.load(d); Nets.load(d, Rig.names); },
  step(c, dt) { const P = cena(c), B = Rig.solve(P); if (!this.B || c < this.c) Hang.reset(B); Hang.step(B, P, dt, [14, 0, -6]); this.B = B; this.P = P; this.c = c; },
  bones(out, t) { Hang.bones(this.B, out); for (let i = 0; i < out.length; i += 12) for (let k = 0; k < 3; k++) out[i + 4 * k + 3] += t[k]; }
};
