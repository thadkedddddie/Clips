s=open('voice.py').read()
new='''R=("am_michael",1.06)
EP={'e7':[
("hook1",R,"In 1917, a man found out a ship was about to explode,",.05),
("hook2",R,"and he went back to his desk.",.5),
("set1",R,"December 6th, 1917. Halifax, Canada. Vincent Coleman is a train dispatcher, right by the harbor.",.3),
("coll",R,"That morning, two ships collide. One of them, the Mont Blanc, is packed with explosives for the war.",.3),
("fire",R,"It catches fire, and drifts toward the docks.",.3),
("crowd",R,"People stop to watch. Most of them have no idea what's on board.",.35),
("warn",R,"A sailor runs in and warns the train station. Get out. It's going to blow.",.3),
("leave",R,"Coleman starts to leave.",.45),
("train",R,"But then he thinks of the morning train. There are about 300 people on it, and it's almost here.",.4),
("back",R,"So he goes back, and taps out a warning.",.35),
("msg1",R,"Hold up the train. Ammunition ship afire in harbor, making for Pier 6, and will explode.",.45),
("msg2",R,"Guess this will be my last message. Good-bye, boys.",.7),
("blast",R,"At 9:04, the ship explodes.",1.1),
("big",R,"It was the largest man-made explosion the world had ever seen. Nearly 1,800 people were killed. Vincent Coleman was one of them.",.45),
("surv",R,"The people on that train lived. Historians still debate if his message stopped it, or if it was just running late.",.35),
("heard",R,"But every station up the line heard him.",.45),
("tree",R,"Boston rushed to send help. And every Christmas, Nova Scotia still sends Boston a giant tree, to say thank you.",.5),
("vote1",R,"The ship is about to blow. The train is coming. What do you do?",.12),
("voteA",R,"A, run.",.12),("voteB",R,"Or B, go back and warn them. Comment A or B.",.3),
("follow",R,"Follow for daily history stories.",1.0)]}
'''
a=s.index("EP={");b=s.index("say={");s=s[:a]+new+s[b:]
s=s.replace('say={','say={"1917":"nineteen seventeen","9:04":"nine oh four","1,800":"eighteen hundred","Mont Blanc":"Mon Blahn",')
open('voice7.py','w').write(s)
