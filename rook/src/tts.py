"""usage: tts.py epdir  -> epdir/vo.wav, epdir/lines.json"""
import sys, json, re, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
import scipy.signal as ss

ep = sys.argv[1]
speed = float(sys.argv[2]) if len(sys.argv) > 2 else 1.08
k = Kokoro('/home/claude/rook/models/kokoro-v1.0.onnx', '/home/claude/rook/models/voices-v1.0.bin')
out, t, chunks = [], 0.0, []
SR = 24000
for raw in open(f'{ep}/lines.txt'):
    raw = raw.strip()
    if not raw:
        continue
    scene, rest = [s.strip() for s in raw.split('::', 1)]
    voice = 'am_michael'
    if '|' in rest.split('>>')[0]:
        voice, rest = rest.split('|', 1)
    if '>>' in rest:
        cap, spoken = [s.strip() for s in rest.split('>>', 1)]
    else:
        cap = rest.strip(); spoken = cap.replace('*', '')
    a, sr = k.create(spoken, voice=voice, speed=speed if voice == 'am_michael' else 1.0, lang='en-us')
    if voice == 'bm_george':  # muffled radio / underwater-ish voice
        b, aa = ss.butter(4, [350, 3200], btype='band', fs=sr)
        a = np.clip(ss.lfilter(b, aa, a) * 1.8, -0.7, 0.7).astype(np.float32)
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz):
        a = a[max(0, nz[0] - 500): nz[-1] + 1200]
    gap = 0.18
    if scene in ('vote',):
        gap = 0.5
    out.append(dict(scene=scene, cap=cap, voice=voice, start=round(t, 3), end=round(t + len(a) / sr, 3)))
    chunks += [a.astype(np.float32), np.zeros(int(gap * sr), np.float32)]
    t += len(a) / sr + gap
sf.write(f'{ep}/vo.wav', np.concatenate(chunks), SR)
json.dump(out, open(f'{ep}/lines.json', 'w'), indent=1)
print(ep, 'dur', round(t, 2), 'lines', len(out))
