import soundfile as sf, numpy as np, json, sys, importlib, os
from scipy.signal import resample
from kokoro_onnx import Kokoro
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin"); SR=24000
N=("am_adam",1.12);B=("am_fenrir",1.12);K=("af_sky",1.0,1.22);D=("am_onyx",1.02);G=("bm_george",1.05)
EP={'e5':[
("hook1",N,"Pirates kidnapped Julius Caesar,",.03),
("hook2",N,"and he got mad they didn't ask for enough money.",.4),
("set1",N,"This is how the ancient writers tell it. It's about 75 B.C. You're a pirate, and you just grabbed a rich Roman guy off a ship.",.25),
("ask",N,"You tell him, your ransom is twenty talents of silver.",.3),
("laugh",N,"He laughs in your face.",.5),
("fifty",N,"He says you clearly have no idea who you caught. Then he tells you to ask for fifty.",.3),
("ton",N,"That's over a ton of silver.",.35),
("wait",N,"His friends go get the money. And for 38 days, this guy acts like he's your boss.",.3),
("nap",N,"When he wants to sleep, he sends a guy to tell you to shut up.",.35),
("poem1",N,"He makes you listen to his poems.",.15),
("poem2",N,"And if you don't like them, he calls you a barbarian.",.3),
("game",N,"He plays games with you. He works out with you. Honestly? You kinda like him.",.3),
("joke",N,"He even jokes that one day, he'll have you all hanged. Everybody laughs.",.4),
("paid",N,"Then the money shows up, and you let him go. Easiest money ever.",.35),
("back",N,"But Caesar goes to the nearest port, gets some ships, and comes right back.",.3),
("caught",N,"And you're still sitting there, at the same island.",.4),
("end1",N,"He takes his silver back. He takes your stuff too. And it turns out,",.12),
("end2",N,"he wasn't joking.",.5),
("end3",N,"Years later, he was running all of Rome.",.35),
("vote1",N,"So your prisoner says he's worth more. What do you do?",.1),
("voteA",N,"A, ask for fifty.",.1),("voteB",N,"Or B, let this guy go. Comment A or B.",.3),
("follow",N,"Follow for daily history stories.",1.0)]}
say={"75 B.C.":"seventy five B C","38":"thirty eight","1826":"eighteen twenty six","268":"two hundred sixty eight","1914":"nineteen fourteen","1955":"nineteen fifty five","Shoup":"Shoop","U.S.":"U S"}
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
