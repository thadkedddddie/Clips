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
def F(f,k,o=0,g=.3):add(fx,f,st(k,o),g)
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
if e=='e6':
    q,h=1/3,2/3
    JG=([(64,h),(64,q),(64,q),(62,q),(64,q),(65,1),(64,h),(64,q),(62,h),(62,q),(62,q),(60,q),(62,q),(64,1),(60,h),(62,q),(64,h),(64,q),(64,q),(62,q),(64,q),(65,1),(69,h),(69,q),(67,h),(67,q),(65,h),(62,q),(60,1),(60,h),(67,q)],2,[C_,C_,G_,C_,C_,F_,G_,C_])
    play(0,st('set1',-.1),JG,128,'party',1.0);play(st('set1'),st('milk',-.1),JG,104,'soft',1.5);play(st('milk'),st('grow',1.0),JG,92,'soft',1.7);play(st('hab',-.05),st('thief1',-.15),JG,132,'party',1.05)
    play(st('thief1'),st('thief2',.3),JG,96,'sneak',1,-5);play(st('ship'),st('ship',2.3),JG,112,'party',.8);play(st('enl1'),st('bat1',-.1),JG,124,'party',.95);play(st('bat1'),st('bat2',.4),JG,96,'sneak',1,-5);play(st('bat2',.5),st('promo',-.05),JG,120,'party',.9)
    play(st('promo'),st('end1',-.1),JG,132,'party',1.1);play(st('end1'),st('vote1',-.1),JG,92,'soft',1.8);play(st('vote1'),T['dur'],JG,122,'party',.85)
    for k in('hook2','set1','milk','name','hab','shower','thief1','thief2','ship','enl1','enl2','bat1','bat2','promo','end1','end2','vote1','follow'):F(who(),k,-.18,.26)
    F(boom(),'hook1',1.3,.6);F(boom(),'hook2',.1,.7);F(crowd(1.4),'hook2',0,.3);F(ding(),'hook2',.4,.25);F(pop(700),'set1',4.1,.35);F(ding(),'name',.5,.2)
    for i in range(6):F(pop(300+40*(i%2)),'milk',1.6+i*.28,.35)
    F(scr(),'grow',1.0,.5);F(boom(),'grow',1.15,1.2);F(thud(),'hab',.4,.8);F(crowd(1.3),'hab',0,.25);F(roll(1.4),'hab',1.35,.6);F(ding(),'hab',3.0,.3)
    F(flt(nz(2.1),'band',[1500,7000])*.5,'shower',0,.3)
    for i in range(3):F(pop(900),'shower',2.2+i*.55,.35)
    F(bad(),'shower',2.1,.35);F(boom(),'thief2',.0,.9);F(scr(),'thief2',.25,.6);F(crowd(1.6),'thief3',.75,.28)
    F(bells(.01),'ship',0,0);F(np.tanh(3*np.sin(2*np.pi*110*tt(1.3))+2*np.sin(2*np.pi*138*tt(1.3)))*np.minimum(1,np.minimum(tt(1.3)/.1,(1.3-tt(1.3))/.3)),'ship',.2,.22);F(bad(),'ship',2.9,.5);F(ding(),'enl1',.4,.3);F(thud(),'enl2',.1,.8);F(pop(650),'enl2',1.45,.5);F(thud(),'enl2',1.5,1.0)
    for o in(.3,1.5,2.7,4.4,5.6):F(boom(),'bat1',o,.4)
    F(wind(7),'bat1',0,.25);F(thud(),'bat2',.55,1.0);F(shim(),'bat2',1.1,.25)
    for i in range(5):F(thud(),'bat2',1.3+i*.5,.6)
    F(clap(1.8),'promo',0,.3);F(crowd(1.8),'promo',0,.3);F(boom(),'promo',1.65,.7);F(ding(),'promo',1.75,.4);F(crowd(2.4),'end2',.5,.3);F(pop(500),'vote1',.4,.3)
if e=='e7':
    A=[Am,F_m,Dm,Am]
    doc(0,st('set1',-.1),[Am,F_m],96,1.2,.9,1);doc(st('set1'),st('coll',-.1),[Am,F_m,Cm_,Gm_],84,1,.25,1.1);doc(st('coll'),st('coll',1.4),[Am],96,1,.8,.5);doc(st('coll',2.0),st('warn',-.1),[Am,Dm],88,1,.6,1);doc(st('warn'),st('leave',-.1),[Dm,Am],120,1.2,1.1,0,1);doc(st('leave'),st('back',-.1),[Am,F_m],80,1,.3,1,1)
    doc(st('back'),st('msg1',-.1),[Am,F_m],108,1.1,.8,.7,1);doc(st('msg1'),en('msg2',-.2),[F_m,Cm_,Gm_,Am],72,1.25,.2,1.3);doc(st('big',.2),st('surv',-.1),[Am,Dm],58,1,0,1);doc(st('surv'),st('tree',-.1),[F_m,Am],76,1,.25,1.1);doc(st('tree'),st('vote1',-.1),[F_m,Cm_,Gm_,Cm_],80,1.35,.3,1.4);doc(st('vote1'),T['dur'],[Am,F_m],96,1,.7,.8)
    for k in('hook2','set1','coll','crowd','warn','train','back','surv','heard','tree','vote1','follow'):F(who(),k,-.18,.2)
    crk=lambda d:sum(np.roll(flt(nz(d),'band',[700,5200]),i*97)*(rng.random(int(d*S))>.9985).astype(float).cumsum()%2*0 for i in range(1))+flt(nz(d),'band',[90,700])*np.minimum(1,np.minimum(tt(d)/.4,(d-tt(d))/.4))*(.8+.2*np.sin(2*np.pi*7*tt(d)))
    horn=lambda d,f=98:np.tanh(3*np.sin(2*np.pi*f*tt(d))+2*np.sin(2*np.pi*f*1.26*tt(d)))*np.minimum(1,np.minimum(tt(d)/.15,(d-tt(d))/.4))
    F(crk(2.9),'hook1',0,.8);F(boom(),'hook2',.05,.6);F(horn(1.6),'set1',.4,.12);F(wind(3),'set1',0,.3);F(horn(1.1,120),'coll',.1,.16);F(boom(),'coll',1.5,1.4);F(flt(nz(1.0),'band',[120,1800])*np.exp(-tt(1.0)*4),'coll',1.5,1.1);F(crk(1.6),'coll',4.4,.7);F(crk(2.6),'fire',0,.9);F(crk(1.8),'crowd',0,.6);F(crowd(3.2),'crowd',0,.12)
    for i in range(5):F(thud(),'warn',i*.16,.7)
    for i in range(5):F(thud(),'leave',.1+i*.24,.5)
    def mor(k,a,z,g):
        x=a;i=0;pt=(1,1,1,1,0,3,1,3,0,1,3,1,0,1,3,0,3,1,0)
        while x<z:
            d=pt[i%len(pt)];i+=1
            if d==0:x+=.16;continue
            n=.055*d;y=tt(n);F(np.sin(2*np.pi*760*y)*np.minimum(1,np.minimum(y/.004,(n-y)/.006)),k,x,g);x+=n+.055
    mor('hook2',0,1.5,.16);mor('set1',3.5,5.6,.12);mor('back',1.35,2.4,.2);mor('msg1',0,5.0,.17);mor('msg2',0,L['msg2']['end']-L['msg2']['start']-.1,.17);mor('heard',0,2.2,.1)
    chug=lambda d:flt(nz(d),'band',[120,1500])*np.maximum(0,np.sin(2*np.pi*4.2*tt(d)))**2*np.minimum(1,(d-tt(d))/.2)
    F(chug(3.2),'train',1.75,.6);F(horn(.9,330),'train',2.4,.1);F(chug(1.8),'tree',0,.45);F(hum(.5,48),'blast',-.5,0)
    F(boom(),'blast',.75,2.6);x=tt(4.2);F((flt(nz(4.2),'low',220)*2.2+flt(nz(4.2),'band',[220,1600])*.5*np.exp(-x*1.6))*np.exp(-x*.95)*np.minimum(1,x/.01),'blast',.75,2.6);F(wind(8),'big',3.0,.7);F(shim(),'tree',1.75,.3);F(bells(.01),'tree',0,0)
if e=='e8':
    def sir(d,g=1):
        x=tt(d);f=520+230*np.sin(2*np.pi*.9*x-1.2);ph=np.cumsum(f)/S*2*np.pi;return np.tanh(1.6*np.sin(ph)+.5*np.sin(2*ph))*np.minimum(1,np.minimum(x/.08,(d-x)/.25))
    bp=lambda f=880,d=.12:np.sin(2*np.pi*f*tt(d))*np.minimum(1,np.minimum(tt(d)/.004,(d-tt(d))/.02))
    def every(k,a,z,step,w,g):
        x=a
        while x<z:F(w,k,x,g);x+=step
    doc(.35,st('set1',-.1),[Am,F_m],112,1.1,1,.4);doc(st('set1'),st('alarm',-.1),[Am,Dm],76,.9,.15,.9);doc(st('alarm',.5),st('stakes',-.1),[Am,Am],120,1.2,1.1,0);doc(st('stakes'),st('think',-.1),[F_m,Cm_,Dm,Am],96,1.1,.9,.6);doc(st('think'),st('call',-.1),[Dm,Am],84,1,.35,1,1);doc(st('call'),st('wait',-.1),[F_m,Am],88,1.1,.6,.7,1);doc(st('wait'),st('none',-.6),[Am],60,.8,0,.3,1)
    doc(st('sun'),st('log',-.1),[F_m,Cm_,Gm_,Am],80,1.2,.25,1.3);doc(st('log'),st('end',-.1),[Dm,Am],72,.9,.1,1);doc(st('end'),st('vote1',-.1),[F_m,Cm_,Gm_,Cm_],80,1.35,.35,1.4);doc(st('vote1'),T['dur'],[Am,F_m],104,1,.9,.6)
    for k in('hook2','set1','job','stakes','think','doubt','sun','log','end','vote1','follow'):F(who(),k,-.18,.2)
    F(sir(4.2),'hook1',0,.12);F(hum(6,60),'set1',1.5,.05);every('set1',1.7,6.6,1.4,bp(1200,.06),.05);F(sir(4.6),'alarm',.35,.2);F(boom(),'alarm',.35,1.1);F(boom(),'alarm',2.9,1.0)
    for x in(.05,.85,1.75):F(boom(),'more',x-.02,.9);F(bp(700,.35),'more',x,.22)
    F(sir(5.2),'more',.1,.06);every('stakes',0,2.0,.5,bp(900,.1),.09);F(flt(nz(3),'band',[90,900])*np.minimum(1,np.minimum(tt(3)/.5,(3-tt(3))/.5)),'stakes',2.1,.6);F(riser(2),'stakes',2.6,.4)
    tk=flt(nz(.03),'band',[1800,6000])*np.exp(-tt(.03)*140)
    every('time',1.45,3.4,.5,tk,1.3);every('think',0,6.6,1.0,tk,.7);F(thud(),'call',.75,.6);every('wait',0,3.9,.5,tk,1.4);F(hum(4,48),'wait',0,.12)
    F(shim(),'sun',.4,.35);F(shim(),'sun',2.7,.2);F(wind(5),'end',0,.2);F(thud(),'log',2.1,.5)
if e=='e9':
    pat=lambda d,v=13:sum(0 for _ in [0]) or flt(nz(d),'band',[300,2600])*(np.maximum(0,np.sin(2*np.pi*v/3.14*tt(d)))**6)*np.minimum(1,np.minimum(tt(d)/.1,(d-tt(d))/.2))
    def bark(f=420):
        y=tt(.16);return np.tanh(2.5*(np.sin(2*np.pi*(f*y+180*y*np.exp(-y*20)))+.6*np.sin(2*np.pi*2*f*y)+.3*nz(.16)))*np.exp(-y*18)*np.minimum(1,y/.006)
    gust=lambda d:flt(nz(d),'band',[180,900])*(.55+.45*np.sin(2*np.pi*.45*tt(d)))*np.minimum(1,np.minimum(tt(d)/.3,(d-tt(d))/.4))
    doc(0,st('set1',-.1),[Am,F_m],116,1.2,1,.8);doc(st('set1'),st('relay',-.1),[Am,F_m,Dm,Am],80,1.05,.2,1.2);doc(st('relay'),st('togo',-.1),[F_m,Cm_],112,1.15,.9,.8);doc(st('togo'),st('kaas',-.1),[Am,F_m,Cm_,Gm_],112,1.2,1,.7);doc(st('kaas'),st('bliz',-.1),[Dm,Am],84,1,.25,1.1);doc(st('bliz'),st('flip',.7),[Am,Dm],122,1.15,1.1,.4);doc(st('lost'),st('found',-.5),[Dm,Am],66,1,.1,.9);doc(st('found'),st('rest',-.1),[F_m],72,1.2,0,1.4);doc(st('rest'),st('nome',-.1),[F_m,Cm_],112,1.15,.9,.8);doc(st('nome'),st('end',-.1),[F_m,Cm_,Gm_,Cm_],88,1.35,.5,1.4);doc(st('end'),st('vote1',-.1),[F_m,Cm_,Gm_,Cm_],80,1.35,.3,1.4);doc(st('vote1'),T['dur'],[Am,F_m],100,1,.8,.7)
    for k in('set1','plane','relay','togo','kaas','bliz','lost','rest','nome','saved','end','vote1','follow'):F(who(),k,-.18,.2)
    F(pat(4.4),'hook1',0,.5);F(gust(4.4),'hook1',0,.35)
    for x,f in((.15,430),(.42,520),(2.4,400)):F(bark(f),'hook1',x,.16)
    F(gust(3.4),'plane',0,.8);F(pat(2.2),'relay',0,.45);F(pat(4),'togo',0,.45);F(gust(4),'togo',0,.4);F(flt(nz(2.2),'band',[60,700])*np.exp(-tt(2.2)*1.6),'togo',4.05,1.5);F(boom(),'togo',4.05,1.0)
    F(bark(410),'kaas',1.7,.16);F(gust(5),'bliz',0,1.2);F(pat(2.4),'bliz',2.6,.4);F(riser(1),'flip',-.2,.6);F(boom(),'flip',.75,1.6);F(gust(2.4),'flip',0,1.3);F(thud(),'flip',1.25,1)
    F(gust(3),'lost',0,.8);F(gust(4),'dig',0,.6)
    for i in range(9):F(flt(nz(.12),'band',[900,5000])*np.exp(-tt(.12)*25),'dig',.1+i*.35,.5)
    F(shim(),'found',.1,.35);F(pat(2),'rest',2.4,.45);F(pat(2.4),'nome',0,.4)
    for x,f in((.5,430),(.8,500),(1.9,410),(2.2,540)):F(bark(f),'nome',x,.13)
    F(shim(),'saved',0,.25);F(bark(380),'end',1.9,.12);F(gust(6),'vote1',0,.35)
if e=='e10':
    und=lambda d:flt(nz(d),'low',170)*1.5*(.7+.3*np.sin(2*np.pi*.23*tt(d)))*np.minimum(1,np.minimum(tt(d)/.3,(d-tt(d))/.4))
    sea=lambda d:flt(nz(d),'band',[120,1400])*(.6+.4*np.sin(2*np.pi*.35*tt(d)))*np.minimum(1,np.minimum(tt(d)/.3,(d-tt(d))/.4))
    def drip():
        y=tt(.14);return np.sin(2*np.pi*(900*y+2600*y*y))*np.exp(-y*30)
    def blub():
        y=tt(.12);return np.sin(2*np.pi*(260*y+1500*y*y))*np.exp(-y*16)*np.minimum(1,y/.01)
    clang=lambda:sum(np.sin(2*np.pi*f*tt(.7))*np.exp(-tt(.7)*k) for f,k in((410,9),(633,11),(1007,15),(1490,22)))*.4
    creak=lambda d:np.tanh(3*np.sin(2*np.pi*(70*tt(d)+9*np.sin(2*np.pi*1.3*tt(d)))))*np.minimum(1,np.minimum(tt(d)/.4,(d-tt(d))/.6))
    def some(w,k,a,z,step,g):
        x=a;i=0
        while x<z:F(w(),k,x,g);x+=step*(.6+.8*rnd01(i));i+=1
    rnd01=lambda i:(np.sin(i*12.9898+4.1)*43758.5453)%1
    doc(0,st('set1',-.1),[Am,F_m],92,1.15,.5,1);doc(st('set1'),st('wave',-.1),[F_m,Cm_],84,1,.25,1.1);doc(st('wave'),st('sink',-.3),[Am,Dm],124,1.2,1.1,.3);doc(st('sink'),st('pocket',-.1),[Am],66,1.05,.1,.8);doc(st('pocket'),st('air',-.1),[Dm,Am],108,1.1,.8,.5);doc(st('air'),st('dark',.9),[Am,F_m],72,1,.1,1.1);doc(st('wait'),st('divers',-.1),[Am],60,.9,0,.6,1);doc(st('divers'),st('hand',-.1),[Dm,Am],100,1.1,.6,.6);doc(st('hand'),st('alive',-.45),[Am,Am],122,1.2,1.0,.3);doc(st('alive',-.2),st('crew',-.1),[F_m,Cm_,Gm_,Cm_],80,1.35,.25,1.4);doc(st('crew'),st('end',-.1),[Am,F_m],60,1.1,0,1.2);doc(st('end'),st('vote1',-.1),[F_m,Cm_,Gm_,Cm_],84,1.4,.35,1.4);doc(st('vote1'),T['dur'],[Am,F_m],96,1,.7,.7)
    for k in('hook2','set1','pocket','air','live','dark','divers','deco','crew','end','vote1','follow'):F(who(),k,-.18,.2)
    F(und(5),'hook1',0,.7);some(drip,'hook1',.3,2,.5,.12);some(blub,'hook1',2.1,4.6,.16,.14);F(sea(3),'set1',0,.45);F(sea(6),'set1',1.6,.15)
    F(sea(3.6),'wave',0,1.2);F(riser(1.6),'wave',.2,.5);F(boom(),'wave',1.75,1.7);F(flt(nz(1.8),'band',[150,3000])*np.exp(-tt(1.8)*1.8),'wave',1.75,1.4);F(creak(2),'wave',1.9,.12)
    F(und(4.4),'sink',-.3,1);some(blub,'sink',-.2,3,.11,.15);F(boom(),'sink',1.75,1.0);F(creak(1.6),'sink',1.9,.1)
    F(und(2.9),'pocket',0,.9);some(blub,'pocket',0,2.6,.15,.15);F(flt(nz(.8),'band',[400,4000])*np.exp(-tt(.8)*5),'pocket',2.85,1.0)
    for k,d in(('air',3),('live',5),('dark',4),('wait',4),('divers',1.5),('alive',2),('vote1',9)):F(und(d),k,0,.55);some(drip,k,.2,d-.4,.8,.11)
    F(thud(),'dark',1.35,.6)
    for x in(-.35,0,.42,.84,1.2,1.8,2.4):F(clang(),'divers',x,.2 if x<1.3 else .1)
    F(und(4),'divers',1.4,.8);some(blub,'divers',1.5,5,.18,.13);F(und(6),'hand',0,.8);some(blub,'hand',0,5,.2,.12);F(riser(1.7),'hand',2.5,.45);F(boom(),'hand',4.3,1.4)
    F(shim(),'alive',-.1,.35);F(hum(5,60),'deco',0,.06);F(sea(3.4),'crew',0,.35);F(sea(2.6),'end',0,.35);F(und(3),'end',2.65,.5);some(blub,'end',2.7,5,.2,.13);F(shim(),'end',2.7,.25)
if e=='e11':
    sea=lambda d,lo=150,hi=1500:flt(nz(d),'band',[lo,hi])*(.6+.4*np.sin(2*np.pi*.28*tt(d)))*np.minimum(1,np.minimum(tt(d)/.4,(d-tt(d))/.5))
    fizz=lambda d:flt(nz(d),'band',[2500,8000])*(.7+.3*np.sin(2*np.pi*.6*tt(d)))*np.minimum(1,np.minimum(tt(d)/.4,(d-tt(d))/.4))
    def gull():
        y=tt(.35);return np.sin(2*np.pi*(1500*y-900*y*y+40*np.sin(2*np.pi*14*y)))*np.sin(np.pi*y/.35)
    doc(0,st('set1',-.1),[F_m,Cm_],96,1.2,.5,1.2);doc(st('set1'),st('sea',-.1),[Cm_,F_m],84,1.1,.2,1.3);doc(st('sea'),st('clas',-.1),[Dm,Am],80,1.1,.4,.7,1);doc(st('clas'),st('tell',-.1),[F_m,Cm_],92,1,.3,1.2);doc(st('tell'),st('dad',-.1),[Am,F_m,Dm],96,1.15,.6,.7);doc(st('dad'),st('run',-.1),[Am,F_m],112,1.15,.9,.6);doc(st('run'),st('wave',.1),[Am,Dm],128,1.2,1.1,.3);doc(st('none',-.1),st('all',-.1),[F_m,Cm_],72,1.3,0,1.3);doc(st('all'),st('thx',-.1),[Am,F_m],60,1.1,0,1.1);doc(st('thx'),st('vote1',-.1),[F_m,Cm_,Gm_,Cm_],84,1.35,.35,1.4);doc(st('vote1'),T['dur'],[Am,F_m],100,1,.8,.7)
    for k in('set1','sea','clas','tell','doubt','cry','dad','run','thx','tip','vote1','follow'):F(who(),k,-.18,.2)
    for k,d in(('hook1',4.6),('set1',5),('sea',6.4),('tell',2.8),('doubt',4),('cry',4.6),('dad',1.6),('tip',2.4),('vote1',9)):F(sea(d),k,0,.3)
    for k,x in(('hook1',.3),('set1',.6),('set1',2.4),('doubt',2.4)):F(gull(),k,x,.07)
    F(fizz(5),'sea',1.0,.35);F(fizz(2.4),'tip',0,.3);F(sea(4,90,900),'run',0,.7);F(riser(2.4),'wave',.05,.6);F(sea(3.6,40,700),'wave',0,1.8);F(boom(),'wave',1.95,1.9);F(flt(nz(2),'band',[150,4000])*np.exp(-tt(2)*1.7),'wave',1.95,1.5);F(sea(2.6,60,600),'none',-.35,.4);F(sea(4),'all',0,.25);F(shim(),'none',0,.2);F(shim(),'thx',.2,.25)
if e=='e12':
    sea=lambda d,lo=150,hi=1500:flt(nz(d),'band',[lo,hi])*(.6+.4*np.sin(2*np.pi*.28*tt(d)))*np.minimum(1,np.minimum(tt(d)/.4,(d-tt(d))/.5))
    def gull():
        y=tt(.35);return np.sin(2*np.pi*(1500*y-900*y*y+40*np.sin(2*np.pi*14*y)))*np.sin(np.pi*y/.35)
    def horn(d=1.6):
        y=tt(d);return sum(np.sin(2*np.pi*f*y)*a for f,a in((98,1),(147,.6),(196,.5),(294,.25)))*np.minimum(1,np.minimum(y/.12,(d-y)/.4))*.5
    def prp(d):
        y=tt(d);return np.tanh(2*np.sin(2*np.pi*(92*y-3*y*y))+np.sin(2*np.pi*(138*y-4*y*y)))*np.sin(np.pi*y/d)**1.5
    def thud():
        y=tt(.3);return np.sin(2*np.pi*(120*y-120*y*y))*np.exp(-y*16)
    doc(0,st('set1',-.1),[Am,F_m],88,1.2,.4,1);doc(st('set1'),st('sink',-.1),[F_m,Cm_],84,1.05,.25,1.2);doc(st('sink'),st('raft',-.1),[Am,Dm],122,1.2,1.1,.3);doc(st('raft'),st('ship',-.1),[Dm,Am],80,1.05,.35,.9);doc(st('ship'),st('plane',-.1),[F_m,Am],88,1.1,.4,.9);doc(st('plane'),st('out',-.1),[Am,Dm],112,1.15,.8,.6);doc(st('out'),st('hk',-.1),[Am],60,1,0,1);doc(st('hk'),st('shark',-.1),[F_m,Cm_,Am],92,1.15,.5,1.1);doc(st('shark'),st('blue',-.1),[Am,Dm],126,1.2,1.1,.3);doc(st('blue'),st('map',-.1),[F_m,Cm_,Gm_,Cm_],84,1.35,.3,1.4);doc(st('map'),st('crew',-.1),[F_m,Cm_],84,1.1,.3,1.2);doc(st('crew'),st('king',-.1),[Am,F_m],60,1.1,0,1.1);doc(st('king'),st('vote1',-.1),[F_m,Cm_,Gm_,Cm_],84,1.35,.35,1.4);doc(st('vote1'),T['dur'],[Am,F_m],100,1,.8,.7)
    for k in('hook1','set1','raft','food','swim','ship','out','rain','blue','save','map','king','vote1','follow'):F(who(),k,-.18,.2)
    for k,d in(('hook1',6),('set1',7),('raft',4.4),('food',4.2),('swim',3.5),('ship',3.4),('out',2.8),('hk',5.6),('shark',3.6),('blue',4.2),('save',5.3),('crew',2),('king',5.5),('vote1',9)):F(sea(d),k,0,.28)
    F(horn(),'set1',.3,.45);F(sea(1.6,900,5000),'sink',0,.4);F(riser(1.5),'sink',.05,.4);F(boom(),'sink',1.55,1.7);F(flt(nz(1.4),'band',[100,2500])*np.exp(-tt(1.4)*2),'sink',1.55,1.2);F(sea(2.8,50,700),'sink',2.75,.9)
    F(horn(2.0),'ship',.1,.2);F(prp(2.0),'plane',0,.3);F(sea(2.6,200,6000),'plane',1.55,1.0);F(boom(),'plane',2.2,.8);F(shim(),'hk',1.3,.3);F(sea(.5,900,6000),'hk',4.0,.8);F(sea(1.8,900,7000),'rain',0,.7)
    for x in(1.6,2.6):F(thud(),'shark',x,.9);F(sea(.4,600,5000),'shark',x,.6)
    for k,x in(('blue',2.4),('blue',3.2),('save',.4),('save',1.9),('king',2.4)):F(gull(),k,x,.07)
    F(shim(),'save',3.0,.3);F(shim(),'king',.3,.25)
if e=='e13':
    def prp(d,f0=88,sw=0):
        y=tt(d);return np.tanh(1.8*np.sin(2*np.pi*(f0*y-sw*y*y))+np.sin(2*np.pi*(f0*1.5*y-1.3*sw*y*y))+.5*np.sin(2*np.pi*(f0*.5*y)))*np.sin(np.pi*y/d)**1.2
    wind=lambda d,lo=200,hi=900:flt(nz(d),'band',[lo,hi])*(.6+.4*np.sin(2*np.pi*.3*tt(d)))*np.minimum(1,np.minimum(tt(d)/.4,(d-tt(d))/.5))
    def thud():
        y=tt(.3);return np.sin(2*np.pi*(120*y-120*y*y))*np.exp(-y*16)
    def crk():
        return flt(nz(.12),'band',[2500,9000])*np.exp(-tt(.12)*30)
    doc(0,st('set1',-.1),[F_m,Cm_],92,1.25,.4,1.3);doc(st('set1'),st('lift',-.1),[Am,F_m],76,1.1,.35,.9);doc(st('lift'),st('fence',-.1),[Dm,Am],100,1.15,.7,.8);doc(st('fence'),st('gum',-.1),[F_m,Cm_],80,1.1,.2,1.2);doc(st('gum'),st('prom',-.1),[Am,F_m],72,1.15,.1,1.2);doc(st('prom'),st('drop',-.1),[F_m,Cm_,Gm_],88,1.2,.35,1.3);doc(st('drop'),st('trbl',-.1),[F_m,Cm_,Gm_,Cm_],96,1.4,.5,1.5);doc(st('trbl'),st('gen',-.1),[Am,Dm],88,1.1,.6,.6);doc(st('gen'),st('end',-.1),[F_m,Cm_,Gm_,Cm_],96,1.35,.5,1.4);doc(st('end'),st('vote1',-.1),[F_m,Cm_,Gm_,Cm_],80,1.35,.25,1.4);doc(st('vote1'),T['dur'],[Am,F_m],100,1,.7,.8)
    for k in('hook1','set1','food','lift','fence','ask','gum','prom','chute','drop','trbl','gen','big','end','name','vote1','follow'):F(who(),k,-.18,.18)
    F(prp(2.6),'hook1',0,.28);F(wind(5.5),'set1',0,.3);F(wind(3),'food',0,.25);F(prp(3.6,92),'lift',-.1,.4);F(prp(2.4),'drop',0,.45);F(prp(2.6,96,4),'drop',2.0,.35);F(prp(2.8),'big',3.0,.25);F(prp(3,46),'end',0,.22)
    for x in(.1,.5,2.6,2.9):F(crk(),'gum',x,.5)
    for x in(.3,1.0,1.7):F(crk(),'chute',x,.4)
    F(shim(),'drop',2.5,.35);F(shim(),'hook1',2.0,.25);F(shim(),'big',3.2,.3);F(shim(),'name',.2,.25);F(thud(),'trbl',1.8,1.0);F(thud(),'set1',1.8,.8)
if e=='e14':
    hum=lambda d:(np.sin(2*np.pi*58*tt(d))+.5*np.sin(2*np.pi*116*tt(d))+.3*flt(nz(d),'band',[200,900]))*np.minimum(1,np.minimum(tt(d)/.3,(d-tt(d))/.4))
    rmb=lambda d,lo=30,hi=420:flt(nz(d),'band',[lo,hi])*np.minimum(1,np.minimum(tt(d)/.25,(d-tt(d))/.5))
    def stat(d):
        return flt(nz(d),'band',[900,3800])*np.minimum(1,np.minimum(tt(d)/.03,(d-tt(d))/.05))
    def qb(f=2525,d=.24):
        y=tt(d);return np.sin(2*np.pi*f*y)*np.minimum(1,np.minimum(y/.01,(d-y)/.01))
    doc(0,st('set1',-.1),[Am,F_m],84,1.2,.4,1.2);doc(st('set1'),st('odds',-.1),[F_m,Cm_],88,1.1,.4,.9);doc(st('odds'),st('go',-.1),[Am,Dm],66,1.1,.1,1.0);doc(st('go'),st('dark',-.1),[F_m,Cm_,Gm_],104,1.3,.9,1.0);doc(st('dark'),st('wait',-.1),[Am,Dm],96,1.1,.8,.4);doc(st('wait'),st('rise',-.1),[F_m,Cm_],84,1.1,.3,1.2);doc(st('rise'),st('tv',-.1),[F_m,Cm_,Gm_,Cm_],76,1.4,.15,1.6);doc(st('tv'),st('home',-.1),[F_m,Cm_],80,1.15,.2,1.3);doc(st('home'),st('sil',-.1),[Am,Dm],100,1.15,.9,.4);doc(st('sil'),st('santa',-.1),[Am],56,.7,0,.3);doc(st('santa'),st('vote1',-.1),[F_m,Cm_,Gm_,Cm_],88,1.4,.35,1.6);doc(st('vote1'),T['dur'],[Am,F_m],100,1,.7,.8)
    for k in('hook1','set1','plan','odds','go','dark','burn','wait','rise','tv','home','sil','santa','end','vote1','follow'):F(who(),k,-.18,.18)
    F(rmb(4.4),'go',.2,1.3);F(boom(),'go',.3,1.0)
    for k,x,d in(('hook1',2.6,3),('dark',2.3,2),('burn',0,2.3),('tv',0,2.3),('home',2.4,4),('santa',0,3.6)):F(hum(d),k,x,.09)
    F(stat(1.0),'dark',1.9,.35);F(rmb(3.0,40,300),'burn',2.35,.9);F(boom(),'burn',2.35,.7)
    F(qb(),'wait',2.6,.12);F(stat(.35),'wait',2.8,.25);F(shim(),'rise',2.6,.3);F(shim(),'rise',4.2,.4)
    for x in(.1,2.2):F(qb(),'sil',x,.13);F(stat(.9),'sil',x+.9,.22)
    F(qb(2475),'santa',0,.12);F(stat(.3),'santa',.2,.2);F(shim(),'santa',3.6,.4)
if e=='e15':
    wind=lambda d,lo=200,hi=1100:flt(nz(d),'band',[lo,hi])*(.55+.45*np.sin(2*np.pi*.35*tt(d)))*np.minimum(1,np.minimum(tt(d)/.4,(d-tt(d))/.5))
    wat=lambda d:flt(nz(d),'band',[150,1500])*(.5+.5*np.sin(2*np.pi*.42*tt(d)))**1.5*np.minimum(1,np.minimum(tt(d)/.3,(d-tt(d))/.4))
    def drum(f=95):
        y=tt(.35);return (np.sin(2*np.pi*(f*y-60*y*y))*np.exp(-y*13)+.35*flt(nz(.35),'band',[900,5000])*np.exp(-y*30))
    def crn(d=.35):
        return flt(nz(d),'band',[600,3500])*np.exp(-tt(d)*14)
    doc(0,st('set1',-.1),[Am,F_m],92,1.25,.6,1.1);doc(st('set1'),st('plan',-.1),[Am,Dm],66,1.05,.05,1.0);doc(st('plan'),st('cross',-.1),[F_m,Am],88,1.1,.5,.8);doc(st('cross'),st('go',-.1),[Am,Dm],104,1.2,.9,.6);doc(st('go'),st('note',-.1),[F_m,Am],84,1.1,.5,.9);doc(st('note'),st('att',-.1),[Dm,Am],70,1.0,.2,.8);doc(st('att'),st('win',-.1),[Am,F_m],124,1.3,1.2,.7);doc(st('win'),st('myth',-.1),[F_m,Cm_,Gm_],96,1.3,.6,1.3);doc(st('myth'),st('end',-.1),[Am,F_m],84,1.05,.4,.8);doc(st('end'),st('vote1',-.1),[F_m,Cm_,Gm_,Cm_],84,1.4,.35,1.6);doc(st('vote1'),T['dur'],[Am,F_m],100,1,.8,.7)
    for k in('hook1','set1','quit','plan','word','cross','late','go','march','note','att','win','myth','end','vote1','follow'):F(who(),k,-.18,.18)
    for k,x,d,g in(('hook1',0,5.6,.4),('set1',0,5,.3),('cross',0,6,.5),('late',0,5,.45),('go',0,3,.35),('march',0,5,.45),('att',0,5,.3),('myth',3.7,1.6,.5),('vote1',0,7,.22)):F(wind(d),k,x,g)
    for k,d in(('hook1',5.6),('cross',5.8),('late',4.6)):F(wat(d),k,0,.35)
    for x in(2.6,3.3,4.0):F(crn(),'cross',x,.5)
    for i in range(9):F(crn(.2),'march',.1+i*.43,.3)
    for i in range(12):F(drum(110 if i%4 else 80),'att',i*.24,.7)
    F(boom(),'att',2.2,1.5);F(boom(),'att',2.95,1.5);F(shim(),'win',2.9,.3);F(boom(),'myth',3.0,.8);F(shim(),'end',.2,.3)
for k in('voteA','voteB'):F(pop(520 if k=='voteA' else 680),k,.05,.55)
F(shim(),'follow',.0,.25);add(fx,bells(1.8),st('follow'),.12)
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
