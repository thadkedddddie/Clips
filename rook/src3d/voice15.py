import soundfile as sf, numpy as np, json, sys, importlib, os
from scipy.signal import resample
from kokoro_onnx import Kokoro
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin"); SR=24000
N=("am_adam",1.12);B=("am_fenrir",1.12);K=("af_sky",1.0,1.22);D=("am_onyx",1.02);G=("bm_george",1.05)
R=("am_adam",1.06)
EP={'e15':[
("hook1",R,"On Christmas night, 1776, George Washington bet the whole American Revolution on one boat ride.",.45),
("set1",R,"His army keeps losing. It's freezing, and some of his men don't even have shoes.",.35),
("quit",R,"And in less than a week, a lot of them are free to go home.",.4),
("plan",R,"But across the river, 1,500 enemy soldiers are staying in a town called Trenton. So he picks a night nobody would expect.",.4),
("word",R,"The password is, victory or death.",.55),
("cross",R,"About 2,400 men get in the boats. The river is full of ice. Then a snowstorm hits.",.45),
("late",R,"It takes all night. They're hours behind, and two other groups can't even get across.",.4),
("go",R,"Washington could turn around. He keeps going.",.45),
("march",R,"They march about nine miles through the snow. Two men freeze to death on the way.",.5),
("note",R,"Meanwhile, the enemy commander gets a note warning him. The story goes, he never read it.",.45),
("att",R,"Around 8 in the morning, the Americans hit the town from two sides.",.9),
("win",R,"It's over fast. They capture around 900 men, and only a handful of Americans are hurt.",.45),
("myth",R,"People say the enemy was drunk from Christmas. That's a myth. The storm hid the attack.",.45),
("end",R,"It was the win they needed. And a lot of those men stayed.",.6),
("vote1",R,"It's Christmas night, and your army is freezing. What do you do?",.12),
("voteA",R,"A, cross the river now.",.12),("voteB",R,"Or B, wait for spring. Comment A or B.",.3),
("follow",R,"Follow for daily history stories.",1.0)]}
say={"1776":"seventeen seventy six","1,500":"fifteen hundred","2,400":"twenty four hundred","900":"nine hundred","1968":"nineteen sixty eight","50-50":"fifty fifty","21st":"twenty first","Lovell":"Luvvle","1942":"nineteen forty two","1943":"nineteen forty three","133":"a hundred and thirty three","750":"seven hundred and fifty","Poon Lim":"Poon Lim","World War 2":"World War Two","1826":"eighteen twenty six","268":"two hundred sixty eight","1914":"nineteen fourteen","1955":"nineteen fifty five","Shoup":"Shoop","U.S.":"U S"}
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
