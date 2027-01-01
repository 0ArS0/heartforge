"""The voices of the guardians, made from nothing: thuds, hooves, iron, chain, bell, horn, throats, fire, water, ice. Writes the .ogg files and their entries
in sounds.json. What plays at each instant of each blow is in sons.json, read by the stage pages and by the game alike.
usage: python sons.py [names]"""
import json
import os
import sys
import zlib
from multiprocessing import Pool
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


def env(s, attack, decay): u = t(s); return np.minimum(1, u / max(attack, 1e-4)) * np.exp(-u / decay) * np.minimum(1, (s - u) / (0.3 * s))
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


# ---- throats: a pulse from the folds, shaped by a mouth that moves, torn by its own roughness
def curve(u, *k):
    """Through the points (when 0-1, value), softly."""
    x = u / u[-1]; y = np.interp(x, [a for a, _ in k], [b for _, b in k]); n = max(3, len(u) // 24); w = np.hanning(n); return np.convolve(np.pad(y, n, mode='edge'), w / w.sum(), 'same')[n:-n]
def slow(n, lo, hi):
    """A wandering between -1 and 1."""
    y = band(rng.standard_normal(n), lo, hi, 0.2); return y / (np.abs(y).max() + 1e-9)
def mouth(f, F, floor=0.02): return sum(g / (1 + ((f - c) / (w / 2)) ** 2) for c, w, g in F) + floor
def shaped(x, gain, n=2048):
    """Noise through a mouth that moves: gain(heights, when 0-1)."""
    h = n // 4; w = np.hanning(n + 1)[:-1]; x = np.r_[np.zeros(n), x, np.zeros(n)]; out = np.zeros(len(x)); f = np.fft.rfftfreq(n, 1 / SR); L = len(x) - 2 * n
    for i in range(0, len(x) - n, h): out[i:i + n] += np.fft.irfft(np.fft.rfft(x[i:i + n] * w) * gain(f, min(1, max(0, (i - n / 2) / L))), n) * w
    return out[n:-n] / 1.5
def throat(s, pitch, F, tilt=0.9, rough=0.03, growl=0.5, breath=0.4, top=7000):
    """pitch: points of Hz. F: formants [(points of Hz, width, gain)]. growl: how much every second and third pulse falls short."""
    u = t(s); n = len(u); f = curve(u, *pitch) * (1 + rough * slow(n, 3, 14) + rough * 1.2 * slow(n, 30, 120)); p = 2 * np.pi * np.cumsum(f) / SR; step = 128
    c = [(curve(u, *q)[::step], w, g) for q, w, g in F]; y = np.zeros(n); at_ = np.arange(0, n, step)
    for k in range(1, int(top / f.min()) + 1):
        a = mouth(k * f[::step], c) * k ** -tilt * (k * f[::step] < top); y += np.interp(np.arange(n), at_, a) * np.sin(k * p + (k * 2.399) % 6.28)
    torn = (0.5 + 0.5 * np.cos(p / 2 + 1.5 * slow(n, 2, 9))) * 0.6 + (0.5 + 0.5 * np.cos(p / 3)) * 0.4; y = y / np.abs(y).max() * (1 - growl + growl * 2 * torn ** 1.5)
    b = shaped(noise(s), lambda h, w: mouth(h, [(np.interp(w * s, u[::step], q), z * 2.2, g) for q, z, g in c], 0.03)) if breath else 0
    return y + (b / np.abs(b).max() * breath * (0.45 + 0.55 * torn) if breath else 0)
def shape(y, rise, hold, fade): u = t(len(y) / SR + 1)[:len(y)]; return y * np.minimum(1, u / rise) ** 1.4 * np.where(u < hold, 1, np.exp(-np.maximum(0, u - hold) / fade)) * np.minimum(1, (u[-1] - u) / 0.05)
def hot(y, k): return np.tanh(y / np.abs(y).max() * k)
def mix(s, *parts):
    y = np.zeros(int(s * SR))
    for x, when, g in parts: k = int(min(0.25 * SR, 0.2 * len(x))); x = x / (np.abs(x).max() + 1e-9); x[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2; at(y, x, when, g)
    return y
def crackle(s, n, lo, hi, when, loud=0.3):
    """n small snaps; when() says the instant of each."""
    y = np.zeros(int((s + 0.2) * SR))
    for _ in range(n): f = np.exp(rng.uniform(np.log(lo), np.log(hi))); at(y, grit(0.1, f, f * 2, rng.uniform(0.002, 0.012)), min(s, max(0, when())), loud * rng.uniform(0.2, 1) ** 2)
    return y
def glass(f, d): return metal(d * 5, [(f * r, g) for r, g in ((1, 1), (2.32, 0.6), (4.25, 0.35), (6.63, 0.2))], d * 2.2, 0.6)
def whoosh(s, peak, lo, hi, q=1.1):
    """Air cut by something: the height rises and falls with its speed."""
    def g(f, w): v = np.exp(-((w - peak) / 0.17) ** 2); c = lo + (hi - lo) * v; return np.exp(-(np.log2(np.maximum(f, 20) / c) / q) ** 2) * v ** 1.3
    return shaped(noise(s), g)


# ---- the knight and his horse
def relincho(i):  # a dead horse screams: two heights that do not agree, and the chest under it
    s = 2.3 - 0.3 * i; F = [(((0, 700), (0.3, 1250), (1, 620)), 420, 1), (((0, 1700), (0.3, 2500), (1, 1500)), 600, 0.8), (((0, 3100), (1, 2800)), 900, 0.35)]
    u = t(s); trem = 1 + 0.45 * np.sin(2 * np.pi * (11.5 + 2 * i) * u) * np.minimum(1, u / 0.5)
    a = throat(s, ((0, 300), (0.14, 640 + 50 * i), (0.5, 520), (1, 210)), F, 0.35, 0.05, 0.30, 0.45, 9000) * trem; b = throat(s, ((0, 74), (0.2, 118), (1, 52)), [(((0, 240), (0.3, 420), (1, 200)), 200, 1), (((0, 800), (1, 620)), 300, 0.5)], 0.7, 0.05, 0.8, 0.3, 3000)
    return room(hot(shape(mix(s, (a, 0, 1), (b, 0.03, 0.8)), 0.06, s * 0.62, 0.32), 2.0), 2.4, 0.42, 1700)
def bufo(i):  # breath out of wide nostrils, the lips flap
    s = 0.95; u = t(s); flap = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(30 - 12 * u / s + 2 * slow(len(u), 2, 8)) / SR)) ** 2
    y = shaped(noise(s), lambda f, w: mouth(f, [(330 - 90 * w, 380, 1), (1150 - 300 * w, 800, 0.5), (2900, 2200, 0.12)], 0)); return room(shape(y * flap, 0.05, 0.25, 0.20), 0.8, 0.2, 1500)
def elmo(y): return y * 0.5 + 0.9 * shaped(y, lambda f, w: mouth(f, [(310, 90, 1), (640, 110, 0.8), (1270, 160, 0.5), (2150, 260, 0.25)], 0.03))     # a voice shut in a helm
def esforco(i):
    s = 0.72; k = (1, 0.9, 1.08)[i]
    y = throat(s, ((0, 82 * k), (0.25, 124 * k), (1, 62 * k)), [(((0, 420), (0.3, 640), (1, 380)), 150, 1), (((0, 980), (0.3, 1120), (1, 820)), 200, 0.6), (((0, 2400), (1, 2300)), 400, 0.2)], 0.75, 0.035, 0.55, 0.5, 5000)
    return room(hot(shape(elmo(y), 0.03, 0.22, 0.13), 1.8), 1.0, 0.25, 1500)
def brado(i):  # the oath, said without breath: one voice and its echo an octave under
    s = 3.0; F = [(((0, 340), (0.25, 620), (0.7, 560), (1, 320)), 150, 1), (((0, 820), (0.25, 1080), (1, 760)), 190, 0.65), (((0, 2350), (1, 2200)), 420, 0.22)]
    a = throat(s, ((0, 92), (0.18, 146), (0.65, 131), (1, 68)), F, 0.7, 0.03, 0.45, 0.45, 6000); b = throat(s, ((0, 47), (0.2, 72), (0.65, 66), (1, 34)), F, 0.6, 0.03, 0.7, 0.2, 4000)
    return room(hot(shape(elmo(mix(s, (a, 0, 1), (b, 0.05, 0.9))), 0.16, 2.1, 0.35), 2.0), 3.0, 0.5, 1400)
def espada(i):  # a blade as tall as a man
    s = 0.85; y = mix(s, (whoosh(s, 0.42, 120, 760, 0.9), 0, 1), (whoosh(s, 0.45, 900, 4200, 0.7), 0, 0.28)); return room(mix(1.5, (y, 0, 1), (metal(1.0, [(f * (1 + 0.04 * i), g) for f, g in ((613, 1), (1471, 0.6), (2690, 0.35))], 0.30) * np.minimum(1, t(1.0) / 0.12), 0.34, 0.10)), 0.8, 0.16, 3000)
def risco(i):  # iron dragged on stone
    s = 1.1; u = t(s); g = 0.6 + 0.4 * slow(len(u), 14, 60); y = shaped(noise(s), lambda f, w: mouth(f, [(2100 + 500 * np.sin(9 * w), 260, 1), (3650, 380, 0.7), (980, 200, 0.5), (6100, 900, 0.3)], 0.02)); return shape(y * g, 0.05, 0.75, 0.14)
def fogo(i):  # it catches: the air goes in, and comes back burning
    s = 2.6; y = mix(s, (whoosh(0.7, 0.62, 200, 1100, 1.2), 0, 0.5), (thud(1.6, 92, 30, 8, 0.45), 0.36, 1), (shaped(noise(2.0), lambda f, w: np.exp(-(np.log2(np.maximum(f, 20) / (170 + 900 * np.exp(-w * 5))) / 1.5) ** 2) * np.exp(-w * 3.4)), 0.36, 1.0), (crackle(1.9, 60, 1500, 7000, lambda: rng.exponential(0.5)), 0.45, 0.35)); return room(hot(y, 1.5), 1.8, 0.28, 1500)
def roda(i):  # a ring of fire running away over the ground
    s = 2.1; flut = 0.72 + 0.28 * slow(int(s * SR), 9, 26); return room(mix(s, (shaped(noise(s), lambda f, w: np.exp(-(np.log2(np.maximum(f, 20) / (620 * np.exp(-1.7 * w) + 110)) / 1.3) ** 2) * min(1, w * 14) * np.exp(-2.6 * w)) * flut, 0, 1), (crackle(1.6, 46, 1400, 6500, lambda: rng.uniform(0, 1.6)), 0, 0.22), (thud(1.2, 70, 34, 7, 0.3), 0, 0.7)), 1.4, 0.25, 1300)
def chama(i):  # the blade that burns, for as long as he holds it
    s = 1.8; flut = 0.6 + 0.4 * slow(int(s * SR), 5, 22); y = band(noise(s), 110, 620) * flut; return shape(mix(s, (y, 0, 1), (crackle(1.7, 26, 1200, 6000, lambda: rng.uniform(0, 1.7)), 0, 0.3)), 0.35, 1.2, 0.25)


# ---- the ringer and the water
def gemido(i):  # he groans through a chest full of water
    s = (1.5, 1.2, 1.7)[i]; k = (1, 1.14, 0.9)[i]; y = throat(s, ((0, 46 * k), (0.3, 71 * k), (1, 38 * k)), [(((0, 200), (0.35, 360), (1, 190)), 110, 1), (((0, 560), (0.35, 760), (1, 520)), 170, 0.5), (((0, 1500), (1, 1350)), 350, 0.14)], 0.8, 0.05, 0.75, 0.35, 3200)
    z = crackle(s, 0, 1, 2, lambda: 0)
    for _ in range(14): f = rng.uniform(140, 420); at(z, fall(0.12, f, f * 1.9, 14) * env(0.12, 0.01, 0.035), rng.uniform(0.1, s * 0.8), rng.uniform(0.3, 1))
    return room(hot(shape(mix(s, (y, 0, 1), (z, 0, 0.35)), 0.12, s * 0.5, 0.25), 1.7), 2.0, 0.4, 800)
def zunido(i):  # the chain goes round over his head: air, and the links that count
    s = 0.95; z = np.zeros(int(s * SR))
    for k in range(10): at(z, clink(rng.uniform(700, 1700)), 0.12 + 0.6 * k / 10 + rng.uniform(0, 0.03), np.exp(-((k - 5) / 3.0) ** 2) * rng.uniform(0.4, 1))
    return mix(s, (whoosh(s, 0.5, 70, 330 + 50 * i, 0.9), 0, 1), (z, 0, 0.22))
def arrasto(i):  # links running over stone under water
    s = 1.4; z = np.zeros(int(s * SR))
    for k in range(34): at(z, clink(rng.uniform(420, 1150)), 1.05 * k / 34 + rng.uniform(0, 0.025), rng.uniform(0.25, 1))
    return room(mix(s, (z, 0, 1), (band(noise(1.3), 90, 480) * (0.6 + 0.4 * slow(int(1.3 * SR), 8, 30)) * np.minimum(1, (1.3 - t(1.3)) / 0.3), 0, 0.6)), 0.8, 0.2, 2200)
def mergulho(i):  # a ton of iron into knee-deep water
    y = mix(2.0, (thud(1.6, 118 - 8 * i, 30, 11, 0.36), 0, 1.2), (band(noise(1.5), 160, 1700) * env(1.5, 0.006, 0.20), 0, 1.0), (band(noise(1.4), 1400, 8000) * env(1.4, 0.10, 0.28), 0.06, 0.42), (metal(0.9, ((171, 1), (263, 0.7), (409, 0.45)), 0.10), 0, 0.35))
    for _ in range(26): f = rng.uniform(380, 1500); at(y, fall(0.07, f, f * 1.7, 20) * env(0.07, 0.004, 0.018), 0.35 + rng.exponential(0.35) % 1.4, rng.uniform(0.03, 0.14))
    return room(hot(y, 1.5), 1.5, 0.28, 1400)
def borbulha(i):  # the water warns
    s = 1.3; y = np.zeros(int(s * SR))
    for k in range(60): w = rng.uniform(0, 1) ** 0.6; f = rng.uniform(130, 420) * (1 + w); at(y, fall(0.11, f, f * 1.8, 12) * env(0.11, 0.008, 0.03), w * 1.1, (0.3 + 0.7 * w) * rng.uniform(0.3, 1))
    return room(mix(s, (y, 0, 1), (band(noise(s), 30, 130) * np.linspace(0, 1, int(s * SR)) ** 1.5, 0, 0.7)), 0.8, 0.2, 900)
def jorro(i):  # and comes up
    s = 1.9; return room(hot(mix(s, (thud(1.2, 128, 36, 12, 0.24), 0, 1), (shaped(noise(1.7), lambda f, w: np.exp(-(np.log2(np.maximum(f, 20) / (260 + 1500 * min(1, w * 5))) / 1.5) ** 2) * min(1, w * 22) * np.exp(-3.4 * w)), 0, 1.1), (band(noise(1.3), 2500, 9000) * env(1.3, 0.25, 0.28), 0.3, 0.3)), 1.5), 1.0, 0.2, 1800)
def cheia(i):  # the whole lake stands up
    s = 4.6; u = t(s); g = np.minimum(1, u / 2.1) ** 2 * np.where(u < 2.3, 1, np.exp(-(u - 2.3) / 0.8)); y = mix(s, (shaped(noise(s), lambda f, w: np.exp(-(np.log2(np.maximum(f, 20) / (90 + 900 * min(1, w * 2.1) ** 2)) / 1.6) ** 2)) * g, 0, 1), (band(noise(s), 25, 90) * g, 0, 0.9), (thud(1.8, 80, 26, 6, 0.6), 2.25, 0.9)); return room(hot(y, 1.5), 2.6, 0.4, 1200)
def onda(i):  # the toll walks over the water
    s = 2.4; u = t(s); y = sum(g * np.sin(2 * np.pi * f * u) * np.exp(-u / d) for f, g, d in ((46, 1, 1.0), (46.6, 0.8, 1.0), (92, 0.6, 0.7), (109.3, 0.35, 0.5))) * (0.7 + 0.3 * np.sin(2 * np.pi * 6.5 * u)); return room(mix(s, (y, 0, 1), (shaped(noise(s), lambda f, w: np.exp(-(np.log2(np.maximum(f, 20) / (1500 * np.exp(-2 * w) + 260)) / 1.1) ** 2) * min(1, 9 * w) * np.exp(-2.4 * w)), 0, 0.5)), 1.5, 0.3, 1000)


# ---- the crowned
def fera(s, k, rise, hold, fade, open_=1.0):
    """A chest like a cave, and over it the long call of a stag: what was a beast before it was a winter."""
    low = throat(s, ((0, 38 * k), (rise, 74 * k), (0.6, 62 * k), (1, 33 * k)), [(((0, 190), (rise, 430 * open_), (0.65, 360 * open_), (1, 170)), 130, 1), (((0, 480), (rise, 860 * open_), (1, 430)), 200, 0.75), (((0, 1100), (rise, 1750), (1, 1000)), 380, 0.35), (((0, 2700), (1, 2500)), 800, 0.14)], 0.55, 0.07, 0.85, 0.75, 6000)
    mid = throat(s, ((0, 86 * k), (rise, 171 * k), (0.55, 149 * k), (1, 70 * k)), [(((0, 420), (rise, 780 * open_), (1, 380)), 220, 1), (((0, 1250), (rise, 1600), (1, 1100)), 360, 0.5)], 0.6, 0.06, 0.6, 0.3, 5000)
    call = throat(s, ((0, 240 * k), (rise * 1.3, 690 * k), (0.55, 840 * k), (0.8, 560 * k), (1, 250 * k)), [(((0, 700), (0.4, 1500), (1, 700)), 700, 1), (((0, 2600), (1, 2200)), 900, 0.35)], 0.9, 0.012, 0.15, 0.12, 8000)
    n = len(call); swell = curve(t(s), (0, 0), (0.25, 0.25), (0.55, 1), (0.85, 0.5), (1, 0)); return hot(shape(mix(s, (hot(low, 2.6), 0, 1), (mid, 0.02, 0.55), (call * swell[:n], 0, 0.34)), s * rise * 0.6, hold, fade), 2.0)
def bramido(i): s = (3.5, 3.1)[i]; return room(mix(s, (fera(s, (1, 0.9)[i], 0.2, s * 0.62, 0.42), 0, 1), (thud(2.4, 48, 25, 3, 0.9), 0.1, 0.5)), 3.4, 0.5, 1500)
def bramido_curto(i): return room(fera(1.5, (1.06, 0.95)[i], 0.16, 0.75, 0.22), 2.2, 0.38, 1400)
def ronco(i):  # low in the chest, before the blow
    s = (1.5, 1.9)[i]; y = throat(s, ((0, 27), (0.5, 35), (1, 25)), [(((0, 170), (0.5, 250), (1, 160)), 110, 1), (((0, 430), (0.5, 600), (1, 420)), 170, 0.6), (((0, 1300), (1, 1200)), 400, 0.16)], 0.35, 0.09, 0.6, 0.35, 2800); return room(hot(shape(y, 0.22, s * 0.6, 0.3), 1.8), 1.2, 0.22, 900)
def patada(i):  # the effort of it
    s = 0.9; k = (1, 0.88, 1.12)[i]; y = throat(s, ((0, 52 * k), (0.2, 98 * k), (1, 44 * k)), [(((0, 300), (0.22, 560), (1, 250)), 170, 1), (((0, 760), (0.22, 1150), (1, 680)), 260, 0.6), (((0, 2400), (1, 2100)), 600, 0.2)], 0.55, 0.07, 0.75, 0.7, 5000); return room(hot(shape(y, 0.04, 0.30, 0.15), 2.3), 1.5, 0.3, 1400)
def bufada(i):
    s = 1.5; u = t(s); y = shaped(noise(s), lambda f, w: mouth(f, [(210 - 60 * w, 240, 1), (620 - 160 * w, 460, 0.6), (2300, 2400, 0.14)], 0)); b = throat(s, ((0, 40), (0.2, 46), (1, 28)), [(((0, 180), (1, 140)), 120, 1), (((0, 480), (1, 380)), 200, 0.4)], 0.6, 0.08, 0.7, 0, 1800); return room(shape(mix(s, (y * (0.75 + 0.25 * slow(len(u), 18, 40)), 0, 1), (b, 0, 0.45)), 0.09 + 0.05 * i, 0.45, 0.32), 1.3, 0.26, 1300)
def neve(s, n, body):
    """Snow pressed until it groans: many small grains, and the packed tone under them."""
    return mix(s, (crackle(s * 0.8, n, 900, 5200, lambda: abs(rng.normal(0.10, 0.11)) * s), 0, 1), (band(noise(s), 380, 2100) * env(s, 0.03, 0.10 * s), 0, 0.9), (band(noise(s), 140, 420) * env(s, 0.02, 0.08 * s), 0, body))
def pata(i):
    y = mix(1.3, (thud(1.2, 76 - 5 * i, 27, 10, 0.34), 0, 1.25), (neve(0.9, 130, 0.8), 0.01, 0.50), (crackle(0.25, 7, 2600, 7800, lambda: rng.uniform(0.02, 0.12)), 0, 0.10)); return room(y, 1.1, 0.2, 900)
def cava(i): s = 0.8; return room(mix(s, (shaped(noise(s), lambda f, w: np.exp(-(np.log2(np.maximum(f, 20) / (700 + 1500 * w)) / 1.1) ** 2) * np.sin(np.pi * min(1, w * 1.25)) ** 1.5), 0, 1), (crackle(0.6, 120, 1100, 5600, lambda: rng.uniform(0.05, 0.55)), 0, 0.7)), 0.7, 0.14, 1800)
def gelo(i):  # one spike: the crack, the pop of the ground, the glass that is left ringing
    y = mix(1.6, (grit(0.06, 1800, 9000, 0.006), 0, 0.9), (thud(0.7, 170, 52, 20, 0.11), 0, 1.0), (band(noise(0.5), 500, 3800) * env(0.5, 0.002, 0.045), 0, 0.9), (crackle(0.9, 46, 2200, 9000, lambda: 0.02 + rng.exponential(0.20)), 0, 0.55))
    for _ in range(9): at(y, glass(np.exp(rng.uniform(np.log(950), np.log(3600))), rng.uniform(0.05, 0.14)), rng.exponential(0.10), rng.uniform(0.02, 0.10))
    return room(y, 1.5, 0.26, 3600)
def gelos(i):  # the ground opens all around
    y = mix(2.8, (thud(2.2, 82, 26, 6, 0.55), 0, 1.0), (band(noise(2.2), 40, 260) * env(2.2, 0.02, 0.45), 0, 0.8))
    for k in range(12): at(y, gelo(k % 3)[:int(1.3 * SR)], 0.045 * k + rng.uniform(0, 0.03), rng.uniform(0.35, 0.7))
    return room(hot(y, 1.5), 2.2, 0.3, 2600)
def vento(f, w, c, q=0.55): return np.exp(-(np.log2(np.maximum(f, 20) / c) / q) ** 2)
def nevasca(i):  # the winter leaves his chest
    s = 4.0; W = rng.uniform(-1, 1, 40); w_ = lambda w: np.interp(w * 39, np.arange(40), W)
    def g(f, w): a = min(1, w * 30) * np.exp(-2.5 * w); return a * (vento(f, w, 420 + 380 * np.exp(-4 * w), 1.5) + 1.3 * vento(f, w, 620 + 150 * w_(w), 0.10) + 0.9 * vento(f, w, 940 + 200 * w_(min(1, w + 0.1)), 0.08) + 0.35 * vento(f, w, 4200, 0.9))
    return room(hot(mix(s, (thud(2.8, 105, 23, 5, 0.8), 0, 1.2), (shaped(noise(s), g), 0, 1.0), (gelo(0), 0.0, 0.5), (gelo(1), 0.10, 0.35), (crackle(3.0, 90, 2500, 9500, lambda: rng.exponential(0.7)), 0.1, 0.22)), 1.6), 3.4, 0.42, 2000)
def sopro(i):  # what he keeps in there, breathed on you
    s = 2.9; W = rng.uniform(-1, 1, 30); w_ = lambda w: np.interp(w * 29, np.arange(30), W)
    def g(f, w): a = min(1, w * 9) * min(1, (1 - w) * 5); return a * (vento(f, w, 760 + 120 * w_(w), 1.2) + 1.5 * vento(f, w, 520 + 110 * w_(w), 0.09) + 1.2 * vento(f, w, 830 + 170 * w_(min(1, w + 0.15)), 0.07) + 0.5 * vento(f, w, 3600, 0.8))
    b = throat(s, ((0, 44), (0.2, 58), (0.8, 52), (1, 32)), [(((0, 240), (0.3, 420), (1, 240)), 180, 1), (((0, 700), (1, 620)), 260, 0.5)], 0.6, 0.08, 0.8, 0, 2600)
    return room(hot(mix(s, (shaped(noise(s), g), 0, 1), (shape(b, 0.2, 2.1, 0.3), 0, 0.5), (crackle(2.6, 120, 2600, 9500, lambda: rng.uniform(0.1, 2.5)), 0, 0.25)), 1.6), 2.0, 0.3, 2400)
def puxa_ar(i):  # the air goes in, the chest lights
    s = 1.5; u = t(s); y = shaped(noise(s), lambda f, w: (vento(f, w, 260 + 1100 * w ** 2, 0.9) + 0.9 * vento(f, w, 420 + 500 * w, 0.10)) * w ** 1.6); gl = sum(np.sin(2 * np.pi * f * u) for f in (587, 880, 1174.7, 1760)) * (u / s) ** 3; return room(shape(mix(s, (y, 0, 1), (gl, 0, 0.13)), 0.1, s * 0.94, 0.03), 1.8, 0.35, 2600)
def galhada(i):  # antlers: old dry wood and bone against something, and the ribbons' bells shaken
    y = np.zeros(int(1.2 * SR))
    for k in range(9): f = rng.uniform(300, 900); at(y, metal(0.25, [(f, 1), (f * 2.7, 0.5), (f * 5.1, 0.2)], 0.022) + grit(0.25, f, f * 4, 0.008), rng.exponential(0.06), rng.uniform(0.3, 1))
    return room(mix(1.9, (y, 0, 1), (thud(0.6, 130, 60, 18, 0.09), 0, 0.9), (sineta(i), 0.05, 0.22)), 1.0, 0.2, 2600)
def sineta(i):  # the small bells of the village, tied there by hand
    y = np.zeros(int(1.6 * SR))
    for k in range(4): f = (1046.5, 1244.5, 1568, 932.3)[(k + i) % 4] * rng.uniform(0.995, 1.005); at(y, metal(1.3, [(f, 1), (f * 2.76, 0.42), (f * 5.4, 0.16)], 0.42, 0.7), 0.02 + 0.13 * k * rng.uniform(0.6, 1.4), (1, 0.6, 0.45, 0.3)[k])
    return room(y, 1.6, 0.3, 5000)
def coracao(i):  # slow, far down, behind ice
    y = mix(1.1, (thud(0.6, 64, 36, 14, 0.12), 0, 1), (thud(0.6, 54, 32, 14, 0.11), 0.26, 0.7)); at(y, glass(740, 0.09), 0.01, 0.05); return room(y, 1.0, 0.25, 420)
def degelo(i):  # spring: water, and the bells of who asked for it
    s = 7.0; y = np.zeros(int(s * SR))
    for _ in range(34): f = rng.uniform(700, 2100); at(y, fall(0.10, f * 0.7, f, 30) * env(0.10, 0.002, 0.022), rng.uniform(0, 1) ** 0.7 * 6.2, rng.uniform(0.15, 0.6))
    u = t(s); ar = band(noise(s), 180, 900) * np.minimum(1, u / 1.2) * np.minimum(1, (s - u) / 2.5) * (0.6 + 0.4 * slow(len(u), 0.2, 0.9))
    return room(mix(s, (y, 0, 0.5), (ar, 0, 0.22), *[(metal(3.0, [(f, 1), (f * 2.76, 0.3)], 0.9, 0.6) * np.minimum(1, t(3.0) / 0.01), w, 0.34) for f, w in ((523.25, 0.9), (659.3, 1.7), (784, 2.5), (1046.5, 3.6), (784, 4.6))]), 3.0, 0.45, 4200)


ALL = {'casco': 3, 'passo': 3, 'longe': 2, 'agua': 3, 'corte': 3, 'baque': 3, 'corrente': 3, 'sino': 1, 'sino_surdo': 2, 'ferro': 3, 'carne': 2, 'brasas': 1, 'trompa': 1, 'desafio': 1,
       'relincho': 2, 'bufo': 2, 'esforco': 3, 'brado': 1, 'espada': 3, 'risco': 2, 'fogo': 1, 'roda': 2, 'chama': 2,
       'gemido': 3, 'zunido': 2, 'arrasto': 2, 'mergulho': 3, 'borbulha': 2, 'jorro': 2, 'cheia': 1, 'onda': 1,
       'bramido': 2, 'bramido_curto': 2, 'ronco': 2, 'patada': 3, 'bufada': 2, 'pata': 3, 'cava': 2, 'gelo': 3, 'gelos': 1, 'nevasca': 1, 'sopro': 1, 'puxa_ar': 1, 'galhada': 2, 'sineta': 3, 'coracao': 1, 'degelo': 1}
FAR = 40                                                                 # blocks at which a sound of volume 1 is gone


def loud(y):
    """Everyone heard at the same weight: what matters is the loudest tenth of a second, not the tallest peak."""
    y = y - y.mean(); h = np.fft.rfft(y); f = np.fft.rfftfreq(len(y), 1 / SR); ear = np.fft.irfft(h * (f / 250) / np.sqrt(1 + (f / 250) ** 2), len(y))     # the ear cares less for what is very low
    n = SR // 10; e = np.sqrt(np.convolve(ear ** 2, np.ones(n) / n, 'same').max()); y = np.tanh(y / e * 0.24 * 1.15) * 0.92
    heard = np.flatnonzero(np.abs(y) > 0.006); y = y[:min(len(y), heard[-1] + SR // 20)]; k = int(0.05 * SR); y[-k:] *= np.linspace(1, 0, k); return y


def make(a):
    global rng
    name, i = a; rng = np.random.default_rng(zlib.crc32(('%s%d' % a).encode())); y = loud(globals()[name](i)); f = os.path.join(ASSETS, 'sounds', 'guardian', '%s_%d.ogg' % (name, i + 1))
    soundfile.write(f, y.astype(np.float32), SR, format='OGG', subtype='VORBIS', compression_level=0.8); return name, i, len(y) / SR, os.path.getsize(f), np.abs(y).max()


def pagina(boss):
    """What a stage page needs to sound like the game: the table of this boss and the files it names."""
    import base64
    b = json.load(open(os.path.join(HERE, 'sons.json'), encoding='utf8')); m = b[boss]; used = {q[0] for L in m['ev'].values() for q in L} | {q[1] for L in m['falas'].values() for q in L} | {m.get('sempre', ['agua'])[0]} | ({'agua'} if 'molhado' in m else set())
    assert used <= set(ALL), used - set(ALL)
    return {'mesa': m, 'pico': b['pico'], 'voz': {n: [base64.b64encode(open(os.path.join(ASSETS, 'sounds', 'guardian', '%s_%d.ogg' % (n, i + 1)), 'rb').read()).decode() for i in range(ALL[n])] for n in sorted(used)}}


if __name__ == '__main__':
    os.makedirs(os.path.join(ASSETS, 'sounds', 'guardian'), exist_ok=True)
    with Pool(8) as p: done = p.map(make, [(n, i) for n in ALL if not sys.argv[1:] or n in sys.argv[1:] for i in range(ALL[n])], 1)
    path = os.path.join(ASSETS, 'sounds.json'); book = json.load(open(path, encoding='utf8'))
    for name, n in ALL.items():
        book['guardian.' + name] = {'subtitle': 'comamigos_balance.subtitle.guardian.' + name, 'sounds': [{'name': 'comamigos_balance:guardian/%s_%d' % (name, i + 1), 'attenuation_distance': FAR} for i in range(n)]}
    json.dump(book, open(path, 'w', encoding='utf8', newline='\n'), ensure_ascii=False, indent=2)
    table = json.load(open(os.path.join(HERE, 'sons.json'), encoding='utf8')); table.pop('_')
    json.dump(table, open(os.path.join(ASSETS, '..', '..', 'heartforge_guardians', 'sons.json'), 'w', encoding='utf8', newline='\n'), separators=(',', ':'))
    for q in done: print('%-14s %d %5.2f s %4d KB pico %.2f' % (*q[:3], q[3] >> 10, q[4]))
    print('KB', sum(q[3] for q in done) >> 10)
