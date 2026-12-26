import numpy as np,json,soundfile as sf,sys
from scipy.signal import butter,sosfilt,resample_poly
e=sys.argv[1];T=json.load(open(e+'/timing.json'));L={l['id']:l for l in T['lines']};S=48000;n=int(T['dur']*S)+S//10
rng=np.random.default_rng(3);vo,_=sf.read(e+'/vo.wav');vo=resample_poly(vo,2,1);vo=np.pad(vo,(0,max(0,n-len(vo))))[:n]
fx=np.zeros(n);mu=np.zeros(n)
def add(b,x,t,g=1):
    i=int(t*S)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,len(b)-i)];b[i:i+len(x)]+=x*g
def tt(d):return np.arange(int(d*S))/S
def flt(x,k,f):return sosfilt(butter(2,f,k,fs=S,output='sos'),x)
def nz(d):return rng.normal(size=int(d*S))
def pop(f=500):t=tt(.09);return np.sin(2*np.pi*(f*t+f*6*t*t))*np.exp(-t*38)
def ding():t=tt(.7);return sum(np.sin(2*np.pi*f*t)*np.exp(-t*7)for f in(1318,1975,2637))/3
def bad():t=tt(.5);return np.tanh(3*np.sin(2*np.pi*(190*t-120*t*t)))*np.exp(-t*6)*.6
def who():t=tt(.32);return flt(nz(.32),'band',[500,3500])*np.sin(np.pi*t/.32)**2
def boom():t=tt(1.1);return np.sin(2*np.pi*(48*t+6*(1-np.exp(-t*18))))*np.exp(-t*3.6)
def scr():t=tt(.45);return flt(nz(.45),'band',[700,5000])*(np.abs(np.sin(2*np.pi*(9*t-8*t*t))))*np.exp(-t*3)
def trom():
    o=[]
    for f,d in((233,.28),(220,.28),(208,.28),(196,.8)):
        t=tt(d);o.append(np.tanh(2*np.sin(2*np.pi*f*t))*np.minimum(1,t/.02)*np.exp(-t*2)*.5)
    return np.concatenate(o)
def shim():t=tt(1);return sum(np.sin(2*np.pi*f*t)*np.exp(-(t-i*.07)*6)*(t>i*.07)for i,f in enumerate((1047,1319,1568,2093,2637)))/4
def crowd(d):
    t=tt(d);x=sum(flt(nz(d),'band',[a,b])*(1+.5*np.sin(2*np.pi*r*t+r)) for a,b,r in((350,900,2.1),(800,1700,3.3),(1700,2900,4.7)));return x*np.minimum(1,np.minimum(t/.12,(d-t)/.4))*.5
def clap(d):
    y=np.zeros(int(d*S))
    for _ in range(int(d*120)):
        t=tt(.02);add(y,flt(nz(.02),'band',[900+rng.random()*900,4200])*np.exp(-t*240),rng.random()*d,.4+rng.random()*.5)
    return y*np.minimum(1,np.minimum(tt(d)/.15,(d-tt(d))/.5))
def thud():t=tt(.16);return (np.sin(2*np.pi*150*t)+.5*np.sin(2*np.pi*310*t))*np.exp(-t*32)
def glass(k=6):
    y=flt(nz(.5),'high',2500)*np.exp(-tt(.5)*14)*.6;y=np.pad(y,(0,int(.7*S)))
    for i in range(k*3):
        t=tt(.18);f=2200+rng.random()*4200;add(y,np.sin(2*np.pi*f*t)*np.exp(-t*28),rng.random()*.7,.3*rng.random())
    return y
def wind(d):t=tt(d);return flt(nz(d),'band',[180,650])*(.6+.4*np.sin(2*np.pi*.17*t))*np.minimum(1,np.minimum(t/.5,(d-t)/.5))
def splash():t=tt(.6);return flt(nz(.6),'band',[400,2600])*np.sin(np.pi*t/.6)**2
def ring(d=.95):t=tt(d);return (np.sin(2*np.pi*1180*t)+.7*np.sin(2*np.pi*1480*t)+.3*np.sin(2*np.pi*2900*t))*(.55+.45*np.sign(np.sin(2*np.pi*22*t)))*np.minimum(1,(d-t)/.12)*np.minimum(1,t/.004)*.5
def snare():t=tt(.12);return flt(nz(.12),'band',[1200,7000])*np.exp(-t*34)+.4*np.sin(2*np.pi*190*t)*np.exp(-t*40)
def rolls(d):
    y=np.zeros(int((d+.2)*S));t=0
    while t<d:add(y,snare(),t,.35+.5*t/d);t+=.055
    return y
def alarm(d):t=tt(d);return np.tanh(2*np.sin(2*np.pi*np.where((t*3)%1<.5,520,390)*t))*.3*np.minimum(1,(d-t)/.2)
def roll(d):t=tt(d);return flt(nz(d),'band',[60,260])*(1+.6*np.sin(2*np.pi*4.5*t))*np.minimum(1,np.minimum(t/.2,(d-t)/.3))
def snip():
    y=np.zeros(int(.2*S))
    for o in(0,.05):t=tt(.05);add(y,flt(nz(.05),'high',4500)*np.exp(-t*90),o)
    return y
def bells(d):
    y=np.zeros(int((d+.3)*S));t=0
    while t<d:
        x=tt(.16);add(y,sum(np.sin(2*np.pi*f*x) for f in(4100,5230,6480))*np.exp(-x*26)/3,t,.8);t+=.17
    return y
def hum(d,f=60):t=tt(d);return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t))*np.minimum(1,np.minimum(t/.4,(d-t)/.4))*.3
def beep():t=tt(.12);return np.sin(2*np.pi*1400*t)*np.sin(np.pi*t/.12)
def kidcry(d):t=tt(d);f=620+90*np.sin(2*np.pi*2.2*t)+14*np.sin(2*np.pi*7*t);p=2*np.pi*np.cumsum(f)/S;return flt(np.tanh(2*np.sin(p)+np.sin(2*p)),'band',[600,3200])*np.maximum(0,np.sin(2*np.pi*1.1*t))**.5*.4
st=lambda k,o=0:L[k]['start']+o
en=lambda k,o=0:L[k]['end']+o
hz=lambda m:440*2**((m-69)/12)
C_,F_,G_,D_,A_=(48,60,64,67),(53,60,65,69),(55,59,62,67),(50,62,66,69),(57,60,64,69)
A1=[(67,1.5),(65,.5),(64,1),(62,1),(60,1),(62,1),(64,1),(60,1),(62,.5),(64,.5),(65,.5),(62,.5),(64,1.5),(62,.5),(60,1),(59,1),(60,2)]
DECK=(A1*2+[(62,1.5),(64,.5),(65,1),(62,1),(64,1.5),(65,.5),(67,1),(62,1),(64,.5),(66,.5),(67,1),(69,.5),(71,.5),(72,1),(71,1),(69,1),(67,2)]+A1[:8]+[(69,.5)]*4+[(67,1.5),(65,.5),(64,1),(62,1),(60,2)],4,[C_,C_,G_,C_]*2+[G_,C_,G_,G_,C_,C_,F_,C_])
j=[(64,1),(64,1),(64,2),(64,1),(64,1),(64,2),(64,1),(67,1),(60,1.5),(62,.5),(64,4),(65,1),(65,1),(65,1.5),(65,.5),(65,1),(64,1),(64,1),(64,.5),(64,.5)]
JING=(j+[(64,1),(62,1),(62,1),(64,1),(62,2),(67,2)]+j+[(67,1),(67,1),(65,1),(62,1),(60,4)],4,[C_,C_,C_,C_,F_,C_,D_,G_,C_,C_,C_,C_,F_,C_,G_,C_])
SIL=([(67,1.5),(69,.5),(67,1),(64,3)]*2+[(74,2),(74,1),(71,3),(72,2),(72,1),(67,3)]+[(69,2),(69,1),(72,1.5),(71,.5),(69,1),(67,1.5),(69,.5),(67,1),(64,3)]*2+[(74,2),(74,1),(77,1.5),(74,.5),(71,1),(72,3),(76,3),(72,1),(67,1),(64,1),(67,1.5),(65,.5),(62,1),(60,3)],3,[C_]*4+[G_,G_,C_,C_]+[F_,F_,C_,C_]*2+[G_,G_,C_,C_,C_,G_,C_,C_])
def pluck(f,d):x=tt(min(1.1,d+.35));return (np.sin(2*np.pi*f*x)+.45*np.sin(4*np.pi*f*x)*np.exp(-x*5)+.2*np.sin(8*np.pi*f*x)*np.exp(-x*12))*np.exp(-x*5)
def bell(f,d):x=tt(1.2);return (np.sin(2*np.pi*f*x)+.5*np.sin(2*np.pi*f*2.76*x)*np.exp(-x*6)+.25*np.sin(2*np.pi*f*5.4*x)*np.exp(-x*12))*np.exp(-x*4)
def choir(f,d):
    x=tt(d+.25);o=0
    for k in(-.006,0,.005):
        p=2*np.pi*f*(1+k)*x+.05*np.sin(2*np.pi*5*x);o=o+sum(np.sin(h*p)*a for h,a in((1,1),(2,.55),(3,.3),(4,.12)))
    return o/3*np.minimum(1,np.minimum(x/.12,(d+.25-x)/.25))
def kick():x=tt(.22);return np.sin(2*np.pi*(50*x+5*(1-np.exp(-x*40))))*np.exp(-x*14)
def play(a,z,tune,bpm,style,g=1,tr=0,skip=0):
    mel,bpb,ch=tune;b=60/bpm;tot=sum(d for _,d in mel);t=a;i=0
    while t<z-.05:
        m,d=mel[i%len(mel)];f=hz(m+tr)
        if style=='choir':
            add(mu,choir(f,d*b)*.9,t,g*.32);add(mu,choir(f/2,d*b),t,g*.2)
        elif style=='soft':add(mu,bell(f*2,d*b),t,g*.16)
        elif style=='sneak':add(mu,pluck(f/2,d*b),t,g*.4)
        else:add(mu,pluck(f*2,d*b),t,g*.27);add(mu,bell(f*4,d*b),t,g*.05);add(mu,pluck(f,d*b),t,g*.2)
        t+=d*b;i+=1
    k=0
    while a+k*b/2<z-.05:
        q=a+k*b/2;bt=k/2;c=[x+tr for x in ch[int(bt//bpb)%len(ch)]];on=k%2==0;inb=int(bt%bpb)
        if style in('party','riot'):
            x=tt(.3)
            if on:add(mu,kick(),q,g*(.95 if inb%2==0 or style=='riot' else .5))
            if on and inb%2==1:add(mu,snare(),q,g*.5)
            bs=np.sin(2*np.pi*hz(c[0]-12)*x);bs=np.tanh(bs*(4 if style=='riot' else 1.6));add(mu,bs*np.exp(-x*6),q,g*.42)
            if not on:
                for m in c[1:]:add(mu,pluck(hz(m),.1)[:int(.16*S)]*np.linspace(1,0,int(.16*S)),q,g*.12)
            add(mu,flt(nz(.05),'high',7000)*np.exp(-tt(.05)*70),q,g*.2)
        elif style in('soft','choir'):
            if on and inb==0:
                for m in c[1:]:add(mu,choir(hz(m),b*bpb*.95),q,g*.055)
        elif style=='sneak' and on:
            x=tt(.3);add(mu,np.sin(2*np.pi*hz(c[0]-12)*x)*np.exp(-x*8),q,g*.4)
        k+=1
def saw(f,d,c=2600):
    x=tt(d);o=sum(((f*(1+k)*x+k*31)%1)*2-1 for k in(-.006,0,.007))/3;return flt(o,'low',c)
def lead(f,d):x=tt(d+.12);return saw(f,d+.12,4200)*np.minimum(1,x/.006)*np.exp(-x*3.2)*np.minimum(1,(d+.12-x)/.05)
def clp():
    y=np.zeros(int(.25*S))
    for o in(0,.011,.022):x=tt(.16);add(y,flt(nz(.16),'band',[900,5200])*np.exp(-x*30),o,.5)
    return y
def edm(a,z,prog,bpm,mel,g=1,full=1):
    b=60/bpm;k=0
    while a+k*b/4<z-.02:
        q=a+k*b/4;bar=(k//16)%len(prog);c=prog[bar];st4=k%16
        if st4%4==0 and full:add(mu,kick(),q,g*1.0)
        if st4 in(4,12) and full:add(mu,clp(),q,g*.55)
        if st4%4==2:add(mu,flt(nz(.09),'high',7000)*np.exp(-tt(.09)*40),q,g*.26)
        if st4%4!=0:
            x=tt(b/4);bs=np.tanh(2.5*np.sin(2*np.pi*hz(c[0]-12)*x))*np.exp(-x*5);add(mu,bs,q,g*.36)
        if st4 in(0,3,6,10,13):
            for m in c[1:]:add(mu,saw(hz(m),b*.32)*np.linspace(1,0,int(b*.32*S))**1.4,q,g*.13)
        m=mel[k%len(mel)]
        if m:add(mu,lead(hz(m),b/4*1.6),q,g*.2)
        k+=1
def pad(ms,d,cut=1300):
    x=tt(d);return sum(saw(hz(m),d,cut) for m in ms)/len(ms)*np.minimum(1,np.minimum(x/(.35*d),(d-x)/(.3*d)))
def piano(f,d=1.8):x=tt(d);return sum(np.sin(2*np.pi*f*h*x)*np.exp(-x*(2.2+h*1.1))/h**1.4 for h in(1,2,3,4,5))
def tom():x=tt(.7);return np.sin(2*np.pi*(62*x+7*(1-np.exp(-x*22))))*np.exp(-x*6)
def doc(a,z,prog,bpm,g=1,pulse=1,keys=1,tick=0):
    b=60/bpm;k=0
    while a+k*b<z-.05:
        q=a+k*b;c=prog[(k//4)%len(prog)];L_=min(4*b+.5,z-q+.4)
        if k%4==0:add(mu,pad(c,L_),q,g*.5);x=tt(L_);add(mu,np.sin(2*np.pi*hz(c[0]-12)*x)*np.minimum(1,np.minimum(x/.2,(L_-x)/.4)),q,g*.36)
        if keys:
            for j,m in((0,c[1]+12),(.5,c[2]+12)) if k%2==0 else ((0,c[-1]+12),):add(mu,piano(hz(m)),q+j*b,g*.2*keys)
        if pulse:
            for j in(0,.5):x=tt(b*.42);add(mu,np.tanh(2*np.sin(2*np.pi*hz(c[0])*x))*np.exp(-x*9),q+j*b,g*.26*pulse)
            if k%4==0:add(mu,tom(),q,g*.8*pulse)
            if k%8==7:add(mu,tom(),q+.5*b,g*.5*pulse)
        if tick:
            for j in(0,.5):add(mu,flt(nz(.03),'high',5000)*np.exp(-tt(.03)*160),q+j*b,g*.4*tick)
        k+=1
def riser(d):x=tt(d);return flt(nz(d),'band',[600,6000])*(x/d)**2.4
Am,F_m,Cm_,Gm_=(45,57,60,64),(41,57,60,65),(48,55,60,64),(43,55,59,62)
Dm,Bb,Am7=(38,53,57,62),(46,53,58,62),(45,52,57,60)
def F(f,k,o=0,g=.3):add(fx,f,st(k,o),g)
if e=='e1':
    play(0,st('set1',-.1),DECK,150,'riot');play(st('set1'),st('set2',.9),DECK,112,'soft',1.3);play(st('boat',-.05),st('party',-.1),DECK,120,'sneak',1,-3)
    play(st('party',-.05),st('cap0',-.1),DECK,148,'party',1.15);play(st('hide1'),en('hide1'),DECK,120,'sneak',.9,-3);play(st('dav0'),st('dav2',-.1),DECK,150,'party',.8)
    play(st('riot1',2.7),st('morn',-.1),DECK,160,'riot',1.05);play(st('trial',.6),st('vote1',-.1),DECK,104,'soft',1.2);play(st('vote1'),T['dur'],DECK,132,'party',.9)
    for k in('hook2','set1','boat','party','hide1','dav0','dav1','riot2','trial','vote1','follow'):F(who(),k,-.18,.28)
    F(glass(9),'hook1',.05,.8);F(crowd(3.2),'hook1',0,.25);F(boom(),'hook2',.1,.7);F(ding(),'hook2',.3,.2);F(boom(),'set1',4.75,.55);F(bad(),'set2',1.0,.35);F(wind(6.2),'boat',0,.25)
    for i in range(4):F(splash(),'boat',.4+i*1.5,.2)
    F(pop(300),'boat',3.2,.5);F(crowd(3.2),'party',-.05,.3);F(scr(),'cap0',-.25,.6);F(boom(),'cap0',.25,.9)
    for i in range(3):F(thud(),'cap0',.1+i*.4,.7)
    F(thud(),'hide1',.4,.7);F(pop(500),'hide1',2.7,.5);F(ding(),'hide1',4.0,.2)
    for i in range(9):F(thud(),'dav0',i*.24,.35)
    F(scr(),'dav2',-.1,.5);F(boom(),'dav2',.35,.8);F(pop(700),'dav2',1.0,.4);F(shim(),'dav3',1.8,.22)
    F(rolls(2.4),'riot1',.4,.16);F(crowd(9),'riot1',2.7,.3)
    for o in(0,.7,1.4):F(thud(),'riot2',o,.6)
    for o in(3.15,3.5,3.95,4.4,4.9):F(glass(7),'riot2',o,.65)
    F(boom(),'riot2',3.15,.7);F(rolls(1.5),'morn',.1,.28);F(pop(380),'morn',2.6,.5);F(pop(330),'morn',3.6,.5)
    F(thud(),'trial',.85,1.1);F(thud(),'trial',1.2,1.1);F(trom(),'trial',1.9,.18)
if e=='e2':
    play(0,st('set1',-.1),DECK,132,'party',.95);play(st('sing1',.35),st('sing2',.1),SIL,104,'choir',1.5);play(st('sing2',.35),st('walk1',-.05),JING,150,'choir',1.0)
    play(st('meet',-.05),st('gen',-.1),DECK,138,'party',1.0);play(st('end1',.1),st('vote1',-.1),SIL,104,'soft',2.0);play(st('vote1'),T['dur'],DECK,126,'party',.9)
    for k in('hook2','set1','lights','sing2','walk1','meet','trade','beer','hair','ball1','gen','vote1','follow'):F(who(),k,-.18,.26)
    F(boom(),'hook1',.8,.6);F(crowd(1.5),'hook2',0,.3);F(wind(13),'set1',0,.42)
    for o in(1.0,3.6):F(boom(),'set1',o,.28)
    F(pop(420),'set2',1.3,.4)
    for i in range(7):F(ding(),'lights',.5+i*.28,.14)
    F(clap(1.2),'sing2',.2,.3);F(wind(5.4),'walk1',-.1,.45);F(boom(),'walk1',1.75,.4);F(boom(),'walk2',.0,.5);F(shim(),'walk2',.7,.25)
    F(crowd(4.8),'meet',.4,.26);F(pop(600),'trade',.7,.45);F(ding(),'trade',1.1,.2);F(roll(3),'beer',0,1.0);F(crowd(2),'beer',1,.24)
    for i in range(9):F(snip(),'hair',.4+i*.48,.45)
    for i in range(6):F(thud(),'ball1',.1+i*.42,.55)
    F(crowd(2.3),'ball1',2.55,.38);F(clap(2),'ball1',2.6,.2);F(scr(),'gen',-.2,.5)
    for i in range(5):F(thud(),'gen',.55+i*.785,.9)
    F(wind(4),'end1',0,.4);F(shim(),'end2',2.2,.22);F(pop(500),'vote1',.4,.3)
if e=='e3':
    play(0,st('hook2',-.05),JING,150,'soft',1.7);play(st('hook2'),st('set1',-.1),JING,150,'party',.6);play(st('set1'),st('ring',.3),JING,96,'sneak',.9,-3)
    play(st('ad'),st('cry',.7),JING,140,'soft',1.7);play(st('ho',-.05),st('board1',-.05),JING,160,'party',1.1);play(st('board1'),st('board2',-.05),JING,120,'sneak',.9)
    play(st('call',-.05),st('now2',-.05),JING,152,'party',.9);play(st('now2'),st('vote1',-.1),JING,120,'soft',1.8);play(st('vote1'),T['dur'],JING,140,'party',.8)
    for k in('hook2','set1','shoup','kid1','prank','ad','cry','board1','call','next','now','now2','vote1','follow'):F(who(),k,-.18,.26)
    F(ding(),'hook1',.1,.15);F(boom(),'hook2',.0,.8);F(hum(9.5),'set1',0,.4)
    for i in range(6):F(beep(),'set1',.6+i*1.35,.07)
    F(ring(1.0),'ring',1.92,.32);F(ring(.75),'ring',2.88,.22);F(boom(),'ring',1.9,.6);F(thud(),'shoup',.4,.7);F(hum(1.5),'shoup',0,.4)
    F(boom(),'prank',.0,.6);F(bad(),'prank',.8,.35);F(shim(),'ad',.25,.2);F(pop(400),'ad',3.3,.4);F(bad(),'ad',3.6,.35)
    F(kidcry(1.5),'cry',1.2,.2);F(boom(),'cry',2.75,.4);F(crowd(1),'ho',.1,.12);F(shim(),'ho',.1,.25)
    F(thud(),'board1',2.35,.9);F(pop(700),'board1',2.4,.4);F(scr(),'board2',-.15,.5);F(alarm(1.0),'board2',0,.3);F(boom(),'board2',1.1,.9);F(pop(600),'board2',1.0,.35)
    F(ding(),'call',.4,.25);F(bells(3),'call',3.0,.22);F(wind(3),'call',3,.2);F(crowd(3),'next',0,.3);F(clap(2.8),'next',.1,.2)
    for o in(.2,1.6,3.6,4.9):F(ring(.35),'now',o,.07)
    F(crowd(6),'now',0,.1);F(shim(),'now2',.1,.25);F(ring(.8),'vote1',-.05,.16);F(ring(.8),'vote1',1.3,.13)
if e=='e4':
    YD=([(67,.5),(67,.5),(69,.5),(71,.5),(67,.5),(71,.5),(69,.5),(62,.5),(67,.5),(67,.5),(69,.5),(71,.5),(67,1),(66,1),(67,.5),(67,.5),(69,.5),(71,.5),(72,.5),(71,.5),(69,.5),(67,.5),(66,.5),(62,.5),(64,.5),(66,.5),(67,1),(67,1),(64,.75),(66,.25),(64,.5),(62,.5),(64,.5),(66,.5),(67,1),(62,.75),(64,.25),(62,.5),(60,.5),(59,1),(62,1),(64,.75),(66,.25),(64,.5),(62,.5),(64,.5),(66,.5),(67,.5),(64,.5),(62,.5),(67,.5),(66,.5),(69,.5),(67,1),(67,1)],4,[(43,59,62,67),(43,59,62,67),(43,59,62,67),(50,57,62,66)]*2+[(48,60,64,67),(43,59,62,67),(48,60,64,67),(50,57,62,66)])
    play(0,st('set1',-.1),YD,150,'riot',.9);play(st('set1'),st('pig1',-.05),YD,108,'soft',1.5);play(st('pig1'),st('shot1',.9),YD,104,'sneak',1);play(st('pay'),st('arr'),YD,112,'sneak',.9)
    play(st('us',-.05),st('adm1',-.1),YD,144,'party',1.0);play(st('adm1'),st('adm2'),YD,116,'sneak',.9);play(st('share',-.05),st('kais',-.05),YD,132,'party',1.0);play(st('kais'),st('kais',2.1),YD,104,'soft',1.4);play(st('kais',2.25),st('end',-.1),YD,150,'party',.9);play(st('end'),st('vote1',-.1),SIL,110,'choir',1.4);play(st('vote1'),T['dur'],YD,128,'party',.85)
    for k in('hook2','set1','pig1','shot1','pay','arr','us','gb','both1','both2','adm1','adm2','share','race','kais','end','vote1','follow'):F(who(),k,-.18,.26)
    F(crowd(2.2),'hook1',0,.3);F(boom(),'hook2',.1,.8);F(ding(),'hook2',.3,.2);F(pop(500),'set1',4.2,.4);F(crowd(2.2),'set1',4.3,.2)
    for i in range(9):F(snip(),'pig1',.5+i*.27,.4)
    F(bad(),'pig1',3.15,.4);F(boom(),'shot1',1.35,1.6);F(flt(nz(.4),'low' if 0 else 'band',[200,6000])*np.exp(-tt(.4)*12),'shot1',1.35,1.3);F(pop(420),'shot1',1.6,.4)
    F(shim(),'own',.1,.3);F(ding(),'pay',.6,.15);F(scr(),'pay',1.5,.5);F(pop(700),'pay',1.65,.45);F(boom(),'pay',2.75,.5);F(boom(),'arr',1.25,.6);F(crowd(1.6),'arr',1.2,.25)
    F(rolls(1.4),'us',0,.25);F(wind(1.5),'gb',0,.3);F(splash(),'gb',.3,.35);F(boom(),'gb',.4,.6)
    for i in range(6):F(pop(380+i*50),'both1',.05+i*.32,.35)
    for i in range(3):F(thud(),'both1',3.6+i*.35,1.0)
    F(boom(),'both2',.1,.8);F(crowd(2.6),'both2',0,.25);F(crowd(1.8),'adm1',0,.2)
    for i in range(3):F(thud(),'adm1',2.6+i*.25,.7)
    F(scr(),'adm2',-.15,.45);F(boom(),'adm2',.2,.7);F(ding(),'share',3.0,.25);F(crowd(3.3),'race',0,.32);F(clap(3),'race',.1,.2)
    for i in range(6):F(thud(),'race',1.75+i*.3,.5)
    F(rolls(1.9),'kais',.2,.14);F(clap(1.5),'kais',2.3,.3);F(crowd(1.6),'kais',2.3,.3);F(shim(),'end',.6,.35);F(pop(500),'vote1',.4,.3)
if e=='e5':
    a_=[(69,1),(69,.5),(69,.5),(69,1),(69,.5),(69,.5),(69,1),(62,1),(65,1),(69,1),(67,1),(67,.5),(67,.5),(67,1),(67,.5),(67,.5),(67,1),(60,1),(64,1),(67,1),(69,1),(69,.5),(69,.5),(69,1),(69,.5),(69,.5),(69,1),(71,1),(72,1),(74,1),(72,1),(69,1),(67,1),(64,1),(62,2),(62,2)]
    DS=(a_,4,[(50,57,62,65),(50,57,62,65),(48,55,60,64),(48,55,60,64),(50,57,62,65),(50,57,62,65),(48,55,60,64),(50,57,62,65)])
    play(0,st('set1',-.1),DS,170,'riot',.9);play(st('set1'),st('ask',-.05),DS,150,'party',.95);play(st('ask'),en('ask'),DS,120,'sneak',.9);play(st('fifty'),st('ton',-.05),DS,120,'sneak',.9)
    play(st('wait',1.55),st('nap',-.1),DS,132,'party',.8);play(st('nap'),st('nap',1.7),DS,172,'party',1);play(st('poem1'),st('poem2',1.2),SIL,120,'soft',1.5);play(st('game',-.05),st('joke',-.05),DS,168,'party',1.05)
    play(st('joke'),en('joke'),DS,112,'soft',1.5);play(st('paid',-.05),st('back',-.1),DS,176,'party',1);play(st('back'),st('caught',-.1),DS,150,'riot',.9,-5);play(st('end1'),st('end2',-.1),DS,140,'riot',.85,-5);play(st('end3'),st('vote1',-.1),DECK,150,'party',.95);play(st('vote1'),T['dur'],DS,150,'party',.85)
    for k in('hook2','set1','ask','fifty','ton','wait','nap','poem1','poem2','game','joke','paid','back','caught','end1','end3','vote1','follow'):F(who(),k,-.18,.26)
    F(crowd(1.8),'hook1',0,.3);F(boom(),'hook1',1.1,.6);F(scr(),'hook2',-.1,.5);F(splash(),'set1',.2,.3);F(splash(),'set1',1.4,.25);F(boom(),'set1',5.0,.6);F(thud(),'set1',4.95,.9)
    F(pop(500),'ask',.6,.4);F(bad(),'laugh',.1,.2);F(pop(650),'laugh',1.0,.3);F(ding(),'fifty',3.05,.4);F(boom(),'fifty',3.05,.7)
    for i in range(14):F(thud(),'ton',.28+i*.05,.5);F(ding(),'ton',.3+i*.05,.05)
    F(shim(),'ton',1.0,.3);F(splash(),'wait',.3,.25);F(crowd(1.7),'nap',0,.28);F(scr(),'nap',1.6,.6);F(wind(2),'nap',1.8,.3);F(boom(),'poem2',1.25,.6)
    for i in range(3):F(pop(420),'game',.2+i*.5,.35)
    F(clap(1.5),'game',1.6,.2);F(shim(),'game',3.15,.25);F(crowd(1.7),'joke',2.5,.4);F(ding(),'paid',.2,.3);F(clap(3),'paid',.8,.2);F(boom(),'back',.05,.8);F(rolls(2.2),'back',.1,.2)
    for i in range(3):F(splash(),'back',2.4+i*.6,.35)
    F(scr(),'caught',.75,.55);F(boom(),'caught',.85,.8);F(thud(),'end1',.2,.9);F(ding(),'end1',.4,.25);F(boom(),'end2',-.05,1.2);F(thud(),'end2',0,1.3);F(trom(),'end2',.8,.12);F(crowd(2.3),'end3',0,.3);F(pop(500),'vote1',.4,.3)
pul=(2.9,3.6,4.2)
if e=='p1':
    jb=[76,0,76,0,76,0,0,0,76,0,76,0,76,0,0,0,76,0,79,0,72,0,0,74,76,0,0,0,0,0,0,0];jv=[Cm_,Cm_,F_m,Gm_]
    edm(0,st('set1',-.05),jv,126,jb,1);edm(st('set1'),st('ho',-.1),jv,112,jb,.75,0);edm(st('second'),st('name',-.1),jv,126,jb,.95)
    play(st('fight'),st('battle',-.1),JING,140,'sneak',.9,-3);edm(st('battle',-.02),st('cop0',.3),[Am,F_m],132,[81,0,79,81,0,76,0,79,81,0,84,0,81,79,76,0],1.25)
    play(st('cop0',.3),st('line',-.05),JING,116,'sneak',.95,-3);play(st('line'),st('line',5.1),JING,132,'sneak',1);play(st('real',-.3),st('cop3',.2),JING,96,'soft',1.6);play(st('gone'),st('vote1',-.1),JING,132,'soft',1.5);edm(st('vote1',-.1),T['dur'],jv,126,jb,.85)
    for k in('hook2','set1','app','first','second','nine','fight','battle','cop0','turn','line','real','gone','vote1','follow'):F(who(),k,-.18,.26)
    F(bells(1.8),'hook1',0,.25);F(crowd(1.3),'hook2',0,.4);F(boom(),'hook2',0,.7);F(pop(500),'app',3.7,.5);F(bad(),'app',4.0,.35)
    for i in range(2):F(thud(),'first',.62+i*.25,1.0)
    F(shim(),'first',1.2,.25)
    for i in range(2):F(thud(),'second',.3+i*.22,1.0)
    F(pop(600),'second',1.5,.4);F(flt(np.tanh(3*np.sin(2*np.pi*330*tt(.5))),'low',2500),'second',2.75,.22)
    F(crowd(6),'nine',0,.28);F(bad(),'list',.2,.3);F(boom(),'battle',0,1.1);F(crowd(1.4),'battle',0,.45);F(scr(),'cop0',-.05,.7);F(alarm(1.4),'cop0',.1,.4)
    F(scr(),'turn',-.1,.4);F(boom(),'turn',.5,.8);F(bad(),'cop2',.3,.2)
    for o in pul:F(pop(900),'line',o,.8);F(crowd(.4),'line',o,.15)
    F(rolls(1.6),'line',5.2,.22);F(boom(),'line',7.0,.9);F(shim(),'real',0,.35);F(boom(),'white',.1,.5);F(shim(),'gone',.5,.4);F(pop(420),'gone',1.6,.4);F(ding(),'gone',4.9,.4);F(trom(),'gone',5.0,.2)
if e=='p2':
    pv=[Am,F_m,Cm_,Gm_];pm=[81,0,0,79,0,0,76,0,79,0,76,0,74,72,0,0,77,0,0,76,0,0,72,0,74,0,76,0,74,71,0,0]
    edm(0,st('bell',-.05),pv,124,pm,.95);play(st('bell',.8),st('g3',-.1),DECK,118,'sneak',.95,-3);play(st('booth'),st('drop'),DECK,96,'sneak',.8,-5)
    edm(st('drop',1.0),st('cop0',-.05),pv,132,[81,81,0,81,0,84,0,81,79,79,0,79,0,76,0,79],1.4);play(st('cop0'),st('g4',-.1),DECK,116,'sneak',.9,-3);play(st('teach'),st('twist',-.1),DECK,120,'soft',1.5)
    edm(st('twist'),st('g5',-.1),pv,124,pm,.75,0);edm(st('vote1',-.1),T['dur'],pv,124,pm,.85)
    for k in('hook2','set1','bell','lie','look','booth','drop','crazy','cop0','point','teach','twist','vote1','follow'):F(who(),k,-.18,.26)
    F(boom(),'hook2',.5,.6);F(crowd(5),'set1',.6,.2);F(ding(),'bell',.55,.55);F(ding(),'bell',.8,.45);F(boom(),'bell',1.9,.6);F(crowd(2.4),'lie',0,.2);F(scr(),'g3',-.2,.7);F(boom(),'g3',.2,.6);F(thud(),'look',4.6,1.0)
    F(riser(1.9),'booth',3.1,.5);F(shim(),'booth',4.3,.4);F(boom(),'drop',1.0,1.6);F(crowd(3),'drop',1.0,.4);F(crowd(4.2),'crazy',0,.45);F(clap(3.8),'crazy',.1,.3)
    F(scr(),'cop0',-.1,.7);F(alarm(1.4),'cop0',.1,.4);F(boom(),'point',.3,.6);F(pop(500),'point',.4,.4);F(shim(),'g4',.1,.25);F(bad(),'cop2',.1,.3);F(trom(),'teach',2.6,.16)
    for i in range(8):F(snip(),'twist',.5+i*.27,.2)
    F(thud(),'twist',5.6,1);F(boom(),'g5',0,.9);F(crowd(1),'g5',.7,.3)
if e=='p3':
    pv=[F_m,Gm_,Am,Cm_];pm=[84,0,81,0,79,0,81,0,0,79,0,76,79,0,0,0,83,0,79,0,76,0,79,0,0,76,0,74,76,0,0,0]
    edm(0,st('hook2',-.05),pv,128,pm,1.15);edm(st('set1'),st('ten',-.05),pv,112,pm,.7,0);edm(st('ten'),st('odd',-.05),pv,128,pm,1.0);play(st('odd'),st('text',1.9),DECK,108,'sneak',.95,-3)
    doc(st('text',2.0),st('panic',-.05),[Am,F_m],150,1.0,1,0,1);doc(st('panic'),st('surp',-.5),[Am],168,.9,1,0,1);edm(st('surp',-.02),st('dad0',-.1),pv,128,pm,1.4)
    play(st('dad0',.6),st('in',-.1),SIL,112,'soft',1.7);edm(st('in'),st('in',4.0),pv,132,pm,1.2);play(st('in',4.2),st('steve',-.1),DECK,112,'sneak',.9,-3);edm(st('d3',-.05),st('end',-.05),pv,128,pm,1.0);play(st('end'),st('vote1',-.1),DECK,116,'soft',1.5);edm(st('vote1',-.1),T['dur'],pv,128,pm,.85)
    for k in('hook2','set1','ten','odd','ring','text','car','panic','dad0','cal','in','d2','end','vote1','follow'):F(who(),k,-.18,.26)
    F(crowd(1.8),'hook1',0,.4);F(scr(),'hook2',-.1,.7);F(boom(),'hook2',.2,.9);F(crowd(5),'ten',0,.25);F(roll(2),'ten',3.5,.9)
    for i in range(3):F(flt(np.tanh(2*np.sin(2*np.pi*120*tt(.3))),'low',900)*(1+np.sign(np.sin(2*np.pi*28*tt(.3)))),'ring',.05+i*.42,.35)
    F(boom(),'text',2.0,1.0);F(bad(),'text',2.05,.4);F(boom(),'car',.6,.7);F(flt(np.tanh(3*np.sin(2*np.pi*370*tt(.4))),'low',2500),'car',1.0,.25);F(rolls(2),'panic',3.3,.2);F(crowd(1.6),'surp',0,.6);F(boom(),'surp',0,1.1);F(clap(1.4),'surp',.2,.4)
    F(thud(),'dad0',.3,.7);F(shim(),'cal',1.2,.4);F(boom(),'cal',1.4,.5);F(crowd(4),'in',0,.4);F(alarm(1.4),'in',4.1,.4);F(scr(),'in',3.9,.6);F(scr(),'d2',1.15,.4);F(crowd(1.2),'d3',0,.45);F(trom(),'end',1.0,.14)
if e=='p5':
    pv=[Am,F_m,Cm_,Gm_];pm=[76,0,81,0,79,0,76,0,0,74,76,0,72,0,0,0,77,0,81,0,79,0,76,0,0,74,72,0,74,0,0,0]
    edm(0,st('set1',-.05),pv,138,pm,1.15);edm(st('set1'),st('set1',3.3),pv,128,pm,.95);play(st('set1',3.4),st('keys',-.05),DECK,112,'sneak',.95,-3);play(st('keys'),st('don',-.1),DECK,96,'sneak',.9,-5)
    edm(st('don',1.5),st('radio',-.05),pv,140,pm,1.05);play(st('radio'),st('ten',-.1),DECK,104,'sneak',.95,-3);doc(st('ten'),st('stop',-.05),[Am,F_m],168,1.1,1.1,0,1)
    play(st('g4'),st('trunk',2.1),SIL,110,'soft',1.5);edm(st('trunk',2.3),st('cry',1.5),pv,138,pm,1.3);play(st('cry',1.6),st('twist',-.1),SIL,96,'choir',1.5);play(st('twist'),st('vote1',-.1),DECK,116,'sneak',.95,-3);edm(st('vote1',-.1),T['dur'],pv,132,pm,.85)
    def eng(d,a=70,z=150):x=tt(d);return flt(np.tanh(4*np.sin(2*np.pi*np.cumsum(np.linspace(a,z,len(x)))/S)),'low',1300)*np.minimum(1,np.minimum(x/.1,(d-x)/.2))
    def siren(d):x=tt(d);f=900+380*np.sin(2*np.pi*1.3*x);return np.tanh(1.6*np.sin(2*np.pi*np.cumsum(f)/S))*np.minimum(1,np.minimum(x/.05,(d-x)/.3))
    def skid(d):x=tt(d);f=1250+260*np.sin(2*np.pi*3.1*x)-200*x/d;return (flt(nz(d),'band',[1100,2600])*.7+.5*np.sin(2*np.pi*np.cumsum(f)/S))*np.minimum(1,np.minimum(x/.04,(d-x)/.2))
    def rocket(d=.7):x=tt(d);return np.sin(2*np.pi*(700*x+900*x*x))*np.sin(np.pi*x/d)*.5
    for k in('hook2','set1','walk','cook','keys','don','loud','conga','radio','ten','stop','trunk','cry','twist','vote1','follow'):F(who(),k,-.18,.24)
    F(siren(3.7),'hook1',-.03,.22);F(eng(2.2),'hook1',0,.4);F(skid(.8),'hook1',.05,.35);F(boom(),'hook2',.7,.7);F(crowd(3.2),'set1',0,.32);F(scr(),'set1',3.25,.7);F(siren(1.4),'set1',3.5,.2);F(boom(),'cop1',.0,.5)
    F(ding(),'g1',.1,.2)
    for i in range(10):F(snip(),'cook',1.15+i*.13,.35)
    F(ding(),'keys',1.2,.45);F(ding(),'keys',1.45,.3);F(shim(),'keys',1.2,.25);F(siren(4.2),'don',.1,.2);F(eng(2.7,90,170),'don',1.55,.4);F(skid(2.6),'don',1.6,.4);F(boom(),'cop2',.1,.6);F(skid(.7),'g2',0,.3);F(crowd(.9),'g2',.1,.2)
    F(pop(600),'loud',.5,.4);F(flt(np.sin(2*np.pi*2300*tt(.35)),'high',900)*np.minimum(1,(.35-tt(.35))/.1),'loud',1.5,.16);F(crowd(1.6),'g3',2.2,.25);F(crowd(4.6),'conga',0,.4);F(clap(2.4),'conga',2.1,.3)
    F(flt(nz(.3),'band',[900,4000]),'boss',-.08,.35);F(flt(nz(.15),'band',[900,4000]),'boss',1.35,.3);F(bad(),'cop3',.15,.25);F(crowd(1.5),'ten',0,.4);F(eng(3.4,60,190),'ten',1.5,.45);F(siren(3.2),'ten',1.5,.16);F(riser(1.2),'count',.1,.5)
    for i in range(3):F(boom(),'count',i*.4,.7)
    F(skid(1.0),'stop',-.05,.8);F(thud(),'stop',.75,1);F(shim(),'g4',.1,.25);F(thud(),'trunk',.35,1);F(pop(420),'trunk',.45,.4)
    for i in range(3):F(rocket(),'trunk',1.75+i*.12,.3)
    for i in range(9):
        F(boom(),'trunk',2.35+i*.52,1.0-.05*i)
        for j in range(5):F(flt(nz(.05),'high',2500)*np.exp(-tt(.05)*80),'trunk',2.6+i*.52+j*.05,.4)
    F(crowd(3),'trunk',2.4,.45);F(shim(),'cop4',.05,.2);F(bad(),'twist',1.2,.2);F(ding(),'g5',.8,.4)
if e=='e101':
    A=[Dm,Bb,F_m,Cm_]
    doc(0,st('set1',-.1),[Dm,Bb],84,1.15,.8,1);doc(st('set1'),st('oxy',-.1),A,80,1,.5,1);doc(st('oxy'),st('fall',2.4),[Dm,Bb],72,1,.35,.8);doc(st('fall',2.45),st('aval',-.1),[Dm],60,1,0,.8);doc(st('aval'),st('climb',-.05),[Dm,Bb],120,1.3,1.2,0,1);doc(st('climb'),st('fam',-.1),[Bb,Cm_,Dm,F_m],88,1.15,.9,1);doc(st('fam'),st('found',-.1),[Dm,Am7],60,1,0,1);doc(st('found'),st('hat',-.1),[Bb,F_m,Cm_,Dm],92,1.2,.9,1);doc(st('hat'),st('vote1',-.1),[F_m,Cm_,Bb,F_m],72,1.25,.3,1.2);doc(st('vote1'),T['dur'],[Dm,Bb],84,1,.6,1)
    for k in('hook2','set1','sit','search','food','climb','fam','found','hat','vote1','follow'):F(who(),k,-.18,.2)
    for k,d,g in(('hook1',2.6,.6),('set1',8,.5),('oxy',6,.8),('sit',5.4,.9),('food',6,.7),('fall',2.5,.7),('ropes',3.4,.8),('found',5.9,.4)):F(wind(d),k,0,g)
    F(boom(),'hook2',.1,.8);F(hum(4.0,26),'search',0,.8)
    for i in range(42):F(flt(nz(.06),'band',[80,500])*np.exp(-tt(.06)*50),'search',i*.085,.9)
    F(who(),'fall',2.4,.6);F(boom(),'fall',3.4,1.3);F(flt(nz(4.6),'band',[40,420])*np.minimum(1,np.minimum(tt(4.6)/1.2,(4.6-tt(4.6))/1.5)),'aval',-.1,1.8);F(boom(),'aval',1.7,1.1);F(shim(),'climb',.2,.2);F(boom(),'found',2.85,.6);F(shim(),'hat',3.5,.2)
if e=='e102':
    A=[Am,F_m,Dm,Gm_]
    doc(0,st('set1',-.1),[Am,F_m],112,1.2,1.1,.5,1);doc(st('set1'),st('truck',-.1),[Am,F_m,Cm_,Gm_],92,1,.4,1);doc(st('truck'),st('alarm',-.1),[Am,Dm],108,1.05,.9,.4,1);doc(st('alarm'),st('crown',-.1),A,126,1.25,1.2,.4,1);doc(st('crown'),st('arrest',-.1),[Dm,Am],84,1,.4,1);doc(st('arrest'),st('gone',-.1),[Am,F_m],108,1.1,.9,.6,1);doc(st('gone'),st('vote1',-.1),[Am,F_m,Dm,Am],76,1.1,.3,1.2);doc(st('vote1'),T['dur'],[Am,F_m],108,1,.8,.6,1)
    for k in('hook2','set1','truck','lift','alarm','case','four','scoot','crown','left','arrest','gone','vote1','follow'):F(who(),k,-.18,.22)
    F(boom(),'hook2',.1,.9);F(hum(2.4,55),'truck',0,.7);F(hum(1.7,85),'lift',0,.6)
    for k,o,d in(('lift',1.8,1.9),('alarm',1.4,1.6),('case',0,1.2)):F(flt(np.tanh(3*np.sin(2*np.pi*210*tt(d)))+.8*nz(d),'band',[700,5200])*np.minimum(1,np.minimum(tt(d)/.1,(d-tt(d))/.1)),k,o,.13)
    F(glass(9),'lift',3.3,.7);F(alarm(3.7),'alarm',0,.38);F(alarm(3.5),'case',0,.18);F(glass(10),'case',1.25,.9);F(shim(),'case',2.4,.25)
    for i in range(12):F(thud(),'four',i*.16,.4)
    F(flt(np.tanh(4*np.sin(2*np.pi*np.cumsum(70+60*np.minimum(1,tt(3.8)/2.5))/S)),'low',1400),'scoot',0,.3);F(ding(),'crown',1.42,.7);F(ding(),'crown',1.8,.4);F(ding(),'crown',2.1,.25);F(boom(),'crown',1.42,.6);F(alarm(2.4),'arrest',.1,.2);F(boom(),'gone',4.1,.9);F(boom(),'end',1.9,.5)
if e=='e103':
    A=[F_m,Cm_,Gm_,Am]
    doc(0,st('set1',-.1),[F_m,Gm_],88,1.2,.9,1);doc(st('set1'),st('crew',-.1),[Am,F_m,Cm_,Gm_],100,1.25,1,1);doc(st('crew'),st('rec',-.1),[Cm_,F_m],84,1,.4,1);doc(st('rec'),st('dark',-.1),A,96,1.2,.9,1);doc(st('dark'),st('dark',1.9),[Am],70,1,.3,.6);doc(st('dark2'),st('dist',-.1),[Am,Dm],56,.8,0,.8);doc(st('dist'),st('heat',-.1),[F_m,Cm_,Gm_,F_m],76,1.2,.3,1.2);doc(st('heat'),st('speed',-.05),[Dm,Am],92,1.05,.8,.4,1);doc(st('speed'),st('splash',-.4),[Dm,Bb],132,1.3,1.3,0,1);doc(st('splash'),st('vote1',-.1),[F_m,Cm_,Gm_,F_m],92,1.35,.8,1.2);doc(st('vote1'),T['dur'],[F_m,Gm_],88,1,.7,1)
    for k in('hook2','crew','toil','rec','dist','ecl','heat','splash','vote1','follow'):F(who(),k,-.18,.22)
    F(boom(),'hook2',.1,.7);F(flt(nz(4.2),'band',[40,900])*np.minimum(1,np.minimum(tt(4.2)/.3,(4.2-tt(4.2))/1.6)),'set1',2.9,1.5);F(boom(),'set1',3.0,1.4);F(bad(),'toil',.8,.2);F(clap(2.6),'rec',.3,.3);F(crowd(2.4),'rec',.3,.2)
    F(flt(nz(2.0),'high',2000)*np.linspace(1,0,int(2.0*S)),'dark',0,.25);F(beep(),'dark',2.0,.3);F(beep(),'dark',2.5,.2);F(boom(),'dark',2.0,.9);F(shim(),'dist',4.3,.2);F(shim(),'ecl',2.4,.25)
    F(flt(nz(5.1),'band',[60,1500])*np.minimum(1,np.minimum(tt(5.1)/.4,(5.1-tt(5.1))/.5)),'speed',-.1,1.4);F(boom(),'speed',0,1.1);F(who(),'splash',.3,.5);F(splash(),'splash',2.9,.9);F(crowd(1.6),'splash',5.5,.4);F(clap(1.6),'splash',5.5,.3)
for k in('voteA','voteB'):F(pop(520 if k=='voteA' else 680),k,.05,.55)
F(shim(),'follow',.0,.25)
ev=np.abs(vo);ev=sosfilt(butter(1,5,fs=S,output='sos'),ev);duck=1-.55*np.clip(ev*8,0,1)
bg=fx*.5*(1-.25*np.clip(ev*8,0,1))+mu*.24*duck
gc=np.ones(n)
for l in T['lines']:
    i,q=int(l['start']*S),int(l['end']*S);rr=lambda x:np.sqrt((x**2).mean())+1e-9
    gc[max(0,i-2400):q]=min(1,rr(vo[i:q]*.92)*10**(-10/20)/rr(bg[i:q]))
gc=np.convolve(np.pad(gc[::48],60,'edge'),np.ones(121)/121,'valid');gc=np.interp(np.arange(n),np.arange(len(gc))*48,gc);bg*=gc
mix=vo*.92+bg;mix=np.tanh(mix*1.1)/np.tanh(1.1);f=np.ones(n);f[-4800:]=np.linspace(1,0,4800)
sf.write(e+'/mix.wav',np.stack([mix*f]*2,1),S)
r=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9);print(e,{l['id']:round(float(r(bg[int(l['start']*S):int(l['end']*S)])-r(vo[int(l['start']*S):int(l['end']*S)]*.92)),1) for l in T['lines']})
