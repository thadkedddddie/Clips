import soundfile as sf, numpy as np, json, sys, importlib, os
from scipy.signal import resample
from kokoro_onnx import Kokoro
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin"); SR=24000
N=("am_adam",1.12);B=("am_fenrir",1.12);K=("af_sky",1.0,1.22);D=("am_onyx",1.02);G=("bm_george",1.05)
R=("am_adam",1.06)
EP={'e13':[
("hook1",R,"This pilot broke the rules, so hungry kids could have candy.",.45),
("set1",R,"Berlin, 1948. The Soviets have blocked every road and train into the west side of the city.",.35),
("food",R,"About two million people are cut off from food and coal.",.4),
("lift",R,"So American and British planes start flying it in, day and night.",.4),
("fence",R,"Gail Halvorsen is one of the pilots. At the airport fence, he meets about 30 kids.",.35),
("ask",R,"They're hungry. But not one of them asks for candy.",.4),
("gum",R,"All he has is two sticks of gum. So he breaks them up. The kids who don't get any just smell the wrapper.",.45),
("prom",R,"So he makes a promise. He'll drop candy from his plane. They'll know it's him, because he'll wiggle his wings.",.35),
("chute",R,"Back at base, he ties candy to tiny parachutes, made from handkerchiefs.",.4),
("drop",R,"Then he flies in, wiggles his wings, and lets them go.",1.3),
("trbl",R,"But he never asked permission. A newspaper prints the story, and his colonel is mad.",.4),
("gen",R,"Then the general finds out. And he says, keep going.",.45),
("big",R,"Other pilots join in. People across America send candy. They end up dropping about 23 tons of it.",.5),
("end",R,"In May 1949, the Soviets gave up, and opened the roads.",.45),
("name",R,"The kids called him Uncle Wiggly Wings.",.6),
("vote1",R,"You have candy for two kids, but 30 are waiting. What do you do?",.12),
("voteA",R,"A, split it into tiny pieces.",.12),("voteB",R,"Or B, come back with enough for everyone. Comment A or B.",.3),
("follow",R,"Follow for daily history stories.",1.0)]}
say={"1948":"nineteen forty eight","1949":"nineteen forty nine","Halvorsen":"Hall-vor-sen","1826":"eighteen twenty six","268":"two hundred sixty eight","1914":"nineteen fourteen","1955":"nineteen fifty five","Shoup":"Shoop","U.S.":"U S"}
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
