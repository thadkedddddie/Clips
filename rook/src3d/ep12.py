s=open('voice.py').read()
new='''R=("am_michael",1.14)
EP={'e12':[
("hook1",R,"This man was lost at sea, all alone, on a wooden raft, for 133 days.",.45),
("set1",R,"November 1942, World War 2. Poon Lim is a 24 year old steward on a British cargo ship.",.35),
("sink",R,"A German submarine hits it with two torpedoes. The ship is gone in about two minutes.",.5),
("raft",R,"After about two hours in the water, he finds a raft. It's 8 feet wide.",.35),
("food",R,"It has crackers, chocolate, and water. Enough for maybe 50 days.",.35),
("swim",R,"And he can barely swim. So he ties himself to the raft.",.4),
("ship",R,"Ships go by. He screams for help. Nobody stops.",.4),
("plane",R,"A Navy plane spots him. Then a storm hits, and he's lost again.",.45),
("out",R,"Around day 55, the food runs out.",.45),
("hk",R,"So he turns the spring from his flashlight into a fish hook, and pulls a rope apart for fishing line.",.35),
("rain",R,"He catches rain to drink.",.35),
("shark",R,"He even catches a shark, and fights it off with a water jug.",.45),
("blue",R,"Then one day, the water isn't deep blue anymore. He's close to land.",.45),
("save",R,"April 5th, 1943. Three fishermen from Brazil find him. Alive.",.5),
("map",R,"He had drifted about 750 miles.",.4),
("crew",R,"Everyone else on his ship died.",.6),
("king",R,"The King gave him a medal. And 133 days is still the record for one person on a raft.",.5),
("vote1",R,"You're alone on a raft with one flare left, and you see a ship far away. What do you do?",.12),
("voteA",R,"A, fire it now.",.12),("voteB",R,"Or B, save it for a closer ship. Comment A or B.",.3),
("follow",R,"Follow for daily history stories.",1.0)]}
'''
a=s.index("EP={");b=s.index("say={");s=s[:a]+new+s[b:]
s=s.replace('say={','say={"1942":"nineteen forty two","1943":"nineteen forty three","133":"a hundred and thirty three","750":"seven hundred and fifty","Poon Lim":"Poon Lim","World War 2":"World War Two",',1)
open('voice12.py','w').write(s)
