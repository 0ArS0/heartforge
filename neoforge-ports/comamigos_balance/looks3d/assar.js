// Records the approved movements, cloth, chain and bell already settled, for the game to play back: nothing is simulated there.
// A bone that is not there in an instant (crows that flew, a litter left behind) is written 900 px under him: the game does not draw it.
// usage: node assar.js cavaleiro|andante|sineiro|coroado|espantalho|rei|atlante|pedra|forja <page.html with the data> <out file>
const fs = require('fs'), vm = require('vm'), path = require('path'), zlib = require('zlib');
const [, , who, page, out] = process.argv, ringer = who === 'sineiro', beast = who === 'coroado', straw = who === 'espantalho', king = who === 'rei', last = ['atlante', 'pedra', 'forja'].includes(who), hangs = ringer || beast || straw || king || last, walks = who === 'andante', read = f => fs.readFileSync(path.join(__dirname, f), 'utf8');
const data = JSON.parse(fs.readFileSync(page, 'utf8').match(/id="dados">(.*?)<\/script>/s)[1]);
vm.runInThisContext((ringer ? ['motor.js', 'sineiro_anim.js'] : hangs ? ['motor.js'].concat(last ? ['ultimos_motor.js'] : [], [who + '_anim.js']).concat(straw ? ['espantalho_foice.js'] : []) : ['cavaleiro_anim.js', 'andante_anim.js']).map(read).join(`\n${walks ? 'Rig.pe = true;' : ''}\n`) + `\nObject.assign(globalThis, { V, M, clamp, ease, Rig, CLIPS, pose, Body: ${hangs ? 'Hang' : 'Cloth'}, Nets: ${hangs ? 'Nets' : 'Cloth'}${straw ? ', Corvos' : ''} });`);
Rig.load(data); if (hangs) Nets.load(data, Rig.names); else Nets.build();
const H = 1 / 120, FPS = 30, EVERY = 4, names = Rig.names, W = (V0 => V0)(0);
const keep = names.map((n, i) => [n, i]).filter(([n]) => n !== 'alvo' && n !== 'root' && !/^(gelo|povo)/.test(n));
if (who === 'pedra') { keep.push(['fim', -1]); Rig.piv.fim = [0, 0, 0]; }                // not a bone: where her look ends, while it burns
const foot = hangs ? null : walks ? ['pL', 'pR'] : ['FL', 'FR', 'HL', 'HR'], sola = (B, q) => q[0] === 'p' ? M.at(B['ft' + q[1]], [Rig.piv['ft' + q[1]][0], 14.5, Rig.piv['ft' + q[1]][2] + 4]) : M.at(B['f' + q], [Rig.piv['f' + q][0], 0, Rig.piv['f' + q][2] + 1]);
const buf = []; const u8 = v => buf.push(Buffer.from([v])), i16 = v => { const b = Buffer.alloc(2); b.writeInt16BE(v); buf.push(b); }, f32 = v => { const b = Buffer.alloc(4); b.writeFloatBE(v); buf.push(b); }, str = s => { const b = Buffer.from(s, 'utf8'); i16(b.length); buf.push(b); };
const quat = r => { const t = r[0] + r[4] + r[8]; let q; if (t > 0) { const s = Math.sqrt(t + 1) * 2; q = [(r[7] - r[5]) / s, (r[2] - r[6]) / s, (r[3] - r[1]) / s, s / 4]; } else if (r[0] > r[4] && r[0] > r[8]) { const s = Math.sqrt(1 + r[0] - r[4] - r[8]) * 2; q = [s / 4, (r[1] + r[3]) / s, (r[2] + r[6]) / s, (r[7] - r[5]) / s]; } else if (r[4] > r[8]) { const s = Math.sqrt(1 + r[4] - r[0] - r[8]) * 2; q = [(r[1] + r[3]) / s, s / 4, (r[5] + r[7]) / s, (r[2] - r[6]) / s]; } else { const s = Math.sqrt(1 + r[8] - r[0] - r[4]) * 2; q = [(r[2] + r[6]) / s, (r[5] + r[7]) / s, s / 4, (r[3] - r[1]) / s]; } const l = Math.hypot(...q); return q.map(v => v / l); };
function step(c, P, B, v, t) { if (last) { Body.step(B, P, H, [20, 0, -12 - 1.6 * v]); return 0; } if (straw) { Body.step(B, P, H, [13, 0, -18 - 1.9 * v]); Corvos.put(B, c, t); return 0; } if (king) { Body.step(B, P, H, [20, 0, -12 - 1.6 * v]); return 0; } if (beast) { Body.step(B, P, H, [16, 0, -26 - 2 * v]); return 0; } if (ringer) return Body.step(B, P, H, [14, 0, -20 - 1.5 * v]); Body.step(B, H, [24, 0, -46 - 1.75 * v]); return 0; }
function frame(P, B) { // everything at this instant, measured from under his feet
  const scratch = new Float32Array(Rig.count * 12); if (ringer) Body.bones(B, P, scratch); else Body.bones(B, scratch); const none = b => b.r.every(q => q === 0), away = [0, -900 * 32, 0];
  const x = P.x || 0, z = P.z || 0, shines = last ? (P.cor === undefined ? 1 : P.cor) * (who === 'pedra' && P.eye !== undefined ? P.eye : 1) : P.eye, o = [x * 16, z * 16, Math.min(8, shines === undefined ? 1 : Math.max(0, shines)) * 256, (P.some || 0) * 1024];
  if (who === 'pedra') B.fim = P.raio > 0.01 ? { r: [1, 0, 0, 0, 1, 0, 0, 0, 1], t: B.raios[0].b } : { r: [0, 0, 0, 0, 0, 0, 0, 0, 0], t: away };
  for (const [n] of keep) { if (none(B[n])) { o.push(...away, 0, 0, 0, 32000); continue; } const p = M.at(B[n], Rig.piv[n]), q = quat(B[n].r); o.push((p[0] - x) * 32, p[1] * 32, (p[2] - z) * 32, ...q.map(v => v * 32000)); }
  for (const n of Nets.nets) for (const p of n.p) if (none(B[names[n.s.pins[0][0][0]]])) o.push(...away); else o.push((p[0] - x) * 32, p[1] * 32, (p[2] - z) * 32);
  return o;
}
function where(kind, arg, B, c) { // where it happens, for dust, water and sound
  const at = (b, p) => M.at(B[b], p);
  if (last) return Rig.onde(kind, B, arg, c.ev.find(e => e[1] === kind && e[2] === arg)?.[3]);
  if (straw) {
    const tip = M.at(B.shR, Rig.tip), fio = M.at(B.scythe, [-24, 128, 2]);
    if (kind === 'corvo') return M.at(B.root, [arg[0], 8, arg[1]]);
    if (['estaca', 'crava', 'cava', 'brota', 'roda'].includes(kind) || kind === 'arranca' && arg <= 1) return tip;
    if (kind === 'raiz') return at('ftL', [Rig.piv.ftL[0], 1, 1]);
    if (['ara', 'enterra', 'arranca', 'zune', 'gira', 'ceifa'].includes(kind)) return fio;
    if (kind === 'lamina' || kind === 'corte') return M.at(B.haL, Rig.claws[1]);
    if (kind === 'solta' || kind === 'pega') return at('haR', Rig.piv.haR);
    if (kind === 'puxa') return M.at(B.root, [0, 0, 40]);
    if (kind === 'labareda') return M.at(B.root, [0, 0, 0]);
    if (kind === 'brado') return at('head', [0, 102, 38]);
    if (['revoada', 'grasna', 'asas'].includes(kind)) return at('chest', [0, 118, 0]);
    if (kind === 'pousa') return B.fogo;
    return at('chest', [0, 84, 6]);
  }
  if (king) {
    const fio = M.at(B.sword, [0, 92, 0]);
    if (kind === 'caco') return M.at(B.root, [arg[0], 0, arg[1]]);
    if (kind === 'jarro') return at(arg, Rig.piv[arg]);
    if (['enterra', 'risca', 'arranca', 'tine', 'crava'].includes(kind)) return fio;
    if (['palma', 'vidro', 'agua'].includes(kind) || kind === 'areia' && !c.fim) return at('haL', Rig.piv.haL);
    if (kind === 'punho') return at('haR', Rig.piv.haR);
    if (['brado', 'uiva', 'suspira'].includes(kind)) return at('head', [0, 98, 30]);
    if (kind === 'pousa') return B.fogo;
    if (kind === 'desaba') return M.at(B.root, [0, 0, 44]);
    if (kind === 'engole') return [B.root.t[0], 0, 0];
    if (kind === 'madeira' || kind === 'estala') return B.litter.t[1] < -800 ? at('chest', [0, 84, 8]) : at('litter', [0, 46, 20]);
    if (['marcha', 'batida', 'freia', 'arrasta', 'suga', 'seca', 'estoura'].includes(kind)) return [B.root.t[0], 0, B.root.t[2]];
    return at('chest', [0, 84, 8]);
  }
  if (beast) {
    const paw = l => M.at(B['pa' + l], V.mix(Rig.foot[l].toe, Rig.foot[l].heel, 0.4));
    if (kind === 'pata' || kind === 'raspa') return paw(arg);
    if (kind === 'freia' || kind === 'desaba') return V.mix(paw('FL'), paw('FR'), 0.5);
    if (kind === 'gelo' || kind === 'espinho') return M.at(B.root, [arg[0], 0, arg[1]]);
    if (kind === 'tomba') return [B.chest.t[0] * 0, 0, M.at(B.chest, [0, 45, 8])[2]];
    if (['galope', 'gelos', 'nevasca'].includes(kind)) return [B.root.t[0], 0, B.root.t[2]];
    if (['golpe', 'puxa', 'apaga', 'coracao'].includes(kind)) return B.heart;
    return M.at(B.head, [0, 64, 68]);                                             // what comes out of his mouth, what the antlers do
  }
  if (ringer) {
    if (kind === 'pe') return at('ft' + arg, [Rig.piv['ft' + arg][0], 0, Rig.piv['ft' + arg][2] + 5]);
    if (kind === 'joelho') return at('sh' + arg, [Rig.piv['sh' + arg][0], 20, Rig.piv['sh' + arg][2]]);
    if (kind === 'puxa') return [B.root.t[0], 0, B.root.t[2] + 10];
    if (kind === 'mao' || kind === 'punho') return at('ha' + (arg === 'R' ? 'R' : 'L'), Rig.piv['ha' + (arg === 'R' ? 'R' : 'L')]);
    if (['baque', 'sino', 'dobre2', 'tine'].includes(kind)) return M.at(B.bell, Rig.sino.lip);
    return B.ball;
  }
  if (kind === 'brasa' || kind === 'roda' && c.fase === 1) return [B.root.t[0], 0, B.root.t[2] + 18];
  if (typeof arg === 'string') return sola(B, arg);
  return at('arma', [0, 46 + 38, 8]);
}
const rows = {};
buf.push(Buffer.from('HFG2')); i16(FPS); u8(keep.length); for (const [n] of keep) { str(n); Rig.piv[n].forEach(f32); }
u8(Nets.nets.length); for (const n of Nets.nets) { u8(n.s.rows); u8(n.s.cols); u8(n.s.ring ? 1 : 0); u8(keep.findIndex(([, i]) => i === n.s.pins[0][0][0])); n.rest.forEach(p => p.forEach(f32)); }
const list = Object.keys(CLIPS); u8(list.length);
for (const name of list) {
  const c = CLIPS[name], v = c.chao || 0, F = Math.round(c.dur * FPS), ev = [], rec = []; let B, P = pose(name, 0), was = {};
  B = Rig.solve(P); Body.reset(B, P);
  const Q = c.ev.slice(), rung = {}; let beat = 0;
  if (beast && c.gelo) for (const [t0, x, z, size, turn, lean, stay] of c.gelo) Q.push([t0, 'espinho', [x, z], size, `${turn.toFixed(1)},${(lean || 0).toFixed(1)},${stay || 1.5}`]);
  const roll = c.loop ? 2 * F * EVERY : 120, tail = c.loop ? 10 : 0, t = i => c.loop ? ((i * H) % c.dur + c.dur) % c.dur : clamp(i * H, 0, c.dur);
  for (let i = -roll; i <= (F + tail) * EVERY; i++) {
    const at = t(i); P = pose(name, at); B = Rig.solve(P); const rang = step(c, P, B, v, at), live = i >= 0 && i < F * EVERY || (!c.loop && i === F * EVERY);
    if (live) {
      if (ringer && !c.loop && i >= 0) for (const e of Body.heard(at, c.ev)) ev.push([at, e[1], '', e[2] || 1, 0, where(e[1], '', B, c)]);
      for (const e of Q) if (e[0] > at - H / 2 && e[0] <= at + H / 2) { const a = typeof e[2] === 'string' ? e[2] : e[1] === 'espinho' ? e[4] : '', s = typeof e[2] === 'number' ? e[2] : e[3] || 1, stop = typeof e[2] === 'number' ? e[3] || 0 : 0; if (last) { const word = typeof e[3] === 'string' ? e[3] : Array.isArray(e[2]) && Array.isArray(e[2][0]) ? e[2].map(q => q.join(' ')).join(',') : ''; ev.push([at, e[1], word, typeof e[2] === 'number' ? e[2] : 1, e[1] === 'golpe' ? e[3] || 0 : 0, Rig.onde(e[1], B, Array.isArray(e[2]) && Array.isArray(e[2][0]) ? e[2][0] : e[2], e[3])]); continue; } if (e[1] === 'dobre') Body.va += 130 * s; ev.push([at, e[1], a, s, stop, where(e[1], e[2], B, c)]); }
      if (straw) for (const q of ['tin0', 'tin2', 'tin4', 'tin1', 'tin3']) {        // pots against each other
        const n = Nets.nets.find(n => n.s.name === q), e = n.p[n.n - 1], top = n.p[0], a = Math.hypot(e[0] - top[0], e[2] - top[2]), r = rung[q] || (rung[q] = { sw: a, at: -9 }), d = (a - r.sw) / H;
        if (r.up && d < -6 && a > 4.5 && at - r.at > 0.6 && at - (rung.all || -9) > 0.28) { r.at = rung.all = at; ev.push([at, q === 'tin1' || q === 'tin3' ? 'ossos' : 'lata', '', Math.min(1.2, a / 10), 0, e.slice()]); } r.up = d > 0; r.sw = a;
      }
      if (king && B.litter.t[1] > -60) for (let i = 0; i < 8; i++) {                // empty jars, too
        const a = Math.hypot(...Body.j[i].a), r = rung[i] || (rung[i] = { sw: a, at: -9 }), d = a - r.sw;
        if (r.up && d < 0 && a > 9 && at - r.at > 0.7 && at - (rung.all || -9) > 0.22 && B['jar' + i].t[1] > -800) { r.at = rung.all = at; ev.push([at, 'jarro', '', Math.min(1.2, a / 24), 0, where('jarro', 'jar' + i, B, c)]); } r.up = d > 0; r.sw = a;
      }
      if (beast) {                                                                // the little bells on his antlers, and the heart
        for (const q of ['name1', 'name9', 'name3', 'name6']) { const n = Nets.nets.find(n => n.s.name === q), e = n.p[n.n - 1], top = n.p[0], a = Math.hypot(e[0] - top[0], e[2] - top[2]), r = rung[q] || (rung[q] = { sw: a, at: -1 }), d = (a - r.sw) / H; if (r.up && d < -6 && a > 4.5 && at - r.at > 0.28) { r.at = at; ev.push([at, 'sineta', '', Math.min(1.3, a / 9), 0, e.slice()]); } r.up = d > 0; r.sw = a; }
        const hb = P.cor === undefined ? 1 : P.cor, was = beat; beat += H * (0.55 + 0.35 * Math.min(hb, 3)); if (Math.floor(beat) > Math.floor(was) && hb > 0.2) ev.push([at, 'coracao', '', Math.min(1.4, 0.3 + 0.35 * hb), 0, B.heart]);
      }
      if (rang > 0 && !(P.solta > 0.3)) ev.push([at, 'tine', '', rang, 0, where('tine', 0, B, c)]);
    }
    if (foot) for (const k of foot) { const p = sola(B, k), up = p[1] > 1.2; if (live && was[k] && !up && (v > 0 || walks || name === 'investida')) ev.push([at, walks ? 'bota' : 'casco', k, v > (walks ? 60 : 100) || name === 'investida' ? 1.3 : 1, 0, p]); was[k] = up; }
    if (i >= 0 && i % EVERY === 0) rec.push(frame(P, B));
  }
  if (c.loop) { for (let i = 0; i < tail; i++) { const w = i / tail, a = rec[i], b = rec[F + i]; for (let k = 0; k < a.length; k++) a[k] = b[k] + (a[k] - b[k]) * w; } rec.length = F; }
  for (let i = 1; i < rec.length; i++) for (let b = 0; b < keep.length; b++) { const o = 4 + b * 7 + 3; let d = 0; for (let k = 0; k < 4; k++) d += rec[i][o + k] * rec[i - 1][o + k]; if (d < 0) for (let k = 0; k < 4; k++) rec[i][o + k] *= -1; }
  str(name); i16(rec.length); u8(c.loop ? 1 : 0); f32(c.dur); f32(c.aviso || 0); f32(v); (c.aberto || [0, 0]).forEach(f32); (c.rastro || [0, 0]).forEach(f32);
  ev.sort((a, b) => a[0] - b[0]); i16(ev.length); for (const [at, kind, a, s, stop, p] of ev) { f32(at); str(kind); str(a); f32(s); f32(stop); f32(p[0] - (P0 => P0)(pose(name, at).x || 0)); f32(p[1]); f32(p[2] - (pose(name, at).z || 0)); }
  const n = rec[0].length, hi = Buffer.alloc(n * rec.length), lo = Buffer.alloc(n * rec.length); let o = 0, big = 0;
  for (let k = 0; k < n; k++) { let last = 0, step = 0; for (let i = 0; i < rec.length; i++) { const q = Math.round(rec[i][k]); big = Math.max(big, Math.abs(q)); const guess = (last + (i > 1 ? step : 0)), d = ((q - guess) << 16) >> 16, zz = ((d << 1) ^ (d >> 31)) & 0xffff; hi[o] = zz >> 8; lo[o++] = zz & 255; step = i ? q - last : 0; last = q; } }
  buf.push(hi, lo); if (big > 32767) throw new Error(name + ' does not fit ' + big);
  rows[name] = rec.length; console.log(name.padEnd(10), rec.length, 'quadros', ev.length, 'acontecimentos', ev.filter(e => e[1] === 'tine').length, 'toques do sino');
}
const raw = Buffer.concat(buf); fs.writeFileSync(out, zlib.gzipSync(raw, { level: 9 })); console.log('KB', raw.length >> 10, '->', fs.statSync(out).size >> 10);
