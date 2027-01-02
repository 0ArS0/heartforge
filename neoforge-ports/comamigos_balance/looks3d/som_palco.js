// A broken guard lasts here what it lasts in the game (Motion.DOWN): the time he stays down runs faster, the fall and the getting up do not. Only on the stage: the record keeps the whole.
{
  const DOWN = 0.75, whole = {}, before = pose;
  for (const n in CLIPS) { const c = CLIPS[n]; if (!n.startsWith('quebra') || !c.aberto) continue; const [a, b] = c.aberto, e = a + (b - a) * DOWN, cut = b - e, back = t => t <= a ? t : t >= e ? t + cut : a + (t - a) / DOWN, on = t => t <= a ? t : t >= b ? t - cut : a + (t - a) * DOWN; whole[n] = [c.dur, back]; c.dur -= cut; c.aberto = [a, e]; c.ev = c.ev.map(([t, ...r]) => [on(t), ...r]); }
  pose = (n, t) => { const w = whole[n]; if (!w) return before(n, t); const c = CLIPS[n], d = c.dur; c.dur = w[0]; try { return before(n, w[1](t)); } finally { c.dur = d; } };
}
// Plays in the stage page the very files of the game, by the same table (sons.json) the game reads.
const Som = {
  get mesa() { return DATA.sons.mesa; }, get pico() { return DATA.sons.pico; }, last: {}, want: true, c: null, b: {}, vol: 0.45,
  async on() {
    if (!this.c) {
      const c = this.c = new (window.AudioContext || window.webkitAudioContext)(), lim = c.createDynamicsCompressor(); this.g = c.createGain(); this.g.gain.value = 0.85; lim.threshold.value = -7; lim.ratio.value = 4; lim.knee.value = 8; lim.attack.value = 0.006; lim.release.value = 0.3; this.g.connect(lim); this.out = c.createGain(); lim.connect(this.out); this.out.connect(c.destination); this.level(this.vol);
      await Promise.all(Object.entries(DATA.sons.voz).map(async ([n, all]) => { this.b[n] = await Promise.all(all.map(s => c.decodeAudioData(Uint8Array.from(atob(s), q => q.charCodeAt(0)).buffer))); }));
    }
    if (this.c.state !== 'running') await this.c.resume(); this.show();
  },
  level(v) { this.vol = v; if (this.out) this.out.gain.setTargetAtTime(v * v, this.c.currentTime, 0.02); },   // squared: even steps to the ear
  show() { const b = document.getElementById('som'), live = this.want && this.c && this.c.state === 'running'; b.setAttribute('aria-pressed', String(!!live)); b.textContent = live ? 'Som ligado' : this.want ? 'Ouvir' : 'Som desligado'; },
  play(n, loud, pitch, wait) {
    if (!this.want || !this.c || this.c.state !== 'running' || this.mute || !this.b[n]) return; const L = this.b[n]; let i = Math.floor(Math.random() * L.length); if (L.length > 1 && i === this.last[n]) i = (i + 1) % L.length; this.last[n] = i;
    const s = this.c.createBufferSource(), g = this.c.createGain(), v = S.speed || 1; s.buffer = L[i]; s.playbackRate.value = (pitch || 1) * (0.96 + Math.random() * 0.08) * (v < 1 ? Math.pow(v, 0.35) : 1); g.gain.value = Math.min(1, loud); s.connect(g); g.connect(this.g); s.start(this.c.currentTime + (wait || 0) / v);
  },
  force: e => { const f = typeof e[2] === 'number' ? e[2] : typeof e[3] === 'number' ? e[3] : 1; return f > 4 ? 1 : f; },
  key(kind, clip, f) { const m = this.mesa.ev; if (kind === 'golpe' && clip.startsWith('que')) return 'quebra'; return f < 0.75 && m[kind + '_fraco'] ? kind + '_fraco' : kind; },
  ev(e, clip) { const f = this.force(e), L = this.mesa.ev[this.key(e[1], clip, f)] || []; for (const [n, loud, pitch, wait] of L) this.play(n, loud * clamp(0.55 + 0.45 * f, 0.35, 1.2), pitch, wait); const w = (this.mesa.molhado || {})[e[1]]; if (w) this.play('agua', w * clamp(f, 0.4, 1.2), 0.9); },
  falas(c, clip, t0, t, wrapped) { for (const [at, n, loud, pitch] of this.mesa.falas[clip] || []) { const w = Math.max(0, at - (this.pico[n] || 0) / (pitch || 1)); if (w >= t0 && w < t || wrapped && (w >= t0 || w < t)) this.play(n, loud, pitch); } const a = this.mesa.sempre; if (a && c.fase === 2 && Math.floor(t0 / a[3]) !== Math.floor(t / a[3])) this.play(a[0], a[1], a[2]); }
};
document.getElementById('som').onclick = () => { if (Som.want && Som.c && Som.c.state === 'running') { Som.want = false; Som.c.suspend().then(() => Som.show()); } else { Som.want = true; Som.on(); } };
for (const g of ['pointerdown', 'keydown']) addEventListener(g, e => { if (Som.want && !Som.c && !(e.target && e.target.id === 'som')) Som.on(); }, { passive: true });
// The volume, remembered from one boss to the next.
{ const v = document.createElement('input'), keep = f => { try { return f(); } catch (e) { return null; } }, was = parseFloat(keep(() => localStorage.getItem('guardioes-volume')));
  Object.assign(v, { id: 'volume', type: 'range', min: 0, max: 100, step: 1, title: 'Volume' }); v.setAttribute('aria-label', 'Volume'); v.style.cssText = 'flex:0 0 90px;min-width:90px;align-self:center'; if (was >= 0 && was <= 1) Som.vol = was; v.value = Som.vol * 100;
  v.oninput = () => { Som.level(v.value / 100); keep(() => localStorage.setItem('guardioes-volume', Som.vol)); if (!Som.want) document.getElementById('som').click(); }; document.getElementById('som').after(v); }
Som.show();
// Inside the gallery sound is already allowed; the stage's own script, which brings the voices, comes after this one.
addEventListener('load', () => { try { const c = new (window.AudioContext || window.webkitAudioContext)(); if (c.state === 'running' && !Som.c) Som.on(); c.close(); } catch (e) { /* no sound here */ } });
