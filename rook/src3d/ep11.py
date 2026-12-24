s=open('voice.py').read()
new='''R=("am_michael",1.08)
EP={'e11':[
("hook1",R,"A 10 year old girl saved a whole beach, because she paid attention in class.",.45),
("set1",R,"December 26th, 2004. Tilly Smith is on vacation in Thailand with her family.",.35),
("sea",R,"But the ocean looks wrong. The water keeps coming in, and in. And it's covered in white foam.",.4),
("clas",R,"Tilly knows what that means. Two weeks ago, her geography class watched a video about tsunamis.",.35),
("tell",R,"She tells her parents a giant wave is coming.",.35),
("doubt",R,"But they don't see a wave. To them, it's just a nice day at the beach.",.4),
("cry",R,"Tilly won't let it go. She's crying. She says she's leaving, no matter what.",.4),
("dad",R,"So her dad listens. He tells a security guard, and they start clearing the beach.",.35),
("run",R,"About 100 people run for the hotel, up to the second floor.",.4),
("wave",R,"Minutes later, it hits.",1.7),
("none",R,"On that beach, nobody died.",.6),
("all",R,"But across the Indian Ocean, that tsunami killed more than 200,000 people.",.55),
("thx",R,"Tilly gave the credit to her geography teacher.",.35),
("tip",R,"So if the ocean ever starts acting strange, don't wait. Get to high ground.",.5),
("vote1",R,"You know something is wrong, but nobody believes you. What do you do?",.12),
("voteA",R,"A, stay with your family.",.12),("voteB",R,"Or B, run and warn everyone. Comment A or B.",.3),
("follow",R,"Follow for daily history stories.",1.0)]}
'''
a=s.index("EP={");b=s.index("say={");s=s[:a]+new+s[b:]
s=s.replace('say={','say={"2004":"two thousand four","200,000":"two hundred thousand","tsunamis":"soo-nahmees","tsunami":"soo-nahmee",',1)
open('voice11.py','w').write(s)
