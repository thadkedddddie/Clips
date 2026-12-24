import soundfile as sf, numpy as np, json, sys, importlib, os
from scipy.signal import resample
from kokoro_onnx import Kokoro
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin"); SR=24000
N=("am_adam",1.12);B=("am_fenrir",1.12);K=("af_sky",1.0,1.22);D=("am_onyx",1.02);G=("bm_george",1.05)
R=("am_adam",1.08)
EP={'e8':[
("hook1",R,"In 1983, a computer said nuclear missiles were coming.",.05),
("hook2",R,"One man had minutes to decide if it was real.",.45),
("set1",R,"It's just after midnight. Stanislav Petrov is on duty in a secret Soviet bunker near Moscow.",.25),
("job",R,"His job is to watch for American missiles, and report them.",.4),
("alarm",R,"Then the siren goes off. The screen turns red. It says, launch.",.45),
("more",R,"Then another one. And another. Now it says five missiles are on the way.",.35),
("stakes",R,"If he reports an attack, his side could fire back. That could mean nuclear war.",.35),
("time",R,"And if they're real, they hit in about 20 minutes.",.45),
("think",R,"But something feels wrong. Why would America start a war with only five missiles? And this system is brand new.",.4),
("call",R,"So he makes his choice. He says it's a false alarm.",.4),
("doubt",R,"But he doesn't know if he's right.",.4),
("wait",R,"All he can do is wait. 23 minutes.",1.2),
("none",R,"And nothing hits.",.6),
("sun",R,"It was sunlight, bouncing off the tops of clouds. The satellite thought it was missiles.",.35),
("log",R,"He didn't get a big reward. He got in trouble for not filling out his logbook.",.35),
("end",R,"The world didn't find out for years. Now people call him the man who saved the world.",.5),
("vote1",R,"The screen says five missiles. What do you do?",.12),
("voteA",R,"A, report the attack.",.12),("voteB",R,"Or B, call it a false alarm. Comment A or B.",.3),
("follow",R,"Follow for daily history stories.",1.0)]}
say={"1983":"nineteen eighty three","Stanislav":"Stahniss lahv","Petrov":"Pettroff","23":"twenty three","1826":"eighteen twenty six","268":"two hundred sixty eight","1914":"nineteen fourteen","1955":"nineteen fifty five","Shoup":"Shoop","U.S.":"U S"}
_used={l[1][0] for e in EP for l in EP[e]}
if "am_michael" in _used: raise SystemExit("STOP: Michael (am_michael) is banned. Rook = am_adam, party videos = bm_george.")
for e in EP:
    os.makedirs(e,exist_ok=True);t=.05;out=[np.zeros(int(.05*SR),np.float32)];T=[]
    for i,v,x,g in EP[e]:
        s=x
        for a,b in say.items(): s=s.replace(a,b)
        a,_=k.create(s,voice=v[0],speed=v[1],lang="en-gb" if v[0][0]=='b' else "en-us")
        if len(v)>2:a=resample(a,int(len(a)/v[2]))
        nz=np.where(np.abs(a)>.01)[0];a=a[max(0,nz[0]-400):nz[-1]+1200];a=a/np.abs(a).max()*.85
        d=len(a)/SR;T.append(dict(id=i,text=x,start=round(t,3),end=round(t+d,3),next=round(t+d+g,3)))
        out+=[a.astype(np.float32),np.zeros(int(g*SR),np.float32)];t+=d+g
    w=np.concatenate(out)
    if len(w)/SR<61: raise SystemExit(f"STOP: {e} is only {len(w)/SR:.1f}s. Must be at least 61s: add to the script.")
    sf.write(f"{e}/vo.wav",w,SR)
    env=[float(np.sqrt((w[int(f/30*SR):int((f+1)/30*SR)]**2).mean())) if int(f/30*SR)<len(w) else 0 for f in range(int(len(w)/SR*30)+1)]
    json.dump(dict(lines=T,env=[round(q,3) for q in env],dur=len(w)/SR),open(f"{e}/timing.json","w"))
    print(e,round(len(w)/SR,1),{l['id']:(l['start'],l['end']) for l in T})
