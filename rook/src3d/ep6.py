s=open('voice.py').read()
new='''EP={'e6':[
("hook1",N,"In World War Two, a bear joined the army,",.03),
("hook2",N,"and he got promoted.",.4),
("set1",N,"This really happened. It's 1942. You're a Polish soldier in Iran, and a kid shows you an orphan baby bear.",.25),
("milk",N,"So you adopt him, and feed him milk out of an old vodka bottle.",.3),
("name",N,"You name him Wojtek. It basically means, happy warrior.",.3),
("grow",N,"Small problem. He doesn't stay small.",.45),
("hab",N,"He wrestles the guys. He rides in the truck. He learns how to salute.",.25),
("shower",N,"He even figures out the showers, and uses up all the water.",.3),
("thief1",N,"One day, a thief sneaks into camp.",.15),
("thief2",N,"And finds a bear.",.3),
("thief3",N,"He screams so loud, he gets himself caught.",.35),
("ship",N,"Then your unit ships out to Italy. And the boat has one rule. No pets.",.35),
("enl1",N,"So you sign the bear up.",.2),
("enl2",N,"Private Wojtek. He gets a rank, a number, and his own pay book.",.35),
("bat1",N,"At the Battle of Monte Cassino, he sees you carrying heavy boxes of ammo.",.2),
("bat2",N,"And witnesses say, he stood up, and started carrying them too.",.35),
("promo",N,"They made him a corporal. And your unit changed its badge, to a bear, holding a shell.",.35),
("end1",N,"After the war, he retired to the Edinburgh Zoo.",.15),
("end2",N,"And his old army buddies kept coming to visit.",.5),
("vote1",N,"So the boat says no pets. What do you do?",.1),
("voteA",N,"A, make him a soldier.",.1),("voteB",N,"Or B, sneak him on in a truck. Comment A or B.",.3),
("follow",N,"Follow for daily history stories.",1.0)]}
'''
a=s.index("EP={");b=s.index("say={");s=s[:a]+new+s[b:]
s=s.replace('say={','say={"1942":"nineteen forty two","Wojtek":"Voytek","Cassino":"Casseeno",')
open('voice6.py','w').write(s)
