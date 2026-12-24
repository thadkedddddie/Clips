import re
s=open('voice.py').read()
new='''EP={'e4':[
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
'''
a=s.index("EP={");b=s.index("say={")
s=s[:a]+new+s[b:]
s=s.replace('say={','say={"1859":"eighteen fifty nine","461":"four hundred sixty one",')
open('voice4.py','w').write(s)
