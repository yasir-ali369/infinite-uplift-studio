"""Original music + sounds for a short, cut to the narration. No air / whoosh / hiss sounds."""
import json, math, os, sys
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
SR = 44100
N = lambda m: 440 * 2 ** ((m - 69) / 12)
def T(d): return np.arange(int(d * SR)) / SR
def lp(x, f, o=2): return sosfilt(butter(o, f, fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
class Bus:
    def __init__(s, d): s.a = np.zeros((int(d * SR) + SR * 4, 2))
    def add(s, x, t, g=1, pan=0):
        i = int(max(0, t) * SR); n = min(len(x), len(s.a) - i)
        if n > 0: s.a[i:i + n, 0] += x[:n] * g * math.cos((pan + 1) * math.pi / 4) * 1.414; s.a[i:i + n, 1] += x[:n] * g * math.sin((pan + 1) * math.pi / 4) * 1.414
def piano(m, d=3.0, v=.7):
    t = T(d); f = N(m); y = 0
    for k in range(1, 11): fk = f * k * math.sqrt(1 + .0004 * k * k); y = y + (np.sin(2 * np.pi * fk * t) + np.sin(2 * np.pi * fk * 1.0009 * t)) * np.exp(-t * (.9 + .5 * k * (f / 260) ** .4)) * (v ** (k * .35)) / k ** 1.25 if fk < 16000 else y
    y *= np.clip(t / .004, 0, 1) * np.clip((d - t) / .15, 0, 1); return y * .32 * v
def strings(m, d, a=.5, r=.6, br=1800, v=1, seed=0):
    t = T(d + r); f = N(m); g = np.random.default_rng(seed + m); y = np.zeros_like(t)
    for det in (-7, -3, 2, 6):
        ph = g.uniform(0, 1) + np.cumsum(f * 2 ** (det / 1200) * (1 + .0025 * np.sin(2 * np.pi * (5 + g.uniform(-.4, .4)) * t + g.uniform(0, 6)) * np.clip(t - .3, 0, 1))) / SR; y += 2 * (ph % 1) - 1
    return lp(y, br) * np.clip(t / a, 0, 1) * np.clip((d + r - t) / r, 0, 1) * .055 * v
def spic(m, v=1): t = T(.28); return strings(m, .1, .008, .16, 3200, 1.9 * v)
def taiko(v=1, f0=62): t = T(1.6); y = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 1.3 * np.exp(-t * 26))) / SR) * np.exp(-t * 4.2); n = lp(np.random.default_rng(3).normal(0, 1, len(t)), 900) * np.exp(-t * 32); return (y + n * .7) * .8 * v
def tick(f=1900): t = T(.07); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.53 * t)) * np.exp(-t * 90) * .5
def heart(): 
    t = T(.5); b = lambda q, g: g * np.where(t > q, np.sin(2 * np.pi * 52 * (t - q)) * np.exp(-np.clip(t - q, 0, 9) * 16) * np.clip((t - q) / .008, 0, 1), 0); return b(0, 1) + b(.19, .7)
def stamp(): t = T(.5); g = np.random.default_rng(1); return np.sin(2 * np.pi * np.cumsum(120 * np.exp(-t * 16) + 58) / SR) * np.exp(-t * 11) + lp(g.normal(0, 1, len(t)), 2200) * np.exp(-t * 60) * .9
def pap(s=1): t = T(.16); g = np.random.default_rng(s); return hp(lp(g.normal(0, 1, len(t)), 5200), 700) * np.exp(-t * 42) * np.clip(t / .003, 0, 1) * .7
def step(s=0): t = T(.12); g = np.random.default_rng(s); return lp(g.normal(0, 1, len(t)), 650) * np.exp(-t * 40) * 1.3
def ding(m=88): t = T(1.6); f = N(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 3.4) + .4 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 7)) * .45
def popp(f=520): t = T(.1); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * t / .1)) / SR) * np.exp(-t * 32) * .8
def strike():       # match head scratch: short, crackly, not an air sound
    t = T(.34); g = np.random.default_rng(9); return hp(lp(g.normal(0, 1, len(t)), 6500), 1500) * (np.clip(t / .02, 0, 1) * np.exp(-t * 13)) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 46 * t))) * .6 + lp(g.normal(0, 1, len(t)), 240) * np.exp(-t * 9) * 1.6
def scrib(s): t = T(.09); g = np.random.default_rng(s); return hp(lp(g.normal(0, 1, len(t)), 3800), 1200) * np.sin(np.pi * t / .09) ** 2 * .5
def wood(): t = T(.35); return (np.sin(2 * np.pi * 190 * t) + .6 * np.sin(2 * np.pi * 412 * t)) * np.exp(-t * 19) + lp(np.random.default_rng(4).normal(0, 1, len(t)), 1200) * np.exp(-t * 60)
def verb(x, d=2.4, wet=.25):
    g = np.random.default_rng(0); t = T(d); out = x.copy()
    for c in (0, 1): ir = lp(g.normal(0, 1, len(t)), 4200) * np.exp(-t * 6.9 / d); ir /= np.sqrt((ir ** 2).sum()); w = fftconvolve(hp(x[:, c], 160), ir)[:len(x)]; out[:, c] += w * wet
    return out
def limiter(x, c=.89):
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    p = np.abs(x).max(1); g = np.minimum(1, c / np.maximum(maximum_filter1d(p, 441), 1e-9)); return x * uniform_filter1d(g, 441)[:, None]
