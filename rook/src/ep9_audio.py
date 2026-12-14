import json
from audio import *
from rk import scenes_from_lines
L = json.load(open('ep9/lines.json')); S = scenes_from_lines(L); st = {s['scene']: s for s in S}; dur = S[-1]['end']
m = Mix(dur)
for s in S[1:]: m.add(whoosh(), s['start'] - 0.2, 0.5)
# jet hum until engines die, then wind
cut = st['engines']['start'] + 0.8
hum = lp(m.noise, 300) * 0.8 + 0.2 * np.sin(2 * np.pi * 110 * m.t)
m.sfx += (0.5 * hum * m.env(st['cockpit']['start'], cut, 0.3, 1.0)).astype(np.float32)
m.sfx += (0.35 * bp(m.noise, 400, 2200) * m.env(0, st['hook']['end'], 0.1, 0.3)).astype(np.float32)
m.sfx += (0.35 * bp(m.noise, 400, 2200) * m.env(cut, st['clock']['end'], 1.0, 0.5)).astype(np.float32)
th = st['thud']
for i in range(3): m.add(hit(0.8, 60), th['start'] + i * 0.45, 1.0)
m.add(heartbeat(), st['engines']['start'] + 1.2, 1.0)
x = st['clock']['start']
while x < st['vote']['end']: m.add(tick(), x, 0.9); x += 0.5
x = st['glide']['start']
while x < st['glide']['end']: m.add(beep(880), x, 0.8); x += 0.8
m.add(bp(nz(2.5), 1500, 4000) * 0.3, st['atc']['start'], 1.0)
m.add(hit(1.4, 45), st['clock']['start'], 1.0); m.add(hit(1.6, 40), st['vote']['start'], 1.0)
m.add(pop(), st['choiceA']['start'] + 0.05, 1); m.add(pop(), st['choiceB']['start'] + 0.05, 1)
m.add(ding(1568, 1.5), st['follow']['start'] + 0.05, 0.9); m.add(ding(2093, 1.5), st['follow']['start'] + 0.2, 0.7)
pad(m, [['A2', 'C3', 'E3'], ['F2', 'A2', 'C3'], ['D2', 'F2', 'A2'], ['E2', 'G#3', 'B2']], 0, st['follow']['start'] + 0.5, 4.0, 0.09)
drone(m, st['engines']['start'], st['vote']['end'], 55, 0.04)
pulse(m, st['glide']['start'], st['vote']['end'], 118, 55, 0.16)
pad(m, [['C3', 'E3', 'G3'], ['G2', 'B2', 'D3']], st['follow']['start'], dur, 1.2, 0.10)
finish(m, 'ep9/vo.wav', 'ep9/mix.wav'); print('ok')
