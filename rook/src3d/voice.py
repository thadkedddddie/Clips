import soundfile as sf, numpy as np, json, sys, importlib, os
from scipy.signal import resample
from kokoro_onnx import Kokoro
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin"); SR=24000
N=("am_adam",1.12);B=("am_fenrir",1.12);K=("af_sky",1.0,1.22);D=("am_onyx",1.02);G=("bm_george",1.05)
EP={'e1':[
("hook1",N,"Seventy army cadets started a riot,",.03),
("hook2",N,"over eggnog.",.35),
("set1",N,"This really happened. Christmas Eve, 1826. You're a cadet at West Point, and the boss just banned alcohol.",.15),
("set2",N,"So this year, the famous Christmas eggnog, is basically milk.",.3),
("boat",N,"Not on your watch. Three cadets take a boat across the river, at night, and smuggle back gallons of whiskey.",.2),
("party",N,"By four a.m., the barracks is going insane.",.35),
("cap0",N,"Then Captain Hitchcock walks in.",.3),
("hide1",N,"Guys dive behind mattresses. One cadet just pulls his hat over his face, like that makes him invisible.",.25),
("dav0",N,"Next room over, a cadet runs in, screaming,",.1),
("dav1",B,"Put away the grog, boys! Captain Hitchcock's coming!",.3),
("dav2",N,"Captain Hitchcock, was already in the room.",.45),
("dav3",N,"That cadet was Jefferson Davis. Yes. That one.",.3),
("riot1",N,"Then a rumor spreads that the artillery's coming to shut it down. And everybody loses it.",.12),
("riot2",N,"Swords. Clubs. They rip the railings off the stairs, and smash 268 panes of glass.",.25),
("morn",N,"Six a.m., the drums call everybody to line up. And some of them are still drunk.",.3),
("trial",N,"Nineteen cadets got court-martialed. Over eggnog.",.4),
("vote1",N,"So the captain's at your door. What do you do?",.1),
("voteA",N,"A, run for it.",.1),("voteB",N,"Or B, hide behind the mattress. Comment A or B.",.3),
("follow",N,"Follow for daily history stories.",1.0)],
'e2':[
("hook1",N,"In 1914, enemy soldiers stopped a war,",.03),
("hook2",N,"to throw a Christmas party.",.35),
("set1",N,"This is real. It's Christmas Eve, World War One. You're freezing in a muddy trench.",.12),
("set2",N,"And the enemy's so close, you can hear them talking.",.3),
("lights",N,"Then you see lights. The Germans are putting Christmas trees on top of their trench.",.25),
("sing1",N,"And they start singing, Silent Night.",2.1),
("sing2",N,"So your side sings one back.",.35),
("walk1",N,"Christmas morning, a guy climbs out. No gun. Hands up.",.35),
("walk2",N,"And nobody shoots.",.4),
("meet",N,"So everybody walks out to the middle, and shakes hands with the guys they were fighting yesterday.",.2),
("trade",N,"They trade chocolate. Buttons. Hats.",.2),
("beer",N,"One group of Germans rolls over whole barrels of beer.",.2),
("hair",N,"A British machine gunner gives a German guy a haircut. In the middle of the battlefield.",.25),
("ball1",N,"Then somebody kicks a ball. One German officer swore his side won, three to two.",.3),
("gen",N,"The generals were furious. They made sure it never happened like that again.",.3),
("end1",N,"It wasn't everywhere, and the war went on for almost four more years.",.15),
("end2",N,"But that Christmas, about a hundred thousand soldiers just, stopped.",.45),
("vote1",N,"So the enemy waves at you. What do you do?",.1),
("voteA",N,"A, climb out.",.1),("voteB",N,"Or B, stay in the trench. Comment A or B.",.3),
("follow",N,"Follow for daily history stories.",1.0)],
'e3':[
("hook1",N,"A little kid called the U.S. military,",.03),
("hook2",N,"and asked for Santa.",.35),
("set1",N,"This really happened. It's 1955, the Cold War, and you work in the room that watches the sky for enemy bombers.",.2),
("ring",N,"Nobody jokes in here. Then, the phone rings.",.7),
("shoup",N,"Colonel Harry Shoup picks up.",.2),
("kid1",K,"Are you Santa Claus?",.45),
("prank",N,"He thinks it's a prank. And he is not laughing.",.3),
("ad",N,"But Sears ran an ad telling kids to call Santa. And this kid got the wrong number.",.25),
("cry",N,"The way his family tells it, the kid starts crying. So this big scary colonel goes,",.2),
("ho",D,"Ho, ho, ho!",.45),
("board1",N,"Then on Christmas Eve, one of his guys sticks a Santa on the board they use to track planes.",.25),
("board2",N,"Everybody freezes. The colonel stares at it.",.4),
("call",N,"And instead of getting mad, he has his team tell the news, the military is now tracking Santa's sleigh.",.25),
("next",N,"Next Christmas, they did it again. And they never stopped.",.25),
("now",N,"Today it's called NORAD Tracks Santa. About a thousand volunteers answer the phones every Christmas Eve.",.2),
("now2",N,"All because of one wrong number.",.45),
("vote1",N,"So a kid calls your military phone. What do you do?",.1),
("voteA",N,"A, hang up.",.1),("voteB",N,"Or B, be Santa. Comment A or B.",.3),
("follow",N,"Follow for daily history stories.",1.0)]}
say={"1826":"eighteen twenty six","268":"two hundred sixty eight","1914":"nineteen fourteen","1955":"nineteen fifty five","Shoup":"Shoop","U.S.":"U S"}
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
