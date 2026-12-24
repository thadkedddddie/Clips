import soundfile as sf, numpy as np, json, sys, importlib, os
from scipy.signal import resample
from kokoro_onnx import Kokoro
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin"); SR=24000
N=("am_adam",1.12);B=("am_fenrir",1.12);K=("af_sky",1.0,1.22);D=("am_onyx",1.02);G=("bm_george",1.05)
EP={'e4':[
("hook1",N,"America and Britain almost went to war,",.03),
("hook2",N,"over one pig.",.4),
("set1",N,"This really happened. It's 1859. You're a farmer on a tiny island, and both countries say it's theirs.",.25),
("pig1",N,"One morning, there's a big pig in your garden, eating your potatoes. Again.",.3),
("shot1",N,"So you grab your rifle.",.9),
("own",N,"Yeah. That pig belonged to the British.",.35),
("pay",N,"You offer to pay for it. But the guy wants a hundred dollars. For a pig!",.3),
("arr",N,"You say no way. So the British threaten to arrest you.",.3),
("us",N,"America sends in the army.",.15),
("gb",N,"Britain sends warships.",.25),
("both1",N,"Then both sides keep calling for backup. By the end of August, it's 461 Americans with cannons,",.12),
("both2",N,"against five warships, and over two thousand men.",.35),
("adm1",N,"The governor wants the Americans kicked off the island. But the British admiral shows up, and says,",.12),
("adm2",N,"he's not starting a war, over a squabble about a pig.",.4),
("share",N,"So they split the island. For twelve years. And they actually become friends.",.2),
("race",N,"They celebrate holidays together. They even have sack races.",.3),
("kais",N,"Finally, the German emperor gets to pick who keeps it. He picks America.",.35),
("end",N,"Total casualties? One pig.",.6),
("vote1",N,"So the guy wants a hundred bucks for his pig. What do you do?",.1),
("voteA",N,"A, pay him.",.1),("voteB",N,"Or B, no way. Comment A or B.",.3),
("follow",N,"Follow for daily history stories.",1.0)]}
say={"1859":"eighteen fifty nine","461":"four hundred sixty one","1826":"eighteen twenty six","268":"two hundred sixty eight","1914":"nineteen fourteen","1955":"nineteen fifty five","Shoup":"Shoop","U.S.":"U S"}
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
