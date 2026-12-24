s=open('voice12.py').read()
new='''R=("am_adam",1.06)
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
'''
import re
a=min(s.index("R=("),s.index("EP={"));b=s.index("say={");s=s[:a]+new+s[b:]
s=s.replace('say={','say={"1968":"nineteen sixty eight","50-50":"fifty fifty","21st":"twenty first","Lovell":"Luvvle",',1)
open('voice14.py','w').write(s)
