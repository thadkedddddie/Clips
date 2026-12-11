import sys, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
# usage: tts.py lines.txt voice speed out.wav
lines = [l.strip() for l in open(sys.argv[1]) if l.strip()]
voice, speed, out = sys.argv[2], float(sys.argv[3]), sys.argv[4]
k = Kokoro('/home/claude/may/kokoro-v1.0.onnx', '/home/claude/may/voices-v1.0.bin')
chunks, times, t = [], [], 0.0
for i, l in enumerate(lines):
    v = voice
    if '|' in l: v, l = l.split('|', 1)
    a, sr = k.create(l, voice=v, speed=speed, lang='en-us')
    if v == 'bm_george':
        import scipy.signal as ss
        b, aa = ss.butter(4, [400, 3000], btype='band', fs=sr); a = ss.lfilter(b, aa, a) * 1.6
        a = np.clip(a, -0.6, 0.6).astype(np.float32)
    # trim silence
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz): a = a[max(0, nz[0] - 600): nz[-1] + 1500]
    gap = 0.12 if l.endswith('!') else 0.22
    times.append([round(t, 3), round(t + len(a) / sr, 3)])
    chunks.append(a); chunks.append(np.zeros(int(gap * sr), dtype=a.dtype))
    t += len(a) / sr + gap
sf.write(out, np.concatenate(chunks), sr)
json.dump(times, open(out.replace('.wav', '_times.json'), 'w'))
print('dur', round(t, 2))
