import re
s=open('voice14.py').read()
new='''R=("am_adam",1.06)
EP={'e15':[
("hook1",R,"On Christmas night, 1776, George Washington bet the whole American Revolution on one boat ride.",.45),
("set1",R,"His army keeps losing. It's freezing, and some of his men don't even have shoes.",.35),
("quit",R,"And in less than a week, a lot of them are free to go home.",.4),
("plan",R,"But across the river, 1,500 enemy soldiers are staying in a town called Trenton. So he picks a night nobody would expect.",.4),
("word",R,"The password is, victory or death.",.55),
("cross",R,"About 2,400 men get in the boats. The river is full of ice. Then a snowstorm hits.",.45),
("late",R,"It takes all night. They're hours behind, and two other groups can't even get across.",.4),
("go",R,"Washington could turn around. He keeps going.",.45),
("march",R,"They march about nine miles through the snow. Two men freeze to death on the way.",.5),
("note",R,"Meanwhile, the enemy commander gets a note warning him. The story goes, he never read it.",.45),
("att",R,"Around 8 in the morning, the Americans hit the town from two sides.",.9),
("win",R,"It's over fast. They capture around 900 men, and only a handful of Americans are hurt.",.45),
("myth",R,"People say the enemy was drunk from Christmas. That's a myth. The storm hid the attack.",.45),
("end",R,"It was the win they needed. And a lot of those men stayed.",.6),
("vote1",R,"It's Christmas night, and your army is freezing. What do you do?",.12),
("voteA",R,"A, cross the river now.",.12),("voteB",R,"Or B, wait for spring. Comment A or B.",.3),
("follow",R,"Follow for daily history stories.",1.0)]}
'''
a=min(s.index("R=("),s.index("EP={"));b=s.index("say={");s=s[:a]+new+s[b:]
s=s.replace('say={','say={"1776":"seventeen seventy six","1,500":"fifteen hundred","2,400":"twenty four hundred","900":"nine hundred",',1)
open('voice15.py','w').write(s)
