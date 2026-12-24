import soundfile as sf, numpy as np, json, sys, importlib, os
from scipy.signal import resample
from kokoro_onnx import Kokoro
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin"); SR=24000
N=("am_adam",1.12);B=("am_fenrir",1.12);K=("af_sky",1.0,1.22);D=("am_onyx",1.02);G=("bm_george",1.05)
R=("am_adam",1.06)
EP={'e14':[
("hook1",R,"On Christmas Eve, 1968, three men flew behind the Moon, with one engine, and no way to call home.",.45),
("set1",R,"NASA's Moon rocket had only flown twice. The second time went badly, and nobody had ever ridden it.",.35),
("plan",R,"But they wanted to beat the Soviets. So they sent Frank Borman, Jim Lovell, and Bill Anders all the way to the Moon.",.4),
("odds",R,"Borman's wife asked a NASA boss what their chances were. He told her, 50-50.",.5),
("go",R,"December 21st. They launch. It takes three days to get there.",.45),
("dark",R,"On Christmas Eve, they slip behind the Moon, and the radio goes dead.",.4),
("burn",R,"They have to fire the engine on their own. If it burns too long, they could crash into the Moon.",.5),
("wait",R,"On Earth, everybody waits. Then, right on time, a voice. They made it.",.45),
("rise",R,"They're the first people to ever circle the Moon. And then, they see this.",2.2),
("tv",R,"That night, they talk to the world on live TV. About one in four people on Earth hear it.",.45),
("home",R,"But now they have to get home. Same engine. Behind the Moon again. If it doesn't start, they're never coming back.",.45),
("sil",R,"Mission control calls them. Nothing. They call again.",.9),
("santa",R,"Then Jim Lovell's voice comes on. Please be informed, there is a Santa Claus.",.6),
("end",R,"It was Christmas morning. And they were coming home.",.6),
("vote1",R,"NASA offers you a seat to the Moon. But it's 50-50 that you make it back.",.12),
("voteA",R,"A, you're going.",.12),("voteB",R,"Or B, no way. Comment A or B.",.3),
("follow",R,"Follow for daily history stories.",1.0)]}
say={"1968":"nineteen sixty eight","50-50":"fifty fifty","21st":"twenty first","Lovell":"Luvvle","1942":"nineteen forty two","1943":"nineteen forty three","133":"a hundred and thirty three","750":"seven hundred and fifty","Poon Lim":"Poon Lim","World War 2":"World War Two","1826":"eighteen twenty six","268":"two hundred sixty eight","1914":"nineteen fourteen","1955":"nineteen fifty five","Shoup":"Shoop","U.S.":"U S"}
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
