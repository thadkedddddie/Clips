# Both Part 1 scripts, beat-for-beat like LAST FARM Pt. 1.
# Each line: (spoken text, scene kind, highlighted words, HUD label). kind=None -> choice screen.
FIRE = dict(
    slug='one-road-out', title='ONE ROAD OUT', hudtitle='ONE ROAD OUT',
    lines=[
        ("You live in a cabin, deep in the woods.", 'cabin', ('WOODS',), 'DAY 1'),
        ("Nearest town? Thirty miles.", 'cabin_town', ('30', 'MILES'), 'DAY 1'),
        ("And there's only one road out.", 'cabin_road', ('ONE', 'ROAD'), 'DAY 1'),
        ("So when the fire comes... you're the last to know.", 'cabin_dusk', ('LAST',), 'DAY 1'),
        ("Six A.M. Your phone goes off.", 'alarm', (), 'DAY 2'),
        ("Wildfire warning. Evacuate now.", 'alert', ('WILDFIRE',), 'DAY 2'),
        ("The fire is fifty miles away.", 'map', ('50', 'MILES'), 'DAY 2'),
        ("You figure you've got time.", 'safe', ('TIME',), 'DAY 2'),
        ("By noon, deer are running past your porch.", 'deer', ('RUNNING',), 'DAY 2'),
        ("Ash is falling like snow.", 'ash', ('ASH',), 'DAY 2'),
        ("The sky turns orange.", 'sky', ('ORANGE',), 'DAY 2'),
        ("And the wind just turned your way.", 'wind', ('YOUR', 'WAY'), 'DAY 2'),
        ("You check what you've got.", 'check', (), 'DAY 2'),
        ("Half a tank of gas.", 'gas', ('HALF',), 'GAS ½'),
        ("One garden hose.", 'hose', ('ONE',), 'GAS ½ · HOSE 1'),
        ("Then your phone rings.", 'ring', ('RINGS',), 'DAY 2'),
        ("It's Grandma.", 'answer', ('GRANDMA',), 'DAY 2'),
        ("Her truck won't start. She's up the mountain.", 'trapped', ('MOUNTAIN',), 'DAY 2'),
        ("Right where the fire is heading.", 'mountain', ('FIRE',), 'DAY 2'),
        ("Please... come get me.", 'please', (), 'DAY 2'),
        ("Then the line goes dead.", 'dead', ('DEAD',), 'DAY 2'),
        ("So what do you do?", None, (), 'DAY 2'),
        ("A. Take the road out, while it's still open.", None, (), 'DAY 2'),
        ("Or B. Drive up the mountain, toward the fire, to get Grandma.", None, (), 'DAY 2'),
        ("Comment A or B. Most votes decides Part 2.", None, (), 'DAY 2'),
    ],
    beats={3, 7, 11, 18, 20},
    choice=(('A', 'TAKE THE ROAD OUT', 'Get out while you can'), ('B', 'DRIVE UP THE MOUNTAIN', 'Go get Grandma')),
    caller='GRANDMA',
)

LIGHT = dict(
    slug='last-light', title='LAST LIGHT', hudtitle='LAST LIGHT',
    lines=[
        ("You live alone in a lighthouse, on a rock in the ocean.", 'rock', ('ALONE',), 'DAY 1'),
        ("Nearest land? Nine miles.", 'rock_land', ('9', 'MILES'), 'DAY 1'),
        ("The supply boat comes once a month.", 'rock_boat', ('ONCE',), 'DAY 1'),
        ("So when the storm hits... you're on your own.", 'rock_dusk', ('OWN',), 'DAY 1'),
        ("Six A.M. Your phone goes off.", 'alarm', (), 'DAY 2'),
        ("Hurricane warning. Category four.", 'alert', ('HURRICANE',), 'DAY 2'),
        ("It's supposed to miss you by two hundred miles.", 'map', ('200', 'MILES'), 'DAY 2'),
        ("You figure you're safe.", 'safe', ('SAFE',), 'DAY 2'),
        ("By noon, every seagull is gone.", 'gulls', ('GONE',), 'DAY 2'),
        ("The waves are taller than your door.", 'waves', ('TALLER',), 'DAY 2'),
        ("The storm turned.", 'storm', ('TURNED',), 'DAY 2'),
        ("And it's coming straight at you.", 'stormhit', ('STRAIGHT',), 'DAY 2'),
        ("You check what you've got.", 'check', (), 'DAY 2'),
        ("Fuel for one night of light.", 'fuel', ('ONE', 'NIGHT'), 'FUEL 1 NIGHT'),
        ("One tiny boat.", 'boat', ('TINY',), 'FUEL 1 · BOAT 1'),
        ("Then the radio crackles.", 'ring', ('CRACKLES',), 'DAY 2'),
        ("It's your dad.", 'answer', ('DAD',), 'DAY 2'),
        ("His fishing boat is sinking, two miles out.", 'trapped', ('SINKING',), 'DAY 2'),
        ("And in the dark, he can't see the rocks.", 'rocks', ('ROCKS',), 'DAY 2'),
        ("Please... come get me.", 'please', (), 'DAY 2'),
        ("Then the radio goes silent.", 'dead', ('SILENT',), 'DAY 2'),
        ("So what do you do?", None, (), 'DAY 2'),
        ("A. Stay, and keep the light burning, so he can find his way.", None, (), 'DAY 2'),
        ("Or B. Take your tiny boat out, into the storm.", None, (), 'DAY 2'),
        ("Comment A or B. Most votes decides Part 2.", None, (), 'DAY 2'),
    ],
    beats={3, 7, 11, 18, 20},
    choice=(('A', 'KEEP THE LIGHT ON', 'Guide him home'), ('B', 'TAKE THE BOAT OUT', 'Go get Dad')),
    caller='DAD',
)

# on-screen caption text (numbers as digits)
CAPFIX = {"Thirty": "30", "fifty": "50", "Six A.M.": "6 A.M.", "Nine": "9", "two hundred": "200",
          "Category four": "Category 4", "two miles": "2 miles", "...": "…"}

def cap_text(s):
    for a, b in CAPFIX.items():
        s = s.replace(a, b)
    if s.startswith('Please'):
        s = '"' + s + '"'
    return s

RUN = dict(
    slug='on-the-run', title='ON THE RUN', hudtitle='ON THE RUN',
    lines=[
        ("You just broke out of prison.", 'wall', ('PRISON',), 'HOUR 1'),
        ("Twelve years... for a crime you didn't do.", 'cell', ("DIDN'T",), 'HOUR 1'),
        ("Tonight, you finally made it through the fence.", 'fence', ('FENCE',), 'HOUR 1'),
        ("So now... every cop in the state is looking for you.", 'sirens', ('EVERY', 'COP'), 'HOUR 1'),
        ("Two A.M. The alarm goes off behind you.", 'alarm', ('ALARM',), 'HOUR 1'),
        ("Searchlights. Dogs.", 'search', ('DOGS',), 'HOUR 1'),
        ("The highway is one mile away.", 'map', ('1', 'MILE'), 'HOUR 2'),
        ("You figure if you reach it, you're free.", 'safe', ('FREE',), 'HOUR 2'),
        ("By sunrise, there are roadblocks on every exit.", 'roadblock', ('ROADBLOCKS',), 'HOUR 5'),
        ("A helicopter is circling.", 'heli', ('HELICOPTER',), 'HOUR 5'),
        ("Your face is on the news.", 'news', ('FACE',), 'HOUR 6'),
        ("And there's a fifty thousand dollar reward for you.", 'reward', ('$50,000',), 'HOUR 6'),
        ("You check what you've got.", 'check', (), 'HOUR 6'),
        ("A stolen jacket.", 'jacket', ('STOLEN',), 'JACKET'),
        ("Six dollars in the pocket.", 'cash', ('$6',), 'JACKET · $6'),
        ("Then you see a pay phone.", 'ring', ('PAY', 'PHONE'), 'HOUR 6'),
        ("You call your sister. The only one who believed you.", 'answer', ('SISTER',), 'HOUR 6'),
        ("She says she found proof you're innocent.", 'trapped', ('PROOF',), 'HOUR 6'),
        ("But the cops are already at her house.", 'cophouse', ('COPS',), 'HOUR 6'),
        ("Then a cop car turns the corner.", 'copcar', ('COP', 'CAR'), 'HOUR 6'),
        ("So what do you do?", None, (), 'HOUR 6'),
        ("A. Turn yourself in, and trust your sister's proof.", None, (), 'HOUR 6'),
        ("Or B. Run to her house, and get the proof yourself.", None, (), 'HOUR 6'),
        ("Comment A or B. Most votes decides Part 2.", None, (), 'HOUR 6'),
    ],
    beats={1, 3, 5, 11, 18},
    choice=(('A', 'TURN YOURSELF IN', "Trust your sister's proof"), ('B', 'RUN TO HER HOUSE', 'Get the proof yourself')),
    caller='SISTER',
)
CAPFIX.update({"Twelve years": "12 years", "Two A.M.": "2 A.M.", "one mile": "1 mile",
               "a 50 thousand dollar reward": "a $50,000 reward", "Six dollars": "$6"})
