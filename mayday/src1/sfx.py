import json, numpy as np, soundfile as sf
import scipy.signal as ss
SR = 24000
T = json.load(open('/home/claude/may/vo_times.json'))
st = [a for a, b in T]; en = [b for a, b in T]
END = en[-1] + 2.6
n = int(END * SR); t = np.arange(n) / SR
rng = np.random.default_rng(1)
out = np.zeros(n, dtype=np.float32)

def env(a, b, fi=0.5, fo=0.5):
    e = np.clip((t - a) / max(fi, 1e-3), 0, 1) * np.clip((b - t) / max(fo, 1e-3), 0, 1)
    return e
def lp(x, f): b, a = ss.butter(2, f, fs=SR); return ss.lfilter(b, a, x)
def bp(x, f0, f1): b, a = ss.butter(2, [f0, f1], btype='band', fs=SR); return ss.lfilter(b, a, x)

# cabin engine hum until the right engine goes quiet, then just wind
noise = rng.standard_normal(n)
hum = lp(noise, 300) * 0.9 + 0.25 * np.sin(2 * np.pi * 110 * t) + 0.12 * np.sin(2 * np.pi * 220 * t)
out += 0.10 * hum * env(-1, st[5] + 0.9, 0.1, 1.2)
wind = bp(noise, 500, 2500)
out += 0.035 * wind * env(st[5], END, 1.5, 1.5)

# bangs
for b0 in (st[3], st[3] + 0.62):
    k = (t >= b0)
    d = np.where(k, np.exp(-(t - b0) * 6), 0)
    out += (0.9 * lp(noise, 1800) * d + 0.6 * np.sin(2 * np.pi * 55 * (t - b0)) * d).astype(np.float32)
# fire crackle
cr = (rng.random(n) < 0.002) * rng.standard_normal(n)
out += 0.25 * lp(cr, 3000) * env(st[4] + 0.4, st[6], 0.3, 0.5)
# alarm beeps (master warning) from cockpit to end
beep = np.sign(np.sin(2 * np.pi * 880 * t)) * ((t * 2.5) % 1 < 0.25)
out += 0.035 * beep * env(st[14], en[18], 0.2, 0.6)
# tension drone from the cockpit on
drone = np.sin(2 * np.pi * 55 * t) + 0.6 * np.sin(2 * np.pi * 82.4 * t) + 0.3 * np.sin(2 * np.pi * 110.5 * t)
drone *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.5 * t)
out += 0.06 * drone * env(st[14] - 0.5, END, 2.0, 2.0)
# radio static under the mayday call
out += 0.05 * bp(noise, 1500, 4000) * env(st[16], en[17] + 0.2, 0.05, 0.1)
# hits on the stamps / vote
for h in (st[6], st[18], st[22], st[24]):
    d = np.where(t >= h, np.exp(-(t - h) * 5), 0)
    out += 0.35 * np.sin(2 * np.pi * 45 * (t - h)) * d
sf.write('/home/claude/may/sfx.wav', np.clip(out, -0.95, 0.95).astype(np.float32), SR)
print('ok', END)
