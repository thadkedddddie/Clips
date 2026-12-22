import json
from audio import *
from rk import scenes_from_lines
L = json.load(open('ep16/lines.json')); S = scenes_from_lines(L); st = {s['scene']: s for s in S}; dur = S[-1]['end']
m = Mix(dur)
for s in S[1:]: m.add(whoosh(), s['start'] - .2, .45)
def motor(a, b, g=.5):
    x = np.sign(np.sin(2*np.pi*31*m.t)) * (.6 + .4*np.sin(2*np.pi*7.75*m.t)) + .5*m.noise
    m.sfx += (g * lp(x.astype(np.float32), 260) * m.env(a, b, .25, .35)).astype(np.float32)
def crowd(a, b, g=.5):
    x = bp(m.noise, 500, 1800) * (.75 + .25*np.sin(2*np.pi*2.3*m.t) * np.sin(2*np.pi*.7*m.t))
    m.sfx += (g * x * m.env(a, b, .2, .5)).astype(np.float32)
def steps(a, b, d=.35, g=.5):
    while a < b: m.add(thump(), a, g); a += d
def honk(at):
    for o in (0, .22):
        t = tt(.17); m.add((np.tanh(3*(np.sin(2*np.pi*330*t)+.6*np.sin(2*np.pi*415*t)))*.3*np.clip(np.minimum(t,.17-t)*80,0,1)).astype(np.float32), at+o, .9)
g = lambda n: st[n]['start']; e = lambda n: st[n]['end']
motor(0, e('hook')); honk(.35)
crowd(g('start'), e('start'), .4); m.add(hit(.5, 120), g('start') + 2.0, .5)
steps(g('road'), g('cramp') + 1.1); m.add(hit(1, 50), g('cramp') + 1.15, 1)
motor(g('car'), g('car') + 1.4); honk(g('car') + 1.45)
for c in ('choiceA', 'choiceB'): m.add(pop(), g(c) + .05, 1)
m.add(hit(1.4, 42), g('vote'), .9)
x = g('vote')
while x < e('vote'): m.add(tick(), x, 1); x += .3
motor(g('ride'), g('broke') + .3); honk(g('ride') + .6); m.add(hit(.8, 70), g('broke') + .35, 1); m.add(bp(nz(1.4), 2500, 7000)*np.exp(-tt(1.4)*2), g('broke') + .4, .5)
crowd(g('broke') + 1.75, g('crowd') + 2.7, .8); m.add(ding(), g('broke') + 2.9, .8); m.add(scratch(), g('crowd') + 2.7, 1.6)
steps(g('hicks'), e('hicks'), .6, .4); m.add(bubble_burst(), g('hicks') + 2.9, 1); m.add(bubble_burst(), g('hicks') + 3.9, 1)
for i in range(3): m.add(ding(700 + 180*i, 1.2), g('halluc') + i*.45, .6)
m.add(pop(), g('apples') + 1.0, 1); [m.add(chirp_bird(), g('apples') + z, .8) for z in (.2, .5, 2.2)]
crowd(g('fourth'), e('fourth'), .7); m.add(ding(1568), g('fourth') + .55, .8)
for i in range(18): m.add(tick(), g('stat') + 1.15 + i*.035, 1.2)
crowd(g('boston'), e('boston'), .6); m.add(ding(1568), g('boston') + 2.6, .8)
m.add(ding(1568, 1.5), g('follow') + .05, .9); m.add(ding(2093, 1.5), g('follow') + .2, .7)
# music: bouncy ragtime-ish bed, tense in the middle
def plunk(f, d=.35): t = tt(d); return ((np.sin(2*np.pi*f*t) + .4*np.sin(4*np.pi*f*t) + .15*np.sin(6*np.pi*f*t)) * np.exp(-t*9)).astype(np.float32)
PR = [('C3', ['E3', 'G3', 'C4']), ('A2', ['E3', 'A3', 'C4']), ('D3', ['F3', 'A3', 'D4']), ('G2', ['F3', 'G3', 'B3'])]
def rag(a, b, bpm=126, gain=.11):
    q = 60 / bpm; i = 0; x = a
    while x < b:
        bass, ch = PR[(i // 4) % 4]
        if i % 2 == 0: m.add(plunk(NOTE[bass]), x, gain*1.3, 'mus')
        else: [m.add(plunk(NOTE[n], .2), x, gain*.6, 'mus') for n in ch]
        if i % 4 != 3: m.add(plunk(NOTE[ch[(i*2) % 3]]*2, .3), x + (q/2 if i % 3 else 0), gain*.7, 'mus')
        x += q; i += 1
rag(0, g('cramp')); drone(m, g('cramp'), g('ride'), 55, .05); pulse(m, g('car'), g('ride'), 120, 55, .15)
rag(g('ride'), g('crowd') + 2.7); drone(m, g('hicks'), g('apples'), 55, .05); rag(g('apples'), dur - .4)
finish(m, 'ep16/vo.wav', 'ep16/mix.wav')
mux('ep16/video.mp4', 'ep16/mix.wav', 'ep16/Rook Retells Ep 16 1904 Marathon.mp4')
