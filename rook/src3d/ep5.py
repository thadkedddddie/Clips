s=open('voice.py').read()
new='''EP={'e5':[
("hook1",N,"Pirates kidnapped Julius Caesar,",.03),
("hook2",N,"and he got mad they didn't ask for enough money.",.4),
("set1",N,"This is how the ancient writers tell it. It's about 75 B.C. You're a pirate, and you just grabbed a rich Roman guy off a ship.",.25),
("ask",N,"You tell him, your ransom is twenty talents of silver.",.3),
("laugh",N,"He laughs in your face.",.5),
("fifty",N,"He says you clearly have no idea who you caught. Then he tells you to ask for fifty.",.3),
("ton",N,"That's over a ton of silver.",.35),
("wait",N,"His friends go get the money. And for 38 days, this guy acts like he's your boss.",.3),
("nap",N,"When he wants to sleep, he sends a guy to tell you to shut up.",.35),
("poem1",N,"He makes you listen to his poems.",.15),
("poem2",N,"And if you don't like them, he calls you a barbarian.",.3),
("game",N,"He plays games with you. He works out with you. Honestly? You kinda like him.",.3),
("joke",N,"He even jokes that one day, he'll have you all hanged. Everybody laughs.",.4),
("paid",N,"Then the money shows up, and you let him go. Easiest money ever.",.35),
("back",N,"But Caesar goes to the nearest port, gets some ships, and comes right back.",.3),
("caught",N,"And you're still sitting there, at the same island.",.4),
("end1",N,"He takes his silver back. He takes your stuff too. And it turns out,",.12),
("end2",N,"he wasn't joking.",.5),
("end3",N,"Years later, he was running all of Rome.",.35),
("vote1",N,"So your prisoner says he's worth more. What do you do?",.1),
("voteA",N,"A, ask for fifty.",.1),("voteB",N,"Or B, let this guy go. Comment A or B.",.3),
("follow",N,"Follow for daily history stories.",1.0)]}
'''
a=s.index("EP={");b=s.index("say={");s=s[:a]+new+s[b:]
s=s.replace('say={','say={"75 B.C.":"seventy five B C","38":"thirty eight",')
open('voice5.py','w').write(s)
