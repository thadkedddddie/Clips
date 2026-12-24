import soundfile as sf, numpy as np, json, sys, importlib, os
from scipy.signal import resample
from kokoro_onnx import Kokoro
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin"); SR=24000
N=("am_adam",1.12);B=("am_fenrir",1.12);K=("af_sky",1.0,1.22);D=("am_onyx",1.02);G=("bm_george",1.05)
R=("am_adam",1.06)
EP={'e7':[
("hook1",R,"In 1917, a man found out a ship was about to explode,",.05),
("hook2",R,"and he went back to his desk.",.5),
("set1",R,"December 6th, 1917. Halifax, Canada. Vincent Coleman is a train dispatcher, right by the harbor.",.3),
("coll",R,"That morning, two ships collide. One of them, the Mont Blanc, is packed with explosives for the war.",.3),
("fire",R,"It catches fire, and drifts toward the docks.",.3),
("crowd",R,"People stop to watch. Most of them have no idea what's on board.",.35),
("warn",R,"A sailor runs in and warns the train station. Get out. It's going to blow.",.3),
("leave",R,"Coleman starts to leave.",.45),
("train",R,"But then he thinks of the morning train. There are about 300 people on it, and it's almost here.",.4),
("back",R,"So he goes back, and taps out a warning.",.35),
("msg1",R,"Hold up the train. Ammunition ship afire in harbor, making for Pier 6, and will explode.",.45),
("msg2",R,"Guess this will be my last message. Good-bye, boys.",.7),
("blast",R,"At 9:04, the ship explodes.",1.1),
("big",R,"It was the largest man-made explosion the world had ever seen. Nearly 1,800 people were killed. Vincent Coleman was one of them.",.45),
("surv",R,"The people on that train lived. Historians still debate if his message stopped it, or if it was just running late.",.35),
("heard",R,"But every station up the line heard him.",.45),
("tree",R,"Boston rushed to send help. And every Christmas, Nova Scotia still sends Boston a giant tree, to say thank you.",.5),
("vote1",R,"The ship is about to blow. The train is coming. What do you do?",.12),
("voteA",R,"A, run.",.12),("voteB",R,"Or B, go back and warn them. Comment A or B.",.3),
("follow",R,"Follow for daily history stories.",1.0)]}
say={"1917":"nineteen seventeen","9:04":"nine oh four","1,800":"eighteen hundred","Mont Blanc":"Mon Blahn","1826":"eighteen twenty six","268":"two hundred sixty eight","1914":"nineteen fourteen","1955":"nineteen fifty five","Shoup":"Shoop","U.S.":"U S"}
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
