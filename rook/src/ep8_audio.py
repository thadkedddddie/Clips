import json, math
from audio import *
from rk import scenes_from_lines

L = json.load(open('ep8/lines.json'))
S = scenes_from_lines(L)
st = {s['scene']: s for s in S}
dur = S[-1]['end']
m = Mix(dur)
CAVE = ('hook', 'hook2', 'ledge', 'days', 'light', 'diver', 'found', 'o2')

# whoosh on every cut
for s in S[1:]:
    m.add(whoosh(), s['start'] - 0.2, 0.5)

# cave ambience: drips + low rumble
for s in S:
    if s['scene'] in CAVE:
        x = s['start']
        while x < s['end']:
            m.add(drip(), x, 0.8); x += rng.uniform(0.5, 1.3)
        m.sfx += (lp(m.noise, 120) * 0.25 * m.env(s['start'], s['end'], 0.1, 0.1))

m.add(heartbeat(), st['hook2']['start'], 1.2); m.add(hit(), st['hook2']['start'], 0.9)

# field: birds + ball kicks
f = st['field']
for i in range(10):
    m.add(chirp_bird(), f['start'] + rng.uniform(0, f['end'] - f['start'] - 0.2), 1.0)
x = f['start'] + math.pi / 4.2 / 2
while x < f['end']:
    m.add(thump(), x, 0.7); x += math.pi / 4.2
m.sfx += hp(m.noise, 3000) * 0.015 * m.env(f['start'], st['mouth']['end'], 0.3, 0.3)

# mouth: bike bell + footsteps
mo = st['mouth']
m.add(ding(2200, 0.6), mo['start'] + 0.3, 0.6); m.add(ding(2200, 0.6), mo['start'] + 0.5, 0.5)
x = mo['start']
while x < mo['end']:
    m.add(thump(0.12) * 0.4, x, 0.5); x += 0.36
m.add(pop(), L[4]['start'], 1.0)

# rain + thunder
r = st['rain']
m.sfx += (bp(m.noise, 800, 6000) * 0.09 * m.env(r['start'], st['flood']['end'], 0.5, 0.6))
m.add(thunder(), r['start'] + 0.55, 0.5)

# flood roar + hit
fl = st['flood']
m.sfx += (lp(m.noise, 500, 3) * 0.8 * m.env(fl['start'], fl['end'] + 0.3, 1.2, 0.3) * np.clip((m.t - fl['start']) / 3, 0, 1))
m.add(hit(1.6, 42), L[6]['end'] - 0.45, 1.1)

# days: scratches + stamps
d = st['days']; dd = d['end'] - d['start']
for kk in (0.0, 0.28, 0.55):
    m.add(scratch(), d['start'] + kk * dd, 1.0); m.add(hit(0.6, 70), d['start'] + kk * dd + 0.05, 0.5)

# light: rising shimmer
lg = st['light']; t = tt(lg['end'] - lg['start'])
sh = np.sin(2 * np.pi * np.cumsum(600 + 900 * t / t[-1]) / SR) * (t / t[-1]) * 0.15
m.add(sh.astype(np.float32), lg['start'], 1.0)

# diver: splash + bubbles
dv = st['diver']
m.add(splash(), dv['start'] + 0.05, 1.0); m.add(bubble_burst(1.5), dv['start'], 0.8)

# found: chime then hit + heartbeat
fo = st['found']
m.add(ding(1046, 1.0), fo['start'], 0.7); m.add(ding(1318, 1.0), fo['start'] + 0.12, 0.6)
m.add(hit(1.5, 40), fo['start'] + 0.42 * (fo['end'] - fo['start']), 1.0)

# underwater sections
for nm in ('tunnel', 'squeeze', 'memorial'):
    s = st[nm]
    m.sfx += (lp(m.noise, 250) * 0.5 * m.env(s['start'], s['end'], 0.2, 0.2))
    if nm != 'tunnel':
        x = s['start']
        while x < s['end'] - 1: m.add(bubble_burst(1.0, 6), x, 0.6); x += 1.4

# o2: heartbeat + alarm
o = st['o2']; x = o['start']
while x < o['end']:
    m.add(heartbeat(), x, 1.0); x += 0.75
x = o['start'] + 0.3
while x < o['end']:
    m.add(beep(1046), x, 0.9); x += 1.0

# choices: hits + clock ticks
m.add(hit(1.4, 45), st['choice']['start'], 1.0)
x = st['choiceA']['start']
while x < st['vote']['end']:
    m.add(tick(), x, 0.9); x += 0.5
m.add(pop(), st['choiceA']['start'] + 0.05, 1); m.add(pop(), st['choiceB']['start'] + 0.05, 1)
m.add(hit(1.6, 40), st['vote']['start'], 1.0)
m.add(ding(1568, 1.5), st['follow']['start'] + 0.05, 0.9); m.add(ding(2093, 1.5), st['follow']['start'] + 0.2, 0.7)

# music: dark pad throughout, pulse builds from the flood, lifts at found, tense to vote
pad(m, [['A2', 'C3', 'E3'], ['F2', 'A2', 'C3'], ['D2', 'F2', 'A2'], ['E2', 'G#3', 'B2']], 0, st['follow']['start'] + 0.5, 4.0, 0.09)
drone(m, st['flood']['start'], st['vote']['end'], 55, 0.04)
pulse(m, st['flood']['start'], st['days']['start'], 112, 55, 0.18)
pulse(m, st['o2']['start'], st['vote']['end'], 120, 55, 0.16)
# upbeat bit for outro
pad(m, [['C3', 'E3', 'G3'], ['G2', 'B2', 'D3']], st['follow']['start'], dur, 1.2, 0.10)

finish(m, 'ep8/vo.wav', 'ep8/mix.wav')
print('audio ok', round(dur, 2))
