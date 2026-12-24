import soundfile as sf, numpy as np, json, sys, importlib, os
from scipy.signal import resample
from kokoro_onnx import Kokoro
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin"); SR=24000
N=("am_adam",1.12);B=("am_fenrir",1.12);K=("af_sky",1.0,1.22);D=("am_onyx",1.02);G=("bm_george",1.05)
R=("am_adam",1.08)
EP={'e9':[
("hook1",R,"In 1925, a whole town was in danger. The only way to save it was dogs.",.35),
("set1",R,"Nome, Alaska, in the middle of winter. Kids are catching a deadly disease, and the medicine is 674 miles away.",.35),
("plane",R,"Planes can't fly in this. Ships can't get through the ice.",.3),
("relay",R,"So 20 drivers, and about 150 sled dogs, pass it from team to team.",.35),
("togo",R,"A 12 year old dog named Togo leads his team across a frozen sea. Hours later, that ice breaks apart.",.45),
("kaas",R,"Then it's Gunnar Kaasen's turn. His lead dog is Balto.",.35),
("bliz",R,"The blizzard gets so bad, he can't see his own dogs. Balto has to find the way.",.4),
("flip",R,"Then a huge gust flips the sled.",.35),
("lost",R,"The medicine is gone. It's somewhere in the snow.",.4),
("dig",R,"He pulls off his gloves, and digs for it in the dark.",.7),
("found",R,"He finds it.",.5),
("rest",R,"At the last stop, the next driver is asleep. So they keep going.",.35),
("nome",R,"At 5:30 in the morning, they make it to Nome. The whole trip took less than six days.",.4),
("saved",R,"The outbreak was brought under control.",.35),
("end",R,"Balto got a statue in New York. But Togo went the farthest, more than 260 miles.",.5),
("vote1",R,"You can't see the trail, and the storm is getting worse. What do you do?",.12),
("voteA",R,"A, stop and wait.",.12),("voteB",R,"Or B, trust the dogs and go. Comment A or B.",.3),
("follow",R,"Follow for daily history stories.",1.0)]}
say={"1925":"nineteen twenty five","674":"six hundred seventy four","150":"one hundred fifty","260":"two hundred sixty","5:30":"five thirty","Nome":"Nohm","Kaasen's":"Kahssen's","1826":"eighteen twenty six","268":"two hundred sixty eight","1914":"nineteen fourteen","1955":"nineteen fifty five","Shoup":"Shoop","U.S.":"U S"}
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
