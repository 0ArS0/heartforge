"""The voices of the guardians, made from nothing: thuds, hooves, iron, chain, bell, horn. Writes the .ogg files and their entries in sounds.json.
usage: python sons.py"""
import json
import os
import numpy as np
import soundfile
SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', 'src', 'main', 'resources', 'assets', 'comamigos_balance')
rng = np.random.default_rng(7)


def t(s): return np.arange(int(s * SR)) / SR
def noise(s): return rng.standard_normal(int(s * SR))


def band(x, lo, hi, soft=0.35):
    """Keeps what sounds between two heights, with soft edges (octaves)."""
    f = np.maximum(np.fft.rfftfreq(len(x), 1 / SR), 1e-3)
    g = 1 / (1 + np.exp(-np.log2(f / lo) / soft * 4)) / (1 + np.exp(np.log2(f / hi) / soft * 4))
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))


def fall(s, a, b, k):
    """A tone that drops from a to b Hz."""
    u = t(s)
    return np.sin(2 * np.pi * np.cumsum(b + (a - b) * np.exp(-u * k)) / SR)


def env(s, attack, decay): u = t(s); return np.minimum(1, u / max(attack, 1e-4)) * np.exp(-u / decay)
def at(out, x, when, g=1.0): i = int(when * SR); n = min(len(x), len(out) - i); out[i:i + n] += x[:n] * g; return out


def room(x, s=1.2, wet=0.25, dark=1800):
    """The place answers."""
    n = noise(s) * np.exp(-t(s) / (s / 5)); n = band(n, 60, dark); n /= np.sqrt((n ** 2).sum())
    N = len(x) + len(n); y = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(n, N), N)
    out = np.zeros(N); out[:len(x)] += x; return out + y * wet * (np.abs(x).max() / max(1e-9, np.abs(y).max())) * 1.0


def thud(s=0.9, a=74, b=34, k=14, d=0.22): return fall(s, a, b, k) * env(s, 0.003, d)
def grit(s, lo, hi, d): return band(noise(s), lo, hi) * env(s, 0.002, d)


def metal(s, parts, d, bright=1.0):
    u = t(s); y = np.zeros(len(u))
    for f, g in parts: y += g * np.sin(2 * np.pi * f * u + rng.uniform(0, 6)) * np.exp(-u / (d * (400 / max(f, 200)) ** (0.55 / bright)))
    return y


BELL = [0.5, 1, 1.188, 1.506, 2, 2.52, 2.67, 3.01, 4.17, 5.43]
def bell(f, s, strike=1.0, d=2.4):
    u = t(s); y = np.zeros(len(u))
    for i, r in enumerate(BELL):
        g = [0.9, 1, 0.75, 0.45, 0.7, 0.3, 0.3, 0.25, 0.16, 0.1][i]
        y += g * np.exp(-u / (d / (0.55 + r * 0.5))) * (np.sin(2 * np.pi * f * r * u) + 0.6 * np.sin(2 * np.pi * f * r * 1.0035 * u + 1))
    y = y * np.minimum(1, u / 0.004)
    return at(y, grit(0.15, 700, 5000, 0.02), 0, strike * 1.2)


def clink(f=1500): return metal(0.35, [(f * r, g) for r, g in ((1, 1), (1.47, 0.7), (2.09, 0.5), (2.9, 0.35), (3.7, 0.2))], 0.05) + grit(0.35, 2500, 9000, 0.006) * 0.6


def casco(i):
    y = np.zeros(int(0.8 * SR)); at(y, thud(0.7, 120, 46, 30, 0.10), 0, 1.0); at(y, grit(0.4, 250, 1500, 0.035), 0, 0.55); at(y, grit(0.5, 900, 4200, 0.06), 0.02, 0.14)
    for k in range(3): at(y, clink(900 + 260 * k + 90 * i), 0.03 + 0.045 * k + rng.uniform(0, 0.02), 0.05)
    return room(y, 0.9, 0.18)
def passo(i):
    y = np.zeros(int(1.5 * SR)); at(y, thud(1.3, 84, 31, 11, 0.30), 0, 1.2); at(y, grit(0.8, 90, 700, 0.10), 0, 0.9); at(y, grit(0.9, 700, 3800, 0.16), 0.03, 0.12); at(y, thud(0.9, 60, 36, 9, 0.2), 0.13, 0.5)
    for k in range(4): at(y, clink(520 + 140 * k + 60 * i), 0.06 + 0.07 * k + rng.uniform(0, 0.03), 0.035)
    return room(y, 1.3, 0.24, 1200)
def longe(i):
    y = np.zeros(int(1.9 * SR)); at(y, thud(1.7, 62 - 4 * i, 29, 8, 0.38), 0, 1.0); at(y, band(noise(1.2), 30, 150) * env(1.2, 0.01, 0.25), 0, 1.3); return room(y, 2.0, 0.5, 260)
def agua(i):
    y = np.zeros(int(1.3 * SR)); at(y, band(noise(1.1), 350, 3000) * env(1.1, 0.012, 0.17), 0, 1); at(y, band(noise(1.0), 1500, 7000) * env(1.0, 0.08, 0.2), 0.05, 0.4)
    for k in range(9): f = rng.uniform(500, 1600); at(y, fall(0.07, f, f * 1.7, 20) * env(0.07, 0.004, 0.02), 0.2 + rng.uniform(0, 0.8), 0.16)
    return y
def corte(i):
    s = 0.62; u = t(s); a = np.exp(-((u - 0.27) / 0.10) ** 2); return band(noise(s), 180, 900) * a + band(noise(s), 900, 3200) * np.exp(-((u - 0.29) / 0.06) ** 2) * 0.35
def baque(i):
    y = np.zeros(int(2.2 * SR)); at(y, thud(1.9, 96, 27, 9, 0.42), 0, 1.5); at(y, grit(1.0, 60, 900, 0.14), 0, 1.5); at(y, grit(0.5, 900, 5000, 0.03), 0, 0.5)
    for k in range(26): f = rng.uniform(250, 1600); at(y, grit(0.16, f, f * 2.2, rng.uniform(0.008, 0.03)), 0.08 + rng.exponential(0.28) % 1.6, rng.uniform(0.06, 0.28))
    return room(y, 1.8, 0.3, 1400)
def corrente(i):
    y = np.zeros(int(1.0 * SR))
    for k in range(13): at(y, clink(rng.uniform(600, 1500)), rng.uniform(0, 0.55) ** 1.2, rng.uniform(0.25, 1))
    return room(y, 0.6, 0.15, 4000)
def sino(i): return room(bell(92, 6.5), 2.5, 0.25, 900)
def sino_surdo(i):
    y = bell(92 * 1.0, 1.2, 1.3, 0.35); at(y, thud(0.6, 130, 70, 20, 0.07), 0, 1.2); return room(y, 0.8, 0.15)
def ferro(i):
    f = 300 + 60 * i; y = metal(1.5, [(f * r, g) for r, g in ((1, 1), (1.52, 0.9), (2.27, 0.7), (3.11, 0.55), (4.03, 0.4), (5.6, 0.25), (7.3, 0.15))], 0.28); at(y, grit(0.3, 800, 7000, 0.02), 0, 1.4); at(y, thud(0.5, 150, 70, 22, 0.06), 0, 1.5); return room(y, 1.0, 0.2, 3000)
def carne(i):
    y = np.zeros(int(0.6 * SR)); at(y, thud(0.5, 120, 60, 22, 0.07), 0, 1); at(y, grit(0.4, 200, 1400, 0.04), 0, 0.8); at(y, band(noise(0.4), 1500, 5000) * env(0.4, 0.02, 0.06), 0.02, 0.25); return y
def brasas(i):
    s = 5.0; u = t(s); y = band(noise(s), 120, 900) * np.minimum(1, u / 0.8) * np.exp(-u / 2.2) * 0.35
    for k in range(70): at(y, grit(0.05, 1200, 7000, 0.006), rng.uniform(0.1, 4.4), rng.uniform(0.05, 0.4))
    return room(y + 0.25 * np.sin(2 * np.pi * 55 * u) * np.exp(-u / 1.8), 2.0, 0.4)
def horn(f, s, bend):
    u = t(s); ff = f * (1 - bend * np.exp(-u * 5)) * (1 + 0.006 * np.sin(2 * np.pi * 4.6 * u) * np.minimum(1, u)); p = 2 * np.pi * np.cumsum(ff) / SR; a = np.minimum(1, u / 0.35) * np.minimum(1, (s - u) / 0.9)
    return sum(np.sin(p * k + k) * (0.8 ** k) * a ** (1 + k * 0.28) for k in range(1, 15))
def trompa(i):
    y = np.zeros(int(4.6 * SR)); at(y, horn(73.4, 4.2, 0.10), 0, 1); at(y, horn(110, 3.9, 0.08), 0.25, 0.55); at(y, band(noise(4.2), 200, 1500) * np.minimum(1, t(4.2) / 0.6) * np.minimum(1, (4.2 - t(4.2)) / 1), 0, 0.10); return room(y, 3.0, 0.5, 1300)
def desafio(i):  # the drowned throat
    s = 3.4; u = t(s); ff = 48 + 9 * np.sin(2 * np.pi * 0.35 * u) + 2.2 * band(noise(s), 2, 9) / 0.02 * 0.01; p = 2 * np.pi * np.cumsum(ff) / SR; saw = sum(np.sin(p * k) / k for k in range(1, 40))
    y = band(saw, 90, 420) + 0.6 * band(saw, 600, 1100) + 0.35 * band(noise(s), 300, 1200) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * u)); y *= np.minimum(1, u / 0.5) * np.minimum(1, (s - u) / 1.1)
    for k in range(26): f = rng.uniform(160, 420); at(y, fall(0.13, f, f * 1.8, 12) * env(0.13, 0.01, 0.04), rng.uniform(0.4, 3.0), 0.35)
    return room(y, 2.5, 0.45, 900)


ALL = {'casco': 3, 'passo': 3, 'longe': 2, 'agua': 3, 'corte': 3, 'baque': 3, 'corrente': 3, 'sino': 1, 'sino_surdo': 2, 'ferro': 3, 'carne': 2, 'brasas': 1, 'trompa': 1, 'desafio': 1}
if __name__ == '__main__':
    out = os.path.join(ASSETS, 'sounds', 'guardian'); os.makedirs(out, exist_ok=True)
    path = os.path.join(ASSETS, 'sounds.json'); book = json.load(open(path, encoding='utf8')); size = 0
    for name, n in ALL.items():
        for i in range(n):
            y = globals()[name](i); y = np.tanh(y / np.abs(y).max() * 1.35) * 0.9; k = int(0.02 * SR); y[-k:] *= np.linspace(1, 0, k); f = os.path.join(out, '%s_%d.ogg' % (name, i + 1))
            soundfile.write(f, y.astype(np.float32), SR, format='OGG', subtype='VORBIS'); size += os.path.getsize(f)
        book['guardian.' + name] = {'subtitle': 'comamigos_balance.subtitle.guardian.' + name, 'sounds': ['comamigos_balance:guardian/%s_%d' % (name, i + 1) for i in range(n)]}
    json.dump(book, open(path, 'w', encoding='utf8', newline='\n'), ensure_ascii=False, indent=2); print('KB', size >> 10)
