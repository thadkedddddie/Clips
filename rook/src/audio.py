"""Procedural SFX + music bed + final mix for Rook episodes."""
import json, subprocess, numpy as np, soundfile as sf
import scipy.signal as ss

SR = 24000
rng = np.random.default_rng(7)


class Mix:
    def __init__(self, dur):
        self.n = int(dur * SR); self.t = np.arange(self.n) / SR
        self.sfx = np.zeros(self.n, np.float32); self.mus = np.zeros(self.n, np.float32)
        self.noise = rng.standard_normal(self.n).astype(np.float32)

    def add(self, sig, at, gain=1.0, bus='sfx'):
        i = int(at * SR)
        if i >= self.n: return
        sig = sig[: self.n - i]
        (self.sfx if bus == 'sfx' else self.mus)[i:i + len(sig)] += gain * sig.astype(np.float32)

    def env(self, a, b, fi=0.3, fo=0.3):
        t = self.t
        return (np.clip((t - a) / max(fi, 1e-3), 0, 1) * np.clip((b - t) / max(fo, 1e-3), 0, 1)).astype(np.float32)


def lp(x, f, o=2): b, a = ss.butter(o, f, fs=SR); return ss.lfilter(b, a, x).astype(np.float32)
def hp(x, f, o=2): b, a = ss.butter(o, f, btype='high', fs=SR); return ss.lfilter(b, a, x).astype(np.float32)
def bp(x, f0, f1, o=2): b, a = ss.butter(o, [f0, f1], btype='band', fs=SR); return ss.lfilter(b, a, x).astype(np.float32)
def tt(d): return np.arange(int(d * SR)) / SR
def nz(d): return rng.standard_normal(int(d * SR)).astype(np.float32)


def whoosh(d=0.45):
    t = tt(d); e = np.sin(np.pi * t / d) ** 2
    x = nz(d); out = np.zeros_like(x)
    for i, f in enumerate(np.linspace(400, 2400, 8)):
        seg = slice(int(i * len(x) / 8), int((i + 1) * len(x) / 8))
        out[seg] = bp(x, f * 0.7, f * 1.3)[seg]
    return 0.5 * out * e


def hit(d=1.2, f=48):
    t = tt(d); e = np.exp(-t * 4)
    return (0.9 * np.sin(2 * np.pi * f * t * (1 + 0.6 * np.exp(-t * 20))) * e + 0.4 * lp(nz(d), 900) * np.exp(-t * 12)).astype(np.float32)


def thump(d=0.25):
    t = tt(d); return (np.sin(2 * np.pi * 90 * t * (1 + np.exp(-t * 40))) * np.exp(-t * 22)).astype(np.float32)


def drip():
    d = 0.35; t = tt(d); f = 1400 + rng.uniform(-300, 500)
    return (np.sin(2 * np.pi * f * t * (1 + 0.8 * t)) * np.exp(-t * 18) * 0.35).astype(np.float32)


def heartbeat():
    d = 0.8; out = np.zeros(int(d * SR), np.float32)
    for off, g in ((0, 1.0), (0.22, 0.7)):
        t = tt(0.2); s = np.sin(2 * np.pi * 55 * t) * np.exp(-t * 25) * g
        i = int(off * SR); out[i:i + len(s)] += s
    return out


def chirp_bird():
    d = 0.18; t = tt(d); f = 3000 + 1500 * np.sin(np.pi * t / d)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) * 0.15).astype(np.float32)


def splash(d=1.0):
    t = tt(d); return (hp(nz(d), 800) * np.exp(-t * 5) * 0.6 + lp(nz(d), 400) * np.exp(-t * 3) * 0.5).astype(np.float32)


def bubble_burst(d=1.5, n=14):
    out = np.zeros(int(d * SR), np.float32)
    for _ in range(n):
        at = rng.uniform(0, d - 0.1); t = tt(0.08); f = rng.uniform(500, 1400)
        s = np.sin(2 * np.pi * f * t * (1 + 3 * t)) * np.exp(-t * 40) * 0.25
        i = int(at * SR); out[i:i + len(s)] += s
    return out


def thunder(d=3.0):
    t = tt(d); x = lp(nz(d), 220, 3) * (np.exp(-t * 1.3) + 0.6 * np.exp(-((t - 0.4) * 4) ** 2))
    return (x * 3.2 + 0.4 * hp(nz(d), 2000) * np.exp(-t * 15)).astype(np.float32)


def tick():
    t = tt(0.05); return (hp(nz(0.05), 3000) * np.exp(-t * 120) * 0.6).astype(np.float32)


def ding(f=1320, d=1.2):
    t = tt(d); return ((np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.01 * t)) * np.exp(-t * 3) * 0.35).astype(np.float32)


def pop():
    t = tt(0.12); return (np.sin(2 * np.pi * 600 * t * (1 + 4 * t)) * np.exp(-t * 35) * 0.5).astype(np.float32)


def scratch():
    d = 0.35; t = tt(d); return (bp(nz(d), 2000, 6000) * np.exp(-((t - 0.15) * 9) ** 2) * 0.6).astype(np.float32)


def beep(f=880, d=0.18):
    t = tt(d); return (np.sign(np.sin(2 * np.pi * f * t)) * 0.12 * np.clip(np.minimum(t, d - t) * 200, 0, 1)).astype(np.float32)


NOTE = {'A1': 55, 'C2': 65.41, 'D2': 73.42, 'E2': 82.41, 'F2': 87.31, 'G2': 98.0, 'A2': 110, 'B2': 123.47, 'C3': 130.81,
        'D3': 146.83, 'E3': 164.81, 'F3': 174.61, 'G3': 196.0, 'A3': 220.0, 'B3': 246.94, 'C4': 261.63, 'D4': 293.66, 'E4': 329.63, 'G#3': 207.65}


def pad(m, chords, start, end, sec=4.0, gain=0.10):
    """chords: list of note-name lists, looped from start to end."""
    t = m.t; out = np.zeros(m.n, np.float32)
    c = 0; s = start
    while s < end:
        e = min(s + sec, end)
        i0, i1 = int(s * SR), int(min(e + 1.0, m.n / SR) * SR)
        tl = t[i0:i1] - s
        envl = np.clip(tl / 0.8, 0, 1) * np.clip((e - s + 1.0 - tl) / 1.0, 0, 1)
        sig = np.zeros(len(tl))
        for nn in chords[c % len(chords)]:
            f = NOTE[nn]
            for det in (-0.6, 0.6):
                for h, ga in ((1, 1), (2, 0.35), (3, 0.15)):
                    sig += ga * np.sin(2 * np.pi * (f + det) * h * tl + h)
        out[i0:i1] += (sig * envl).astype(np.float32)
        s = e; c += 1
    out = lp(out, 1200)
    out /= max(1e-6, np.abs(out).max())
    m.mus += gain * out * m.env(start, end, 1.5, 1.5)


def pulse(m, start, end, bpm=100, f=55, gain=0.12):
    beat = 60 / bpm / 2
    s = start
    while s < end:
        t = tt(0.25); x = np.sin(2 * np.pi * f * t) * np.exp(-t * 14)
        m.add(x.astype(np.float32), s, gain, 'mus'); s += beat


def drone(m, start, end, f=55, gain=0.06):
    t = m.t
    x = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.5 * t) + 0.3 * np.sin(2 * np.pi * f * 2.02 * t)
    x *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.25 * t)
    m.mus += (gain * x * m.env(start, end, 1.0, 1.0)).astype(np.float32)


def finish(m, vo_path, out_wav, duck=0.5, sfx_gain=0.3, mus_gain=0.6):
    vo, sr = sf.read(vo_path)
    v = np.zeros(m.n, np.float32); v[:min(len(vo), m.n)] = vo[:m.n]
    env = lp(np.abs(v), 4); env = np.clip(env / (env.max() + 1e-6) * 6, 0, 1)
    mus = m.mus * (1 - duck * env) * mus_gain
    sfx = m.sfx * (1 - 0.4 * env) * sfx_gain
    mix = v * 1.0 + sfx + mus
    mix = np.tanh(mix * 1.1) / 1.1
    sf.write(out_wav, mix.astype(np.float32), SR)


def mux(video, wav, out):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest',
                    '-movflags', '+faststart', out], check=True)
