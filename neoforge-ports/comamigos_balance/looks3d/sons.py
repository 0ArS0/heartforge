"""The voices of the guardians, cut from real recordings (Freesound, all CC0): a stag in the rut, a lion, a bull, horses, men, a funeral bell, anchor chain, a frozen lake, a sea
cave. Only what a tape would do: cut, slow down or speed up, a soft filter, and two or three laid together. Nothing is synthesised.
Writes the .ogg files, their entries in sounds.json and CREDITOS.txt. What plays at each instant of each blow is in sons.json, read by the stage pages and by the game alike.
The recordings are fetched once into _amostras/ (not in the repository).   usage: python sons.py [names]"""
import html
import json
import os
import re
import sys
import urllib.request
from functools import lru_cache
from multiprocessing import Pool
import numpy as np
import soundfile
SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', 'src', 'main', 'resources', 'assets', 'comamigos_balance')
RAW = os.path.join(HERE, '_amostras')


def fetch(i):
    f = os.path.join(RAW, i + '.mp3')
    if os.path.exists(f) and os.path.exists(f[:-3] + 'json'): return
    def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()
    page = get('https://freesound.org/s/%s/' % i).decode('utf8', 'replace'); assert 'creativecommons.org/publicdomain/zero' in page, i + ' is not CC0'
    os.makedirs(RAW, exist_ok=True); open(f, 'wb').write(get(re.search(r'https://[^"]*previews/[^"]*-hq\.mp3', page)[0]))
    who = re.search(r'/people/([^/"]+)/sounds/%s/' % i, page); json.dump({'id': i, 'autor': who and who[1], 'titulo': html.unescape(re.search(r'data-title="([^"]*)"', page)[1]), 'licenca': 'publicdomain/zero'}, open(f[:-3] + 'json', 'w', encoding='utf8'), ensure_ascii=False)


def stretch(x, n):
    """The same wave in n samples: tape speed, pitch and time together, so no trace of a pitch machine."""
    h = np.fft.rfft(x); m = n // 2 + 1; k = np.zeros(m, complex); c = min(m, len(h)); k[:c] = h[:c]; return np.fft.irfft(k, n) * n / len(x)


@lru_cache(64)
def raw(i):
    x, sr = soundfile.read(os.path.join(RAW, i + '.mp3'), always_2d=True); x = x.mean(1); return x if sr == SR else stretch(x, int(len(x) * SR / sr))


def heard(y):
    """Loudest tenth of a second as the ear takes it (it cares less for what is very low), and where it is."""
    h = np.fft.rfft(y, len(y) + SR); f = np.fft.rfftfreq(len(y) + SR, 1 / SR); ear = np.fft.irfft(h * (f / 200) / np.sqrt(1 + (f / 200) ** 2), len(y) + SR)[:len(y)]
    n = min(SR // 10, len(y)); e = np.sqrt(np.convolve(ear ** 2, np.ones(n) / n, 'same')); return e.max(), int(e.argmax())


def L(i, start, dur, speed=1.0, g=1.0, at=0.0, lo=35, hi=None, rise=0.012, fade=None):
    """One layer: where it is cut from, tape speed, loudness beside the others, when it enters, what is filtered off below and above, how it comes in and goes."""
    return (i, start, dur, speed, g, at, lo, hi, rise, fade)


def lay(q):
    i, start, dur, speed, g, at, lo, hi, rise, fade = q; x = raw(i); a = max(0, int(start * SR)); pad = int(0.1 * SR); y = x[a:a + int(dur * SR)]; y = y - y.mean()
    y = np.concatenate([y, np.zeros(pad)]); y = stretch(y, int(len(y) / speed)); h = np.fft.rfft(y); f = np.fft.rfftfreq(len(y), 1 / SR); w = 1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 6)
    if hi: w = w / np.sqrt(1 + (f / hi) ** 4)
    y = np.fft.irfft(h * w, len(y))[:int(dur * SR / speed)]; n = len(y); k = max(8, int(rise * SR)); y[:k] *= np.sin(np.linspace(0, np.pi / 2, k)) ** 2
    k = min(n - 8, int((fade if fade is not None else min(0.35, dur / speed * 0.35)) * SR)); y[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2
    return y / max(1e-9, heard(y)[0]) * g, int(at * SR)


def air(y, wet, size=1.6, dark=2400):
    """The place around it: what comes back from open ground and stone, late and dull."""
    if not wet: return y
    g = np.random.default_rng(5); n = int(size * SR); u = np.arange(n) / SR; r = g.standard_normal(n) * np.exp(-u * 6.9 / size) * np.minimum(1, u / 0.03); m = len(y) + n; f = np.fft.rfftfreq(m, 1 / SR)
    w = np.fft.irfft(np.fft.rfft(y, m) * np.fft.rfft(r, m) / np.sqrt(1 + (f / dark) ** 4), m); return np.concatenate([y, np.zeros(n)]) + w / max(1e-9, heard(w)[0]) * heard(y)[0] * wet


def hold(y, top=0.9):
    """Keeps the tallest peaks under the top by turning them down for a moment, never by cutting them: cut peaks are what sounds like an app."""
    n = 220; need = np.minimum(1, top / np.maximum(1e-9, np.abs(y))); k = -(-len(y) // n); b = np.array([need[j * n:(j + 1) * n].min() for j in range(k)])
    for j in range(k - 2, -1, -1): b[j] = min(b[j], b[j + 1] * 1.6)
    for j in range(1, k): b[j] = min(b[j], b[j - 1] * 1.09)
    b = np.minimum(b, np.minimum(np.append(b[1:], 1), np.insert(b[:-1], 0, 1))); return y * np.interp(np.arange(len(y)), np.arange(k) * n + n / 2, b)


def voice(layers, wet=0.0, size=1.6, peak=None):
    P = [lay(q) for q in layers]; y = np.zeros(max(len(p) + a for p, a in P))
    for p, a in P: y[a:a + len(p)] += p
    y = air(y, wet, size); e, at = heard(y); y = y * min(0.26 / e, 1.5 / np.abs(y).max())
    if peak is not None:                                                 # the loudest moment falls where the score expects it
        d = at - int(peak * SR); y = y[d:] if d > 0 else np.concatenate([np.zeros(-d), y]); k = int(0.02 * SR); y[:k] *= np.linspace(0, 1, k)
    y = hold(y); on = np.flatnonzero(np.abs(y) > 0.004); y = y[:min(len(y), on[-1] + SR // 20)]; k = int(0.06 * SR); y[-k:] *= np.linspace(1, 0, k) ** 2; return y


# name: (the cuts, [what is around, how big, where the loudest moment falls])
VOICES = {
    # iron, ground, flesh, water: shared
    'casco': ([[L('479679', 17.215, 0.3, 0.74), L('564626', 1.20, 0.18, 0.75, 0.8, 0, 50)], [L('479679', 6.915, 0.3, 0.72), L('564626', 0.80, 0.11, 0.7, 0.8, 0, 50)], [L('479679', 16.795, 0.3, 0.76), L('564626', 6.50, 0.18, 0.75, 0.8, 0, 50)]], 0.06, 0.7),
    'passo': ([[L('548384', 1.00, 0.45, 0.72, 0.9, 0.02, 60), L('346695', 0.60, 0.4, 0.8, 1, 0, 40, 900), L('342932', 4.80, 0.6, 0.85, 0.45, 0.03, 120)], [L('548384', 3.20, 0.45, 0.70, 0.9, 0.02, 60), L('819656', 0.36, 0.45, 0.85, 1, 0, 40, 900), L('342932', 24.20, 0.6, 0.85, 0.45, 0.03, 120)], [L('548384', 5.82, 0.45, 0.74, 0.9, 0.02, 60), L('346695', 0.60, 0.4, 0.74, 1, 0, 40, 900), L('342932', 16.50, 0.6, 0.85, 0.45, 0.03, 120)]], 0.05, 1.0),
    'longe': ([[L('669714', 0.10, 1.5, 0.62, 1, 0, 38, 260, 0.02, 1.1), L('457531', 0.16, 0.7, 0.6, 0.7, 0, 38, 320, 0.02, 0.6)], [L('457531', 2.98, 0.9, 0.58, 1, 0, 38, 280, 0.02, 0.8), L('669714', 0.10, 1.4, 0.56, 0.7, 0, 38, 240, 0.02, 1.2)]], 0.1, 1.4),
    'agua': ([[L('342932', 18.85, 0.7, 0.95)], [L('342932', 15.48, 0.85, 1.0)], [L('342932', 5.80, 0.95, 1.05)]],),
    'corte': ([[L('507470', 2.10, 0.5, 0.95, 1, 0, 260)], [L('507470', 0.90, 0.45, 0.95, 1, 0, 260)], [L('507470', 4.64, 0.4, 0.9, 1, 0, 260)]], 0, 1, 0.28),
    'baque': ([[L('711657', 0, 1.5, 0.72, 0.8, 0, 45, 5200), L('504626', 0.36, 0.7, 0.72, 1, 0, 40, 2500), L('669714', 0.10, 1.5, 0.66, 0.6, 0, 40, 600)], [L('513694', 0, 0.9, 0.66, 0.8), L('457531', 0.16, 0.7, 0.72, 1, 0, 40, 2500), L('179341', 4.8, 1.1, 0.85, 0.3, 0.12)], [L('105287', 0, 1.1, 0.68, 0.8), L('457531', 2.98, 0.8, 0.7, 1, 0, 40, 2500), L('669714', 0.10, 1.5, 0.72, 0.6, 0, 40, 600)]], 0.06, 1.3),
    'corrente': ([[L('611671', 1.40, 0.72, 0.8)], [L('663921', 15.34, 0.75, 0.68, 1, 0, 60, 7000)], [L('663921', 17.66, 0.8, 0.7, 1, 0, 60, 7000)]],),
    'ferro': ([[L('733887', 0, 1.3, 0.72, 1, 0, 90), L('270588', 0.40, 0.9, 0.55, 0.45)], [L('326868', 0, 1.1, 0.68), L('270588', 0.40, 0.9, 0.6, 0.35)], [L('176226', 1.16, 1.1, 0.66), L('733887', 0, 1.2, 0.62, 0.6)]], 0.06),
    'carne': ([[L('411122', 0.02, 0.8, 0.82), L('840618', 0, 0.35, 0.8, 0.5), L('346695', 0.62, 0.3, 0.9, 0.5, 0, 45, 700)], [L('399183', 0.05, 0.4, 0.75), L('395365', 0, 0.6, 0.8, 0.5), L('346695', 0.62, 0.3, 0.85, 0.5, 0, 45, 700)]],),
    # the knight
    'relincho': ([[L('385947', 5.00, 2.1, 0.8, 1, 0, 90, None, 0.05, 0.5)], [L('479668', 0.5, 2.2, 0.8, 1, 0, 90, None, 0.05, 0.6)]], 0.16, 2.2),
    'bufo': ([[L('437111', 5.92, 1.15, 0.8, 1, 0, 60)], [L('538697', 7.68, 0.8, 0.78, 1, 0, 60), L('437111', 4.28, 0.65, 0.8, 0.5, 0.15)]],),
    'esforco': ([[L('445687', 2.45, 0.85, 0.8, 1, 0, 70, 4200)], [L('445687', 9.44, 0.85, 0.78, 1, 0, 70, 4200)], [L('445687', 8.28, 0.9, 0.84, 1, 0, 70, 4200)]], 0.1, 0.9, 0.55),
    'brado': ([[L('521831', 0, 2.5, 0.74, 1, 0, 70, 4500, 0.03, 0.5)]], 0.28, 3.0),
    'espada': ([[L('507470', 2.02, 0.65, 0.6, 1, 0, 170), L('475135', 0, 0.9, 0.8, 0.5, 0, 150)], [L('507470', 0.82, 0.6, 0.58, 1, 0, 170), L('475135', 0, 0.9, 0.86, 0.5, 0, 150)], [L('507470', 4.56, 0.55, 0.56, 1, 0, 170), L('475135', 0, 0.9, 0.75, 0.5, 0, 150)]], 0.04, 1, 0.37),
    'risco': ([[L('453347', 0, 1.35, 0.78, 1, 0, 60, 7500)], [L('166118', 2.2, 1.5, 0.95, 1, 0, 60), L('453347', 0.2, 1.0, 0.7, 0.5, 0.1, 60, 7000)]],),
    'fogo': ([[L('186374', 0.9, 2.9, 0.9, 1, 0, 70), L('260555', 0, 1.6, 0.8, 1, 0, 60)]], 0.05, 1.4, 0.36),
    'roda': ([[L('412558', 0, 2.5, 0.95, 1, 0, 32)], [L('244926', 0.1, 3.2, 1.15, 1, 0, 90)]],),
    'chama': ([[L('490166', 3.0, 1.95, 0.85, 1, 0, 110, 6000, 0.45, 0.7)], [L('490166', 7.2, 1.95, 0.85, 1, 0, 110, 6000, 0.45, 0.7)]],),
    'brasas': ([[L('563764', 6.2, 5.2, 0.9, 1, 0, 60, None, 0.25, 1.4)]],),
    'trompa': ([[L('482686', 0.34, 6.4, 0.92, 1, 0, 50, 4200, 0.05, 1.2)]], 0.25, 3.2),
    # the ringer
    'gemido': ([[L('244320', 2.55, 1.7, 0.72, 1, 0, 45, 3200, 0.12, 0.5), L('461217', 7.9, 1.6, 0.62, 0.3, 0.2, 60, 2200, 0.2, 0.6)], [L('244320', 0.5, 1.4, 0.66, 1, 0, 45, 3200, 0.12, 0.5), L('461217', 2.6, 0.9, 0.6, 0.3, 0.3, 60, 2200, 0.2, 0.5)], [L('244320', 4.9, 2.3, 0.8, 1, 0, 45, 3200, 0.12, 0.6), L('461217', 8.3, 1.5, 0.6, 0.3, 0.3, 60, 2200, 0.2, 0.6)]], 0.12, 1.6),
    'desafio': ([[L('244320', 4.9, 2.9, 0.62, 1, 0, 40, 3000, 0.15, 0.9), L('437937', 21.9, 1.5, 0.5, 0.75, 0.25, 40, 2400, 0.3, 0.9), L('461217', 7.85, 2.0, 0.55, 0.35, 0.5, 60, 2000, 0.3, 0.9)]], 0.3, 3.0),
    'zunido': ([[L('507470', 2.02, 0.6, 0.66, 1, 0, 150), L('663921', 20.2, 0.5, 0.72, 0.28, 0.12, 200, 6500, 0.1, 0.25)], [L('507470', 0.84, 0.55, 0.62, 1, 0, 150), L('663921', 4.6, 0.5, 0.72, 0.28, 0.12, 200, 6500, 0.1, 0.25)]], 0, 1, 0.48),
    'arrasto': ([[L('611671', 2.55, 1.35, 0.72, 1, 0, 60, 7500, 0.08, 0.5), L('342932', 7.2, 1.5, 0.8, 0.35, 0, 60, None, 0.1, 0.5)], [L('611671', 6.80, 1.4, 0.7, 1, 0, 60, 7500, 0.08, 0.5), L('342932', 9.0, 1.5, 0.8, 0.35, 0, 60, None, 0.1, 0.5)]],),
    'mergulho': ([[L('545823', 0.1, 1.7, 0.76), L('626405', 0.18, 0.3, 0.75, 0.5, 0, 45, 600)], [L('529794', 0, 2.3, 0.85), L('545823', 0.1, 1.4, 0.68, 0.7)], [L('442773', 0, 1.5, 0.66), L('545823', 0.1, 1.5, 0.6, 0.8)]],),
    'borbulha': ([[L('588468', 6.66, 1.5, 0.78, 1, 0, 50, None, 0.06, 0.5)], [L('588468', 3.52, 1.5, 0.74, 1, 0, 50, None, 0.06, 0.5)]],),
    'jorro': ([[L('222642', 10.4, 1.9, 0.95, 1, 0, 40, None, 0.02, 0.8), L('545823', 0.1, 1.3, 0.8, 0.6)], [L('222642', 4.1, 1.9, 0.95, 1, 0, 40, None, 0.02, 0.8), L('442773', 0, 1.2, 0.75, 0.6)]],),
    'cheia': ([[L('222642', 0.5, 4.2, 0.68, 1, 0, 30, None, 1.1, 2.4), L('321594', 7.0, 5.0, 0.8, 0.5, 0, 40, None, 1.0, 2.5), L('588468', 6.5, 2.6, 0.5, 0.4, 0.4, 40, None, 0.4, 1.5)]], 0.08, 2),
    'onda': ([[L('529794', 0, 2.9, 0.78, 1, 0, 40, None, 0.35, 1.8), L('222642', 1.0, 2.2, 0.7, 0.5, 0, 35, 2500, 0.3, 1.4)]],),
    'sino': ([[L('329324', 7.55, 5.4, 0.72, 1, 0, 30, None, 0.004, 3.0), L('378799', 0.1, 4.2, 0.5, 0.45, 0, 28, 1800, 0.004, 3.0)]], 0.08, 2.5),
    'sino_surdo': ([[L('378799', 0.1, 1.5, 0.72, 1, 0, 30, 1500, 0.004, 1.1)], [L('120833', 0, 1.7, 0.75, 1, 0, 30, 1500, 0.004, 1.2)]],),
    # the crowned
    'bramido': ([[L('826421', 5.22, 3.45, 0.74, 1, 0, 55, 3800, 0.1, 0.8), L('611721', 2.3, 3.0, 0.74, 0.6, 0.15, 40, 2500, 0.3, 1.2)], [L('826421', 28.55, 3.6, 0.72, 1, 0, 55, 3800, 0.1, 0.8), L('559600', 11.3, 1.9, 0.6, 0.6, 0.3, 32, 2200, 0.25, 0.9)]], 0.3, 3.2),
    'bramido_curto': ([[L('826421', 26.32, 1.35, 0.72, 1, 0, 55, 3800, 0.04, 0.45), L('610801', 0, 1.3, 0.68, 0.6, 0.05, 40, 3000)], [L('611721', 0, 1.45, 0.72, 1, 0, 40, 3500, 0.03, 0.5), L('826421', 26.32, 1.3, 0.66, 0.7, 0.05, 55, 3500, 0.1, 0.5)]], 0.2, 2.2),
    'ronco': ([[L('610801', 0, 1.35, 0.55, 1, 0, 32, 1800, 0.12, 0.7)], [L('559600', 8.4, 1.3, 0.6, 1, 0, 32, 1800, 0.12, 0.7), L('437937', 14.0, 1.4, 0.5, 0.5, 0.1, 35, 1500, 0.2, 0.8)]], 0.08, 1.4),
    'patada': ([[L('849186', 2.10, 0.65, 0.66, 1, 0, 40, 3200), L('610801', 0.1, 0.7, 0.75, 0.6, 0, 40, 2500)], [L('849186', 0.74, 0.65, 0.64, 1, 0, 40, 3200), L('559600', 9.3, 0.5, 0.7, 0.6, 0, 35, 2500)], [L('610801', 0, 0.85, 0.72, 1, 0, 40, 3000), L('849186', 2.10, 0.6, 0.58, 0.5, 0.03, 40, 2600)]], 0.12, 1.3, 0.2),
    'bufada': ([[L('538697', 9.28, 0.8, 0.58, 1, 0, 40, None, 0.08)], [L('538697', 5.12, 0.6, 0.54, 1, 0, 40, None, 0.08)]], 0.05, 1.2),
    'pata': ([[L('543385', 0, 0.6, 0.74, 0.8, 0.02, 90), L('819656', 0.36, 0.5, 0.78, 1, 0, 40, 900), L('342535', 0.18, 0.28, 0.8, 0.5, 0, 45, 700)], [L('543385', 1.14, 0.4, 0.72, 0.8, 0.02, 90), L('346695', 0.60, 0.4, 0.68, 1, 0, 40, 900), L('342535', 0.48, 0.4, 0.8, 0.5, 0, 45, 700)], [L('543385', 3.84, 0.6, 0.76, 0.8, 0.02, 90), L('819656', 0.36, 0.5, 0.72, 1, 0, 40, 900), L('389630', 0.18, 0.5, 0.8, 0.5, 0, 45, 800)]], 0.05, 1.1),
    'cava': ([[L('506875', 7.66, 0.55, 0.62, 1, 0, 60, 7000, 0.03)], [L('506875', 26.34, 0.55, 0.62, 1, 0, 60, 7000, 0.03)]],),
    'gelo': ([[L('342546', 3.90, 0.6, 0.72), L('719973', 0, 0.8, 0.7, 0.8), L('457531', 0.16, 0.5, 0.8, 0.6, 0, 50, 600)], [L('342546', 2.28, 0.75, 0.7), L('177225', 0, 1.6, 0.75, 0.6), L('669714', 0.10, 0.9, 0.8, 0.6, 0, 50, 600)], [L('377484', 1.44, 1.0, 0.72), L('262635', 0.48, 0.5, 0.7, 0.6), L('457531', 2.98, 0.6, 0.8, 0.6, 0, 50, 600)]], 0.08, 1.4),
    'gelos': ([[L('377484', 1.44, 3.6, 0.9, 0.9, 0, 50, None, 0.01, 1.2), L('457531', 0.16, 1.0, 0.6, 0.9, 0, 40, 900), L('342546', 2.28, 2.2, 0.8, 0.8, 0.1), L('719973', 0, 0.8, 0.62, 0.9), L('329744', 5.5, 2.4, 0.8, 0.5, 0.5, 60, None, 0.1, 1.0)]], 0.12, 2),
    'nevasca': ([[L('117611', 3.3, 5.0, 0.84, 0.8, 0, 50, None, 0.5, 2.6), L('117136', 9.0, 6.0, 1.0, 0.8, 0, 40, None, 0.3, 3.0), L('669714', 0.10, 1.7, 0.5, 0.8, 0, 38, 400, 0.1, 1.5), L('611721', 2.3, 3.4, 0.55, 0.45, 0.1, 40, 1600, 0.3, 1.8)]], 0.1, 2.4),
    'sopro': ([[L('538697', 9.30, 0.8, 0.34, 1, 0, 50, None, 0.2, 1.2), L('117611', 28.4, 2.9, 0.8, 0.6, 0, 60, None, 0.25, 1.8)]], 0.05, 1.6),
    'puxa_ar': ([[L('717167', 0.05, 1.15, 0.5, 1, 0, 50, None, 1.3, 0.35), L('610801', 0, 1.2, 0.5, 0.3, 0.5, 35, 900, 0.3, 0.6)]], 0.06, 1.2),
    'galhada': ([[L('202102', 2.40, 1.1, 0.68), L('164472', 0, 0.5, 0.7, 0.8)], [L('473526', 0.42, 1.1, 0.66), L('109359', 1.0, 0.5, 0.75, 0.8)]], 0.05),
    'sineta': ([[L('204922', 6.90, 0.95, 0.95, 1, 0, 350, None, 0.02, 0.5)], [L('204922', 8.72, 0.95, 0.95, 1, 0, 350, None, 0.02, 0.5)], [L('546844', 2.86, 0.9, 0.8, 1, 0, 350, 9000, 0.02, 0.5)]],),
    'coracao': ([[L('164648', 2.24, 0.9, 0.8, 1, 0, 42, 400, 0.03, 0.3)]],),
    'degelo': ([[L('546537', 8.0, 7.6, 0.95, 0.8, 0, 120, None, 1.2, 2.6), L('609772', 0, 7.0, 0.95, 0.6, 0.2, 200, None, 0.1, 2.0), L('204922', 6.2, 2.8, 0.9, 0.5, 1.6, 350, None, 0.4, 1.4)]], 0.12, 2.5),
    # the warden of the harvest: a stake, a root, straw, old rope, pans, crows, a scythe that was really mowing, and a door for a throat
    'estaca': ([[L('443630', 0, 0.19, 0.42, 1, 0, 45), L('819656', 0.36, 0.5, 0.74, 0.9, 0, 40, 900), L('525268', 4.85, 0.5, 0.9, 0.25, 0.05, 200)], [L('443631', 0, 0.1, 0.34, 1, 0, 45), L('346695', 0.60, 0.4, 0.72, 0.9, 0, 40, 900), L('377552', 0.05, 0.6, 0.8, 0.25, 0.04, 120)], [L('443630', 0, 0.19, 0.36, 1, 0, 45), L('346695', 0.60, 0.4, 0.8, 0.9, 0, 40, 900), L('525268', 7.0, 0.5, 0.9, 0.25, 0.05, 200)]], 0.06, 1.0),
    'raiz': ([[L('525268', 2.75, 0.8, 0.78, 1, 0, 120, None, 0.06, 0.4), L('506875', 7.66, 0.55, 0.55, 0.7, 0, 50, 2500, 0.03)], [L('525268', 4.75, 0.8, 0.76, 1, 0, 120, None, 0.06, 0.4), L('506875', 26.34, 0.55, 0.55, 0.7, 0, 50, 2500, 0.03)], [L('525268', 6.9, 0.8, 0.74, 1, 0, 120, None, 0.06, 0.4), L('506875', 7.66, 0.55, 0.5, 0.7, 0, 50, 2500, 0.03)]], 0, 1, 0.18),
    'palha': ([[L('387338', 0.3, 1.2, 0.85, 1, 0, 200, 9000, 0.1, 0.6)], [L('387338', 7.6, 1.2, 0.85, 1, 0, 200, 9000, 0.1, 0.6)]],),
    'range': ([[L('377552', 0, 0.92, 0.66, 1, 0, 60, None, 0.03)], [L('502511', 0, 0.9, 0.62, 1, 0, 60, None, 0.03)], [L('326460', 1.5, 1.0, 0.72, 1, 0, 60, None, 0.03)], [L('273466', 3.5, 1.2, 0.7, 1, 0, 50, None, 0.1, 0.4)]], 0.08, 1.2),
    'parte': ([[L('443293', 0, 0.85, 0.7), L('254735', 7.3, 0.8, 0.8, 0.5, 0.06, 80)], [L('660471', 2.25, 0.8, 0.62, 1, 0, 50), L('443293', 0, 0.8, 0.6, 0.7)]], 0.08, 1.3),
    'latas': ([[L('209002', 1.15, 1.2, 0.82, 1, 0, 150, 6500, 0.01, 0.5)], [L('366084', 1.55, 0.9, 0.85, 1, 0, 150, 6500, 0.02, 0.4)], [L('366084', 3.7, 0.9, 0.82, 1, 0, 150, 6500, 0.02, 0.4)]], 0.05, 1.0, 0.1),
    'grasno': ([[L('536732', 0.05, 0.95, 0.86, 1, 0, 200)], [L('512781', 0, 0.75, 0.84, 1, 0, 200)], [L('328846', 0, 1.3, 0.82, 1, 0, 200, None, 0.02, 0.4)], [L('56234', 0.5, 0.9, 0.84, 1, 0, 200, None, 0.03, 0.3)]], 0.14, 2.0),
    'bando': ([[L('56234', 0, 3.6, 0.9, 1, 0.1, 200, None, 0.02, 1.2), L('241032', 0.05, 2.2, 0.8, 0.9, 0, 60), L('19295', 5.8, 2.6, 0.85, 0.8, 0.1, 80, None, 0.05, 1.2)]], 0.14, 2.4),
    'asas': ([[L('389634', 0.05, 0.6, 0.75, 1, 0, 60), L('386706', 0.6, 0.5, 0.9, 0.6)], [L('19295', 6.5, 0.9, 0.8, 1, 0, 60, None, 0.05, 0.3)]],),
    'foice': ([[L('251660', 0.08, 0.95, 0.72, 1, 0, 90), L('507470', 2.02, 0.65, 0.5, 0.8, 0.08, 90)], [L('251660', 3.2, 0.9, 0.7, 1, 0, 90), L('507470', 0.82, 0.6, 0.48, 0.8, 0.08, 90)], [L('251660', 6.3, 0.9, 0.7, 1, 0, 90), L('507470', 4.56, 0.55, 0.47, 0.8, 0.08, 90)]], 0.05, 1.2, 0.42),
    'gira': ([[L('719638', 0, 1.65, 0.8, 1, 0, 60, None, 0.06, 0.4), L('507470', 2.02, 0.65, 0.6, 0.5, 0.2, 150)]],),
    'uivo': ([[L('257631', 0, 4.4, 0.95, 1, 0, 60, 4500, 0.06, 1.1), L('346267', 1.9, 2.6, 0.62, 0.45, 0.2, 90, 3500, 0.25, 1.2), L('56234', 0.4, 2.6, 0.55, 0.3, 0.1, 150, 4000, 0.1, 1.0)]], 0.28, 3.0),
    'uivo_curto': ([[L('257631', 1.05, 1.15, 1.0, 1, 0, 60, 4500, 0.05, 0.5), L('273466', 2.0, 1.1, 0.8, 0.5, 0.02, 80, 4000, 0.06, 0.4)], [L('133974', 0.15, 1.3, 0.85, 1, 0, 60, 5000, 0.04, 0.5), L('502511', 0, 0.9, 0.7, 0.45, 0, 80)]], 0.16, 1.8),
    'rosno': ([[L('370036', 1.35, 1.25, 0.82, 1, 0, 45, 3200, 0.1, 0.5), L('326460', 1.5, 1.0, 0.6, 0.3, 0.1, 80, 4000, 0.1)], [L('133974', 1.0, 1.3, 0.72, 1, 0, 45, 3200, 0.1, 0.6)]], 0.1, 1.3)}


ALL = {n: len(v[0]) for n, v in VOICES.items()}
FAR = 40                                                                 # blocks at which a sound of volume 1 is gone


def make(a):
    name, i = a; cuts, *rest = VOICES[name]; y = voice(cuts[i], *rest); f = os.path.join(ASSETS, 'sounds', 'guardian', '%s_%d.ogg' % (name, i + 1))
    soundfile.write(f, y.astype(np.float32), SR, format='OGG', subtype='VORBIS', compression_level=0.6); return name, i, len(y) / SR, os.path.getsize(f), np.abs(y).max(), heard(y)[1] / SR


def credits():
    used = {}
    for n, (cuts, *_) in VOICES.items():
        for c in cuts:
            for q in c: used.setdefault(q[0], []).append(n)
    out = ['Vozes do Cavaleiro sem Juramento, do Sineiro Afogado, do Coroado do Inverno e do Guarda da Seara: Heartforge', 'Recortes das previas do Freesound, todas CC0 (https://creativecommons.org/publicdomain/zero/1.0/). Recorte, velocidade, filtro, sobreposicao e volume.', '']
    for i in sorted(used, key=int):
        d = json.load(open(os.path.join(RAW, i + '.json'), encoding='utf8')); out.append('%s, de %s (%s)\n  https://freesound.org/s/%s/' % (d['titulo'], d['autor'], ', '.join(dict.fromkeys(used[i])), i))
    open(os.path.join(ASSETS, 'sounds', 'guardian', 'CREDITOS.txt'), 'w', encoding='utf8', newline='\n').write('\n'.join(out) + '\n')


def pagina(boss):
    """What a stage page needs to sound like the game: the table of this boss and the files it names."""
    import base64
    b = json.load(open(os.path.join(HERE, 'sons.json'), encoding='utf8')); m = b[boss]; used = {q[0] for L in m['ev'].values() for q in L} | {q[1] for L in m['falas'].values() for q in L} | {m.get('sempre', ['agua'])[0]} | ({'agua'} if 'molhado' in m else set())
    assert used <= set(ALL), used - set(ALL)
    return {'mesa': m, 'pico': b['pico'], 'voz': {n: [base64.b64encode(open(os.path.join(ASSETS, 'sounds', 'guardian', '%s_%d.ogg' % (n, i + 1)), 'rb').read()).decode() for i in range(ALL[n])] for n in sorted(used)}}


if __name__ == '__main__':
    os.makedirs(os.path.join(ASSETS, 'sounds', 'guardian'), exist_ok=True)
    for i in sorted({q[0] for cuts, *_ in VOICES.values() for c in cuts for q in c}): fetch(i)
    credits()
    with Pool(8) as p: done = p.map(make, [(n, i) for n in ALL if not sys.argv[1:] or n in sys.argv[1:] for i in range(ALL[n])], 1)
    path = os.path.join(ASSETS, 'sounds.json'); book = json.load(open(path, encoding='utf8'))
    for name, n in ALL.items():
        book['guardian.' + name] = {'subtitle': 'comamigos_balance.subtitle.guardian.' + name, 'sounds': [{'name': 'comamigos_balance:guardian/%s_%d' % (name, i + 1), 'attenuation_distance': FAR} for i in range(n)]}
    json.dump(book, open(path, 'w', encoding='utf8', newline='\n'), ensure_ascii=False, indent=2)
    table = json.load(open(os.path.join(HERE, 'sons.json'), encoding='utf8')); table.pop('_')
    json.dump(table, open(os.path.join(ASSETS, '..', '..', 'heartforge_guardians', 'sons.json'), 'w', encoding='utf8', newline='\n'), separators=(',', ':'))
    for q in done: print('%-14s %d %5.2f s %4d KB pico %.2f em %.2f s' % (*q[:3], q[3] >> 10, *q[4:]))
    print('KB', sum(q[3] for q in done) >> 10)
