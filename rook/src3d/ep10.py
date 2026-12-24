s=open('voice.py').read()
new='''R=("am_michael",1.08)
EP={'e10':[
("hook1",R,"This man was trapped at the bottom of the ocean for 60 hours.",.25),
("hook2",R,"And he lived.",.45),
("set1",R,"May, 2013. Harrison Okene is a cook on a tugboat, off the coast of Nigeria. There are 12 people on board.",.35),
("wave",R,"Before sunrise, a huge wave hits. The boat flips, and sinks.",.45),
("sink",R,"It lands upside down on the sea floor. 100 feet down.",.35),
("pocket",R,"Harrison feels his way through the dark, until he finds a room with air trapped at the top.",.3),
("air",R,"About four feet of it. That's all he has.",.4),
("live",R,"The water is freezing. He floats on a mattress, with one bottle of soda.",.35),
("dark",R,"Then his flashlights die. Now it's completely black.",.5),
("wait",R,"One day. Two days. The air is running out.",.5),
("divers",R,"Then he hears hammering. Divers are inside the ship. But they aren't looking for survivors.",.35),
("hand",R,"So he swims into the dark, and reaches out. The diver sees a hand. And the hand grabs him.",.6),
("alive",R,"He's alive.",.7),
("deco",R,"He spends about two more days in a pressure chamber, because coming up too fast could kill him.",.35),
("crew",R,"The other 11 people on that boat never made it home.",.6),
("end",R,"Harrison swore he'd never go back in the ocean. Two years later, he became a diver.",.5),
("vote1",R,"It's pitch black, and your air is running out. What do you do?",.12),
("voteA",R,"A, stay with the air.",.12),("voteB",R,"Or B, swim into the dark. Comment A or B.",.3),
("follow",R,"Follow for daily history stories.",1.0)]}
'''
a=s.index("EP={");b=s.index("say={");s=s[:a]+new+s[b:]
s=s.replace('say={','say={"2013":"twenty thirteen","Okene":"Oh-kennay",',1)
open('voice10.py','w').write(s)
