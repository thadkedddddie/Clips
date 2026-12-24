import soundfile as sf, numpy as np, json, sys, importlib, os
from scipy.signal import resample
from kokoro_onnx import Kokoro
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin"); SR=24000
N=("am_michael",1.12);B=("am_fenrir",1.12);K=("af_sky",1.0,1.22);D=("am_onyx",1.02);G=("bm_george",1.05)
EP={'e6':[
("hook1",N,"In World War Two, a bear joined the army,",.03),
("hook2",N,"and he got promoted.",.4),
("set1",N,"This really happened. It's 1942. You're a Polish soldier in Iran, and a kid shows you an orphan baby bear.",.25),
("milk",N,"So you adopt him, and feed him milk out of an old vodka bottle.",.3),
("name",N,"You name him Wojtek. It basically means, happy warrior.",.3),
("grow",N,"Small problem. He doesn't stay small.",.45),
("hab",N,"He wrestles the guys. He rides in the truck. He learns how to salute.",.25),
("shower",N,"He even figures out the showers, and uses up all the water.",.3),
("thief1",N,"One day, a thief sneaks into camp.",.15),
("thief2",N,"And finds a bear.",.3),
("thief3",N,"He screams so loud, he gets himself caught.",.35),
("ship",N,"Then your unit ships out to Italy. And the boat has one rule. No pets.",.35),
("enl1",N,"So you sign the bear up.",.2),
("enl2",N,"Private Wojtek. He gets a rank, a number, and his own pay book.",.35),
("bat1",N,"At the Battle of Monte Cassino, he sees you carrying heavy boxes of ammo.",.2),
("bat2",N,"And witnesses say, he stood up, and started carrying them too.",.35),
("promo",N,"They made him a corporal. And your unit changed its badge, to a bear, holding a shell.",.35),
("end1",N,"After the war, he retired to the Edinburgh Zoo.",.15),
("end2",N,"And his old army buddies kept coming to visit.",.5),
("vote1",N,"So the boat says no pets. What do you do?",.1),
("voteA",N,"A, make him a soldier.",.1),("voteB",N,"Or B, sneak him on in a truck. Comment A or B.",.3),
("follow",N,"Follow for daily history stories.",1.0)]}
say={"1942":"nineteen forty two","Wojtek":"Voytek","Cassino":"Casseeno","1826":"eighteen twenty six","268":"two hundred sixty eight","1914":"nineteen fourteen","1955":"nineteen fifty five","Shoup":"Shoop","U.S.":"U S"}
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
    w=np.concatenate(out);sf.write(f"{e}/vo.wav",w,SR)
    env=[float(np.sqrt((w[int(f/30*SR):int((f+1)/30*SR)]**2).mean())) if int(f/30*SR)<len(w) else 0 for f in range(int(len(w)/SR*30)+1)]
    json.dump(dict(lines=T,env=[round(q,3) for q in env],dur=len(w)/SR),open(f"{e}/timing.json","w"))
    print(e,round(len(w)/SR,1),{l['id']:(l['start'],l['end']) for l in T})
