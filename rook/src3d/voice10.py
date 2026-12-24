import soundfile as sf, numpy as np, json, sys, importlib, os
from scipy.signal import resample
from kokoro_onnx import Kokoro
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin"); SR=24000
N=("am_adam",1.12);B=("am_fenrir",1.12);K=("af_sky",1.0,1.22);D=("am_onyx",1.02);G=("bm_george",1.05)
R=("am_adam",1.08)
EP={'e10':[
("hook1",R,"This man was trapped at the bottom of the ocean for 60 hours.",.25),
("hook2",R,"And he lived.",.45),
("set1",R,"May, 2013. Harrison Okene is a cook on a tugboat, off the coast of Nigeria. There are 12 people on board.",.35),
("wave",R,"Before sunrise, a huge wave hits. The boat flips, and sinks.",.45),
("sink",R,"It lands upside down on the sea floor. 100 feet down.",.35),
("pocket",R,"Harrison feels his way through the dark, until he finds a room with air trapped at the top.",.3),
("air",R,"About four feet of it. That's all he has.",.4),
("live",R,"The water is freezing. He floats on a mattress, with one bottle of soda.",.35),
("dark",R,"Then his flashlights die. Now it's completely black.",.5),
("wait",R,"One day. Two days. The air is running out.",.5),
("divers",R,"Then he hears hammering. Divers are inside the ship. But they aren't looking for survivors.",.35),
("hand",R,"So he swims into the dark, and reaches out. The diver sees a hand. And the hand grabs him.",.6),
("alive",R,"He's alive.",.7),
("deco",R,"He spends about two more days in a pressure chamber, because coming up too fast could kill him.",.35),
("crew",R,"The other 11 people on that boat never made it home.",.6),
("end",R,"Harrison swore he'd never go back in the ocean. Two years later, he became a diver.",.5),
("vote1",R,"It's pitch black, and your air is running out. What do you do?",.12),
("voteA",R,"A, stay with the air.",.12),("voteB",R,"Or B, swim into the dark. Comment A or B.",.3),
("follow",R,"Follow for daily history stories.",1.0)]}
say={"2013":"twenty thirteen","Okene":"Oh-kennay","1826":"eighteen twenty six","268":"two hundred sixty eight","1914":"nineteen fourteen","1955":"nineteen fifty five","Shoup":"Shoop","U.S.":"U S"}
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
