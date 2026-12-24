s=open('voice.py').read()
new='''R=("am_michael",1.08)
EP={'e8':[
("hook1",R,"In 1983, a computer said nuclear missiles were coming.",.05),
("hook2",R,"One man had minutes to decide if it was real.",.45),
("set1",R,"It's just after midnight. Stanislav Petrov is on duty in a secret Soviet bunker near Moscow.",.25),
("job",R,"His job is to watch for American missiles, and report them.",.4),
("alarm",R,"Then the siren goes off. The screen turns red. It says, launch.",.45),
("more",R,"Then another one. And another. Now it says five missiles are on the way.",.35),
("stakes",R,"If he reports an attack, his side could fire back. That could mean nuclear war.",.35),
("time",R,"And if they're real, they hit in about 20 minutes.",.45),
("think",R,"But something feels wrong. Why would America start a war with only five missiles? And this system is brand new.",.4),
("call",R,"So he makes his choice. He says it's a false alarm.",.4),
("doubt",R,"But he doesn't know if he's right.",.4),
("wait",R,"All he can do is wait. 23 minutes.",1.2),
("none",R,"And nothing hits.",.6),
("sun",R,"It was sunlight, bouncing off the tops of clouds. The satellite thought it was missiles.",.35),
("log",R,"He didn't get a big reward. He got in trouble for not filling out his logbook.",.35),
("end",R,"The world didn't find out for years. Now people call him the man who saved the world.",.5),
("vote1",R,"The screen says five missiles. What do you do?",.12),
("voteA",R,"A, report the attack.",.12),("voteB",R,"Or B, call it a false alarm. Comment A or B.",.3),
("follow",R,"Follow for daily history stories.",1.0)]}
'''
a=s.index("EP={");b=s.index("say={");s=s[:a]+new+s[b:]
s=s.replace('say={','say={"1983":"nineteen eighty three","Stanislav":"Stahniss lahv","Petrov":"Pettroff","23":"twenty three",')
open('voice8.py','w').write(s)
