import json
from audio import *
from rk import scenes_from_lines
L = json.load(open('ep10/lines.json')); S = scenes_from_lines(L); st = {s['scene']: s for s in S}; dur = S[-1]['end']
m = Mix(dur)
for s in S[1:]: m.add(whoosh(), s['start'] - 0.2, 0.5)
waves = lp(m.noise, 700) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.18 * m.t))
for nm in ('hook', 'ship', 'tahiti', 'launch', 'paradise', 'decide'):
    s = st[nm]; m.sfx += (0.35 * waves * m.env(s['start'], s['end'], 0.3, 0.3)).astype(np.float32)
for nm in ('tahiti', 'paradise'):
    s = st[nm]
    for i in range(6): m.add(chirp_bird(), s['start'] + rng.uniform(0, s['end'] - s['start'] - 0.2), 1.0)
b = st['bligh']
for i in range(4): m.add(thump(0.2), b['start'] + 0.3 + i * 0.5, 0.8)
m.add(hit(1.0, 60), st['night']['start'] + 0.1, 0.8)
m.add(hit(1.6, 38), st['mutiny2']['start'], 1.2); m.add(thunder(1.5), st['mutiny2']['start'], 0.4)
m.add(hit(1.2, 50), st['noose']['start'] + 0.1, 0.8)
x = st['decide']['start']
while x < st['vote']['end']: m.add(tick(), x, 0.9); x += 0.5
x = st['decide']['start']
while x < st['decide']['end']: m.add(heartbeat(), x, 1.0); x += 0.75
m.add(pop(), st['choiceA']['start'] + 0.05, 1); m.add(pop(), st['choiceB']['start'] + 0.05, 1)
m.add(hit(1.6, 40), st['vote']['start'], 1.0)
m.add(ding(1568, 1.5), st['follow']['start'] + 0.05, 0.9); m.add(ding(2093, 1.5), st['follow']['start'] + 0.2, 0.7)
pad(m, [['D2', 'F2', 'A2'], ['A2', 'C3', 'E3'], ['C3', 'E3', 'G3'], ['G2', 'B2', 'D3']], 0, st['night']['start'], 3.0, 0.08)
pad(m, [['A2', 'C3', 'E3'], ['F2', 'A2', 'C3'], ['D2', 'F2', 'A2'], ['E2', 'G#3', 'B2']], st['night']['start'], st['follow']['start'] + 0.5, 3.0, 0.10)
pulse(m, st['mutiny']['start'], st['vote']['end'], 116, 55, 0.16)
pad(m, [['C3', 'E3', 'G3'], ['G2', 'B2', 'D3']], st['follow']['start'], dur, 1.2, 0.10)
finish(m, 'ep10/vo.wav', 'ep10/mix.wav'); print('ok')
