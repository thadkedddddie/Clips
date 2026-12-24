s=open('voice.py').read()
new='''R=("am_michael",1.08)
EP={'e9':[
("hook1",R,"In 1925, a whole town was in danger. The only way to save it was dogs.",.35),
("set1",R,"Nome, Alaska, in the middle of winter. Kids are catching a deadly disease, and the medicine is 674 miles away.",.35),
("plane",R,"Planes can't fly in this. Ships can't get through the ice.",.3),
("relay",R,"So 20 drivers, and about 150 sled dogs, pass it from team to team.",.35),
("togo",R,"A 12 year old dog named Togo leads his team across a frozen sea. Hours later, that ice breaks apart.",.45),
("kaas",R,"Then it's Gunnar Kaasen's turn. His lead dog is Balto.",.35),
("bliz",R,"The blizzard gets so bad, he can't see his own dogs. Balto has to find the way.",.4),
("flip",R,"Then a huge gust flips the sled.",.35),
("lost",R,"The medicine is gone. It's somewhere in the snow.",.4),
("dig",R,"He pulls off his gloves, and digs for it in the dark.",.7),
("found",R,"He finds it.",.5),
("rest",R,"At the last stop, the next driver is asleep. So they keep going.",.35),
("nome",R,"At 5:30 in the morning, they make it to Nome. The whole trip took less than six days.",.4),
("saved",R,"The outbreak was brought under control.",.35),
("end",R,"Balto got a statue in New York. But Togo went the farthest, more than 260 miles.",.5),
("vote1",R,"You can't see the trail, and the storm is getting worse. What do you do?",.12),
("voteA",R,"A, stop and wait.",.12),("voteB",R,"Or B, trust the dogs and go. Comment A or B.",.3),
("follow",R,"Follow for daily history stories.",1.0)]}
'''
a=s.index("EP={");b=s.index("say={");s=s[:a]+new+s[b:]
s=s.replace('say={','say={"1925":"nineteen twenty five","674":"six hundred seventy four","150":"one hundred fifty","260":"two hundred sixty","5:30":"five thirty","Nome":"Nohm","Kaasen\'s":"Kahssen\'s",',1)
open('voice9.py','w').write(s)
