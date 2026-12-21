import json, numpy as np
from audio import *
from rk import scenes_from_lines
L=json.load(open('ep14/lines.json')); S=scenes_from_lines(L,2.6); st={s['scene']:s for s in S}; dur=S[-1]['end']; m=Mix(dur)
def pluck(f,d=1.1,br=.5):
    n=int(SR/f); b=lp(nz(n/SR+.001)[:n],3800)/1.0; out=np.zeros(int(d*SR),np.float32); buf=b.copy()
    for i in range(0,len(out),n):
        e=min(n,len(out)-i); out[i:i+e]=buf[:e]; buf=.996*(br*buf+(1-br)*np.roll(buf,1))
    return out/max(1e-6,np.abs(out).max())*.8
def splat(d=.5):
    t=tt(d); return (lp(nz(d),700)*np.exp(-t*11)*1.6+bp(nz(d),500,1800)*np.exp(-t*20)*.8+.7*np.sin(2*np.pi*70*t*(1+np.exp(-t*30)))*np.exp(-t*16)).astype(np.float32)
def flap():
    d=.35;t=tt(d); return (lp(nz(d),500)*np.sin(np.pi*t/d)**2*1.6).astype(np.float32)
def gag():
    d=.55;t=tt(d); f=170-60*t/d+25*np.sin(2*np.pi*23*t); s=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)); return (bp(s.astype(np.float32),250,1500)*np.sin(np.pi*t/d)*.8*(.6+.4*np.sin(2*np.pi*31*t))).astype(np.float32)
# old-timey minor banjo roll
P={'Dm':[146.83,220,293.66,349.23,293.66,220,349.23,440],'Gm':[98,196,233.08,293.66,233.08,196,293.66,392],'A':[110,220,277.18,329.63,277.18,220,329.63,440],'Bb':[116.54,233.08,293.66,349.23,293.66,233.08,349.23,466.16]}
cache={}
def roll(a,b,prog,step,g):
    s=a;i=0
    while s<b:
        c=P[prog[(i//8)%len(prog)]]; f=c[i%8]
        if f not in cache: cache[f]=pluck(f)
        m.add(cache[f],s,g*(1.35 if i%8==0 else 1 if i%2==0 else .7),'mus')
        if i%8==0: m.add(thump(.25),s,g*1.2,'mus')
        if i%8==4: m.add(tick(),s,g*1.6,'mus')
        s+=step;i+=1
T=st['choiceA']['start']; F=st['follow']['start']
roll(0,T-.1,['Dm','Dm','Gm','A','Dm','Bb','Gm','A'],.17,.13)
drone(m,st['lab']['start'],st['vulture']['start'],55,.07)
pad(m,[['D2','F2','A2'],['A2','C3','E3']],T,F,3,.09); pulse(m,T,F,120,55,.14)
roll(F,dur-.5,['Dm','Bb','A','Dm'],.15,.13)
for s in S[1:]: m.add(whoosh(),s['start']-.18,.45)
for a in (.05,.7,1.5,2.1,2.9,3.5): m.add(splat(),a+rng.uniform(0,.1),.55)
s=st['splat']['start']+.42; m.add(splat(.7),s,2.2); m.add(hit(1.0,50),s,1.2)
s=st['fall']['start']
for i in range(6): m.add(splat(),s+.2+i*.33,.6)
for n in ('soap',):
    for i in range(4): m.add(chirp_bird(),st[n]['start']+.4+i*1.1,1)
    m.sfx+=(.12*lp(m.noise,300)*m.env(st[n]['start'],st[n]['end'])).astype(np.float32)
for l in L:
    if l['scene'] in('cat','taste','lab','jar') and l['start']!=st[l['scene']]['start']: m.add(whoosh(.3),l['start']-.12,.35)
s=L[[i for i,l in enumerate(L) if 'butcher' in l['cap']][0]]; m.add(splat(.3),s['start']+1.9,.7)
v=st['vulture']; m.add(hit(1.4,42),v['start'],1.3)
for i in range(4): m.add(flap(),v['start']+.3+i*.7,.8)
g=[l for l in L if 'throws up' in l['cap']][0]; m.add(gag(),g['start']+.85,.8)
f=st['flock']
for i in range(4): m.add(gag(),f['start']+.2+i*.45,.35)
for i in range(6): m.add(splat(.3),f['start']+1+i*.32,.4)
j=st['jar']; m.add(ding(988,1.4),j['start']+.1,.5); m.add(hit(1.4,38),[l for l in L if 'DNA' in l['cap']][0]['end']-.75,.9)
m.add(splat(.6),T+.7,1.6); m.add(pop(),T+1.5,1); m.add(pop(),st['choiceB']['start']+.05,1)
x=T+1.5
while x<F: m.add(tick(),x,.8); x+=.5
m.add(ding(1568,1.5),F+.05,.8); m.add(ding(2093,1.5),F+.2,.6)
finish(m,'ep14/vo.wav','ep14/mix.wav',duck=.45,sfx_gain=.32,mus_gain=.75); print('ok',dur)
