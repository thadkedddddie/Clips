import soundfile as sf, numpy as np, json, sys, importlib, os
from scipy.signal import resample
from kokoro_onnx import Kokoro
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin"); SR=24000
N=("am_adam",1.12);B=("am_fenrir",1.12);K=("af_sky",1.0,1.22);D=("am_onyx",1.02);G=("bm_george",1.05)
R=("am_adam",1.14)
EP={'e12':[
("hook1",R,"This man was lost at sea, all alone, on a wooden raft, for 133 days.",.45),
("set1",R,"November 1942, World War 2. Poon Lim is a 24 year old steward on a British cargo ship.",.35),
("sink",R,"A German submarine hits it with two torpedoes. The ship is gone in about two minutes.",.5),
("raft",R,"After about two hours in the water, he finds a raft. It's 8 feet wide.",.35),
("food",R,"It has crackers, chocolate, and water. Enough for maybe 50 days.",.35),
("swim",R,"And he can barely swim. So he ties himself to the raft.",.4),
("ship",R,"Ships go by. He screams for help. Nobody stops.",.4),
("plane",R,"A Navy plane spots him. Then a storm hits, and he's lost again.",.45),
("out",R,"Around day 55, the food runs out.",.45),
("hk",R,"So he turns the spring from his flashlight into a fish hook, and pulls a rope apart for fishing line.",.35),
("rain",R,"He catches rain to drink.",.35),
("shark",R,"He even catches a shark, and fights it off with a water jug.",.45),
("blue",R,"Then one day, the water isn't deep blue anymore. He's close to land.",.45),
("save",R,"April 5th, 1943. Three fishermen from Brazil find him. Alive.",.5),
("map",R,"He had drifted about 750 miles.",.4),
("crew",R,"Everyone else on his ship died.",.6),
("king",R,"The King gave him a medal. And 133 days is still the record for one person on a raft.",.5),
("vote1",R,"You're alone on a raft with one flare left, and you see a ship far away. What do you do?",.12),
("voteA",R,"A, fire it now.",.12),("voteB",R,"Or B, save it for a closer ship. Comment A or B.",.3),
("follow",R,"Follow for daily history stories.",1.0)]}
say={"1942":"nineteen forty two","1943":"nineteen forty three","133":"a hundred and thirty three","750":"seven hundred and fifty","Poon Lim":"Poon Lim","World War 2":"World War Two","1826":"eighteen twenty six","268":"two hundred sixty eight","1914":"nineteen fourteen","1955":"nineteen fifty five","Shoup":"Shoop","U.S.":"U S"}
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
