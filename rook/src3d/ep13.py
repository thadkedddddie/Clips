s=open('voice.py').read()
new='''R=("am_adam",1.06)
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
'''
a=s.index("EP={");b=s.index("say={");s=s[:a]+new+s[b:]
s=s.replace('say={','say={"1948":"nineteen forty eight","1949":"nineteen forty nine","Halvorsen":"Hall-vor-sen",',1)
open('voice13.py','w').write(s)
