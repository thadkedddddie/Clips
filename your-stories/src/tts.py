import json, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
import stories

st = getattr(stories, sys.argv[1])
k = Kokoro('kokoro-v1.0.onnx', 'voices-v1.0.bin')
SR = 24000
out, times, t = [np.zeros(int(0.25 * SR), dtype=np.float32)], [], 0.25
for i, (ln, *_rest) in enumerate(st['lines']):
    a, sr = k.create(ln, voice='am_michael', speed=float(sys.argv[2]) if len(sys.argv)>2 else 1.0, lang='en-us')
    a = a.astype(np.float32)
    # trim silence
    idx = np.where(np.abs(a) > 0.01)[0]
    if len(idx):
        a = a[max(0, idx[0] - 600): idx[-1] + 1200]
    gap = 0.55 if i in st['beats'] else 0.35
    if i == len(st['lines']) - 1:
        gap = 1.9
    times.append([round(t, 3), round(t + len(a) / SR, 3)])
    out += [a, np.zeros(int(gap * SR), dtype=np.float32)]
    t += len(a) / SR + gap
sf.write(f"{st['slug']}-vo.wav", np.concatenate(out), SR)
json.dump({'times': times, 'total': round(t, 3)}, open(f"{st['slug']}-times.json", 'w'))
print(st['slug'], round(t, 1))
