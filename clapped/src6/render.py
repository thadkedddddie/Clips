import sys, json, math, random, subprocess
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
S = 1.5  # supersample
ST = json.load(open('/home/claude/cl6/times.json'))
st = [a for a, b in ST]
END = ST[-1][1] + 2.6

NAVY = (22, 24, 52); NAVY2 = (30, 30, 66)
ORANGE = (238, 112, 52); BLUE = (110, 186, 242); CREAM = (246, 241, 228)
GOLD = (242, 184, 48); WHITE = (255, 255, 255); INK = (30, 34, 70)
RED = (232, 60, 60); GREEN = (70, 210, 110); CAPRED = (215, 45, 45)
POLB = (40, 110, 255); POLR = (255, 40, 50)

FCACHE = {}
def F(size, w=800):
    k = (int(size * S), w)
    if k not in FCACHE:
        FCACHE[k] = ImageFont.truetype(f'/home/claude/cl6/fonts/baloo-2-latin-{w}-normal.woff', max(4, int(size * S)))
    return FCACHE[k]

def ease(x):
    x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def pop(x):
    x = max(0, min(1, x / 0.25))
    return 1 + 0.25 * math.sin(x * math.pi) if x < 1 else 1.0
def cl(x): return max(0, min(1, x))

class D:
    def __init__(s, img): s.img = img; s.d = ImageDraw.Draw(img)
    def p(s, *xy): return [v * S for v in xy]
    def rect(s, x0, y0, x1, y1, fill=None, outline=None, w=0, r=0):
        if r: s.d.rounded_rectangle(s.p(x0, y0, x1, y1), radius=r * S, fill=fill, outline=outline, width=int(w * S))
        else: s.d.rectangle(s.p(x0, y0, x1, y1), fill=fill, outline=outline, width=int(w * S))
    def ell(s, x0, y0, x1, y1, fill=None, outline=None, w=0):
        s.d.ellipse(s.p(x0, y0, x1, y1), fill=fill, outline=outline, width=int(w * S))
    def circ(s, x, y, r, **k): s.ell(x - r, y - r, x + r, y + r, **k)
    def line(s, pts, fill, w):
        q = []
        for x, y in pts: q += [x * S, y * S]
        s.d.line(q, fill=fill, width=max(1, int(w * S)), joint='curve')
        for x, y in (pts[0], pts[-1]):
            s.d.ellipse([(x - w / 2.2) * S, (y - w / 2.2) * S, (x + w / 2.2) * S, (y + w / 2.2) * S], fill=fill)
    def poly(s, pts, fill, outline=None):
        s.d.polygon([(x * S, y * S) for x, y in pts], fill=fill, outline=outline)
    def text(s, x, y, txt, size, fill, w=800, anchor='mm', stroke=0, sf=(0, 0, 0)):
        s.d.text((x * S, y * S), txt, font=F(size, w), fill=fill, anchor=anchor, stroke_width=int(stroke * S), stroke_fill=sf)
    def tw(s, txt, size, w=800): return s.d.textlength(txt, font=F(size, w)) / S

# ---------- captions ----------
CAPS = [
    "~COPS! The cops are ^right ^on ^your ^bumper!",
    "You're doing ~90... in a car with ~stolen wheels!",
    "Red and blue lights ^everywhere!",
    "How'd you get here? Your ^top ^comment said...",
    '"Hide the car, ~THEN go hear him out."',
    "So you hid the E30 behind ^Joe's ^junkyard.",
    "Friday night, you walk out to ^meet ^him.",
    "He's not mad. He's ~smiling.",
    '"Those wheels were ~stolen... and I already ~called ~the ~cops."',
    "Then you hear the ~sirens!",
    "You ^sprint back to the junkyard!",
    "Jump in! Fire it up! ~FLOOR ~IT!",
    "Now the money! ^95 ^likes on Pt. 5!",
    "Plus the $50 you had. ^$145!",
    "Doesn't matter. You can't spend it in ~jail!",
    "Now... the ^luck ^roll.",
    "%Good %luck!",
    "The ^railroad ^gates are coming down! You squeeze under!",
    "The train cuts the cop ~off!",
    "You're ^GONE!",
    "But that junkyard fuel pump... it's ~sputtering!",
    "The car is ~dying!",
    "You've got maybe ~10 ~seconds!",
    "Do you ^pull ^over and tell the truth?",
    "...or ~ditch ~the ~car and run for it?",
    "Comment ^A or ~B! 1 like = $1 for Pt. 7",
]
def cap_idx(t):
    i = 0
    for k, s0 in enumerate(st):
        if t >= s0 - 0.05: i = k
    return i

def caption(dr, t):
    i = cap_idx(t)
    words = CAPS[i].split(' ')
    toks = []
    for w in words:
        c = WHITE
        if w.startswith('~'): c, w = ORANGE, w[1:]
        elif w.startswith('^'): c, w = BLUE, w[1:]
        elif w.startswith('%'): c, w = GREEN, w[1:]
        toks.append((w, c))
    size = 52
    lines, cur, cw = [], [], 0
    sp = dr.tw(' ', size)
    for w, c in toks:
        ww = dr.tw(w, size)
        if cur and cw + sp + ww > 960:
            lines.append((cur, cw)); cur, cw = [], 0
        cw = cw + (sp if cur else 0) + ww; cur.append((w, c, ww))
    if cur: lines.append((cur, cw))
    a = ease((t - st[i] + 0.05) / 0.18)
    y = 168 - (1 - a) * 12
    for ln, lw in lines:
        x = 540 - lw / 2
        for w, c, ww in ln:
            dr.text(x, y, w, size, c, 800, anchor='lm', stroke=5, sf=(10, 10, 25))
            x += ww + sp
        y += 62

def budget(t):
    if t < st[13] + 0.3: return 50
    return int(50 + 95 * ease((t - st[13] - 0.3) / 1.4))

def topbar(dr, t):
    dr.rect(28, 54, 128, 100, fill=BLUE, r=23)
    dr.text(78, 78, 'PT. 6', 26, INK, 800)
    dr.text(150, 78, 'CLAPPED', 26, WHITE, 800, anchor='lm')
    b = budget(t)
    col = (40, 160, 80) if st[13] + 0.3 <= t < st[13] + 2.5 else (205, 150, 30)
    dr.rect(770, 54, 1052, 100, fill=CREAM, r=23)
    dr.text(911, 79, f'BUDGET ${b}', 26, col, 800)

# ---------- actors ----------
def stickman(dr, x, y, sc=1.0, pose='stand', t=0, cap=CAPRED, hood=None, face='smile'):
    k = sc
    hx, hy = x, y - 150 * k
    lw = 7 * k
    body = (x, y - 118 * k), (x, y - 50 * k)
    if pose == 'run':
        ph = math.sin(t * 16)
        legs = [((x, y - 50 * k), (x + 34 * k * ph, y)), ((x, y - 50 * k), (x - 34 * k * ph, y))]
        arms = [((x, y - 100 * k), (x - 34 * k * ph, y - 66 * k)), ((x, y - 100 * k), (x + 34 * k * ph, y - 70 * k))]
        hx += 6 * k
    elif pose == 'shock':
        legs = [((x, y - 50 * k), (x - 26 * k, y)), ((x, y - 50 * k), (x + 26 * k, y))]
        arms = [((x, y - 100 * k), (x - 44 * k, y - 150 * k)), ((x, y - 100 * k), (x + 44 * k, y - 150 * k))]
    else:
        sw = math.sin(t * 3) * 3 * k
        legs = [((x, y - 50 * k), (x - 22 * k, y)), ((x, y - 50 * k), (x + 22 * k, y))]
        arms = [((x, y - 100 * k), (x - 34 * k, y - 62 * k + sw)), ((x, y - 100 * k), (x + 34 * k, y - 62 * k - sw))]
    col = WHITE
    for a in legs + arms: dr.line(list(a), col, lw)
    if hood:
        dr.rect(x - 22 * k, y - 122 * k, x + 22 * k, y - 52 * k, fill=hood, r=10 * k)
    dr.line(list(body), col, lw)
    dr.circ(hx, hy, 32 * k, fill=WHITE, outline=(20, 20, 30), w=3 * k)
    # cap
    if cap:
        dr.d.chord(dr.p(hx - 33 * k, hy - 36 * k, hx + 33 * k, hy + 20 * k), 180, 360, fill=cap)
        dr.rect(hx + 10 * k, hy - 10 * k, hx + 52 * k, hy - 2 * k, fill=cap, r=3 * k)
    # face
    dr.circ(hx - 10 * k, hy + 2 * k, 3.5 * k, fill=(20, 20, 30))
    dr.circ(hx + 12 * k, hy + 2 * k, 3.5 * k, fill=(20, 20, 30))
    if face == 'shock':
        dr.circ(hx + 1 * k, hy + 17 * k, 7 * k, fill=(20, 20, 30))
    elif face == 'grin':
        dr.d.chord(dr.p(hx - 14 * k, hy + 4 * k, hx + 16 * k, hy + 24 * k), 0, 180, fill=(20, 20, 30))
    else:
        dr.d.arc(dr.p(hx - 10 * k, hy + 4 * k, hx + 12 * k, hy + 20 * k), 20, 160, fill=(20, 20, 30), width=int(3 * k * S))

def wheel(dr, x, y, r, rot, rim=GOLD):
    dr.circ(x, y, r, fill=(18, 18, 22))
    dr.circ(x, y, r * 0.66, fill=rim)
    for i in range(6):
        a = rot + i * math.pi / 3
        dr.line([(x, y), (x + math.cos(a) * r * 0.6, y + math.sin(a) * r * 0.6)], tuple(int(c * 0.75) for c in rim), max(2, r * 0.09))
    dr.circ(x, y, r * 0.16, fill=(150, 110, 20))

def e30(dr, x, y, sc=1.0, rot=0, flip=False, body=(28, 28, 34), lights=True, jitter=0):
    # x,y = center bottom of wheels ; car faces right
    k = sc; f = -1 if flip else 1
    y += jitter
    def X(v): return x + f * v * k
    top = y - 70 * k
    dr.poly([(X(-170), y - 30 * k), (X(-170), y - 78 * k), (X(-150), y - 86 * k), (X(150), y - 86 * k), (X(172), y - 74 * k), (X(172), y - 30 * k)], body)
    dr.poly([(X(-105), y - 86 * k), (X(-78), y - 132 * k), (X(60), y - 132 * k), (X(95), y - 86 * k)], body)
    dr.poly([(X(-92), y - 88 * k), (X(-72), y - 124 * k), (X(-12), y - 124 * k), (X(-12), y - 88 * k)], (70, 82, 110))
    dr.poly([(X(-2), y - 88 * k), (X(-2), y - 124 * k), (X(54), y - 124 * k), (X(82), y - 88 * k)], (70, 82, 110))
    dr.line([(X(-70), y - 115 * k), (X(-55), y - 100 * k)], (160, 175, 200), 3 * k)
    dr.rect(min(X(-176), X(-160)), y - 40 * k, max(X(-176), X(-160)), y - 30 * k, fill=(60, 60, 66))
    dr.rect(min(X(160), X(178)), y - 40 * k, max(X(160), X(178)), y - 30 * k, fill=(60, 60, 66))
    if lights:
        dr.rect(min(X(160), X(172)), y - 70 * k, max(X(160), X(172)), y - 56 * k, fill=(255, 236, 150))
        dr.rect(min(X(-172), X(-162)), y - 70 * k, max(X(-172), X(-162)), y - 56 * k, fill=(220, 40, 40))
    wheel(dr, X(-105), y - 22 * k, 30 * k, rot)
    wheel(dr, X(110), y - 22 * k, 30 * k, rot)

def copcar(dr, x, y, sc, t, rot=0):
    k = sc
    def X(v): return x + v * k
    dr.poly([(X(-175), y - 30 * k), (X(-175), y - 80 * k), (X(175), y - 80 * k), (X(180), y - 30 * k)], (245, 245, 248))
    dr.rect(X(-175), y - 52 * k, X(180), y - 30 * k, fill=(25, 25, 30))
    dr.poly([(X(-110), y - 80 * k), (X(-80), y - 126 * k), (X(70), y - 126 * k), (X(110), y - 80 * k)], (25, 25, 30))
    dr.poly([(X(-96), y - 82 * k), (X(-74), y - 118 * k), (X(-8), y - 118 * k), (X(-8), y - 82 * k)], (70, 82, 110))
    dr.poly([(X(2), y - 82 * k), (X(2), y - 118 * k), (X(62), y - 118 * k), (X(94), y - 82 * k)], (70, 82, 110))
    dr.text(X(0), y - 64 * k, 'POLICE', 20 * k, (25, 25, 30), 800)
    on = int(t * 8) % 2
    dr.rect(X(-50), y - 140 * k, X(-2), y - 126 * k, fill=POLR if on else (110, 30, 30), r=4 * k)
    dr.rect(X(2), y - 140 * k, X(50), y - 126 * k, fill=(60, 60, 140) if on else POLB, r=4 * k)
    dr.rect(X(168), y - 74 * k, X(180), y - 60 * k, fill=(255, 240, 170))
    wheel(dr, X(-108), y - 22 * k, 30 * k, rot, rim=(170, 170, 178))
    wheel(dr, X(112), y - 22 * k, 30 * k, rot, rim=(170, 170, 178))

def glow(img, x, y, r, col, a):
    if a <= 0: return
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for i in range(6, 0, -1):
        rr = r * i / 6
        od.ellipse([(x - rr) * S, (y - rr) * S, (x + rr) * S, (y + rr) * S], fill=col + (int(a * 255 * (1 - i / 7) * 0.35),))
    img.alpha_composite(ov)

def flash(img, t, a=0.18):
    c = POLR if int(t * 6) % 2 else POLB
    ov = Image.new('RGBA', img.size, c + (int(255 * a),))
    img.alpha_composite(ov)

def stamp(img, txt, x, y, ang, col, t0, t, size=64):
    if t < t0: return
    s = pop(t - t0) * (1.6 - 0.6 * ease((t - t0) / 0.15))
    tmp = Image.new('RGBA', (int(900 * S), int(220 * S)), (0, 0, 0, 0))
    td = D(tmp)
    w = td.tw(txt, size) + 50
    td.rect(450 - w / 2, 110 - size * 0.62, 450 + w / 2, 110 + size * 0.62, outline=col, w=7, r=10)
    td.text(450, 114, txt, size, col, 800)
    tmp = tmp.rotate(ang, resample=Image.BICUBIC, expand=False)
    if abs(s - 1) > 0.01:
        tmp = tmp.resize((int(tmp.width * s), int(tmp.height * s)), Image.BICUBIC)
    img.alpha_composite(tmp, (int(x * S - tmp.width / 2), int(y * S - tmp.height / 2)))

# ---------- backgrounds ----------
rnd = random.Random(7)
STARS = [(rnd.uniform(0, W), rnd.uniform(220, 1100), rnd.uniform(1, 2.6)) for _ in range(110)]
def sky(dr, top=NAVY, bot=NAVY2, ymax=H):
    for i in range(0, ymax, 16):
        f = i / ymax
        c = tuple(int(top[j] + (bot[j] - top[j]) * f) for j in range(3))
        dr.rect(0, i, W, i + 16, fill=c)
def stars(dr, t, ymax=1100):
    for x, y, r in STARS:
        if y < ymax:
            a = 0.6 + 0.4 * math.sin(t * 2 + x)
            c = int(150 + 100 * a)
            dr.circ(x, y, r, fill=(c, c, c))

def road(dr, t, speed, y0=1250):
    dr.rect(0, y0, W, H, fill=(48, 48, 56))
    dr.rect(0, y0, W, y0 + 10, fill=(70, 70, 80))
    off = (t * speed) % 260
    for i in range(-1, 6):
        x = i * 260 - off
        dr.rect(x, y0 + 210, x + 140, y0 + 226, fill=(230, 200, 80))
    # streetlights scrolling (slower)
    off2 = (t * speed * 0.9) % 620
    for i in range(-1, 3):
        x = i * 620 - off2 + 300
        dr.rect(x, y0 - 420, x + 12, y0, fill=(70, 70, 86))
        dr.rect(x, y0 - 420, x + 90, y0 - 408, fill=(70, 70, 86))
        dr.circ(x + 86, y0 - 398, 14, fill=(255, 230, 150))

def speedlines(dr, t, n=14):
    r = random.Random(int(t * 20))
    for _ in range(n):
        y = r.uniform(300, 1700); x = r.uniform(0, W); l = r.uniform(120, 320)
        dr.line([(x, y), (x - l, y)], (150, 150, 180), 3)

# ---------- scenes ----------
def sc_chase(img, dr, t):
    sky(dr, (14, 14, 38), (34, 24, 60), 1250); stars(dr, t, 1150)
    road(dr, t, 1900)
    sh = math.sin(t * 40) * 4
    rot = -t * 30
    e30(dr, 680 + math.sin(t * 2.3) * 30, 1420 + sh, 1.25, rot)
    cx = 240 + math.sin(t * 1.7 + 1) * 40
    copcar(dr, cx, 1440 - sh, 1.15, t, rot)
    on = int(t * 8) % 2
    glow(img, cx - 30 * 1.15, 1440 - 160, 220, POLR if on else POLB, 1)
    speedlines(dr, t)
    flash(img, t, 0.13)
    stamp(img, 'POLICE CHASE', 540, 520, 6, ORANGE, 0.35, t, 78)
    if t > st[1] + 0.2:
        a = pop(t - st[1] - 0.2)
        dr.rect(390, 650, 690, 800, fill=(15, 15, 20), outline=RED, w=6, r=20)
        dr.text(540, 712, '90', 96 * a, RED, 800)
        dr.text(540, 775, 'MPH', 30, WHITE, 800)

def sc_comment(img, dr, t):
    sky(dr); stars(dr, t)
    a = ease((t - st[3]) / 0.35)
    y = 820 + (1 - a) * 80
    dr.rect(90, y, 990, y + 260, fill=CREAM, r=30)
    dr.circ(170, y + 80, 44, fill=(120, 130, 170))
    dr.circ(170, y + 66, 16, fill=CREAM); dr.ell(140, y + 88, 200, y + 128, fill=CREAM)
    dr.text(240, y + 62, 'TOP COMMENT · PT. 5', 28, (120, 120, 140), 800, anchor='lm')
    dr.text(240, y + 120, 'both hide the car then', 46, INK, 800, anchor='lm')
    dr.text(240, y + 175, 'go to hear him out', 46, INK, 800, anchor='lm')
    hx, hy = 920, y + 62
    dr.circ(hx - 12, hy - 6, 14, fill=RED); dr.circ(hx + 12, hy - 6, 14, fill=RED)
    dr.poly([(hx - 25, hy), (hx + 25, hy), (hx, hy + 26)], RED)
    dr.text(920, y + 112, '7', 36, INK, 800)
    stamp(img, 'TOP COMMENT', 540, 640, -5, ORANGE, st[3] + 0.5, t, 72)
    if t > st[4] + 0.3:
        stamp(img, 'BOTH. OK.', 540, 1290, 4, BLUE, st[4] + 0.3, t, 66)
    stickman(dr, 540, 1700, 1.1, 'stand', t)

def junk_bg(dr, t):
    sky(dr, (52, 34, 30), (88, 56, 40))
    dr.rect(0, 1380, W, H, fill=(70, 50, 38))
    dr.rect(0, 1150, 260, 1380, fill=(96, 70, 52)); dr.rect(780, 1060, W, 1380, fill=(96, 70, 52))
    for i, (x, y) in enumerate([(120, 1330), (180, 1330), (150, 1280), (900, 1330), (960, 1330), (930, 1280)]):
        dr.circ(x, y, 28, fill=(25, 25, 28)); dr.circ(x, y, 11, fill=(70, 70, 76))
    dr.rect(760, 760, 1040, 830, fill=CREAM, r=10, outline=INK, w=3)
    dr.text(900, 797, "JOE'S JUNKYARD", 30, INK, 800)

def sc_hide(img, dr, t):
    junk_bg(dr, t)
    p = ease((t - st[5]) / 1.0)
    x = -250 + p * 700
    e30(dr, x, 1400, 1.1, -p * 12)
    # fence slides in front
    fp = ease((t - st[5] - 0.9) / 0.5)
    if fp > 0:
        for i in range(9):
            fx = 200 + i * 60
            dr.rect(fx, 1400 - 260 * fp, fx + 48, 1400, fill=(110, 82, 58), outline=(60, 44, 32), w=3)
    # tarp drop
    tp = ease((t - st[5] - 1.3) / 0.4)
    if tp > 0:
        dr.poly([(220, 1400 - 300 * tp - 30), (720, 1400 - 300 * tp - 30), (760, 1400), (180, 1400)], (60, 90, 70))
        stamp(img, 'HIDDEN', 540, 620, -6, BLUE, st[5] + 1.5, t, 72)

def street_bg(dr, t):
    sky(dr); stars(dr, t)
    dr.rect(0, 1380, W, H, fill=(46, 46, 54))
    dr.rect(0, 1380, W, 1392, fill=(70, 70, 80))
    dr.rect(520, 900, 534, 1380, fill=(70, 70, 86)); dr.rect(520, 900, 610, 912, fill=(70, 70, 86))
    dr.circ(606, 924, 16, fill=(255, 230, 150))
    dr.poly([(606, 935), (470, 1380), (750, 1380)], (60, 60, 70))

def sc_meet(img, dr, t):
    street_bg(dr, t)
    p = ease((t - st[6]) / 1.4)
    walk = t - st[6] < 1.4
    stickman(dr, 150 + p * 230, 1380, 1.25, 'run' if walk else 'stand', t * 0.6)
    gp = ease((t - st[7]) / 0.5)
    if t > st[7]:
        stickman(dr, 1150 - gp * 400, 1380, 1.3, 'stand', t, cap=(20, 20, 24), hood=(60, 60, 70), face='grin')
    if t > st[8]:
        dr.rect(470, 640, 1040, 900 if t > (st[8] + ST[8][1]) / 2 else 780, fill=CREAM, r=26)
        dr.poly([(820, 890), (880, 890), (850, 950)], CREAM) if t > (st[8] + ST[8][1]) / 2 else dr.poly([(820, 770), (880, 770), (850, 830)], CREAM)
        dr.text(755, 712, 'THOSE WHEELS WERE', 40, INK, 800)
        dr.text(755, 755, 'STOLEN.', 46, RED, 800)
        if t > (st[8] + ST[8][1]) / 2:
            dr.text(755, 830, 'I ALREADY CALLED', 40, INK, 800)
            dr.text(755, 872, 'THE COPS.', 46, RED, 800)

def sc_sirens(img, dr, t):
    if t < st[10]:
        street_bg(dr, t)
        stickman(dr, 380, 1380, 1.25, 'shock', t, face='shock')
        stickman(dr, 750, 1380, 1.3, 'stand', t, cap=(20, 20, 24), hood=(60, 60, 70), face='grin')
        dr.text(380, 1000, '!', 140 * pop(t - st[9]), ORANGE, 800, stroke=6, sf=(10, 10, 20))
        flash(img, t, 0.22)
        stamp(img, 'WEE-OOO WEE-OOO', 540, 560, -4, RED, st[9] + 0.2, t, 64)
    elif t < st[11]:
        junk_bg(dr, t)
        p = (t - st[10]) / (st[11] - st[10])
        stickman(dr, -60 + p * 600, 1420, 1.25, 'run', t)
        for i in range(9):
            fx = 560 + i * 55
            dr.rect(fx, 1140, fx + 44, 1400, fill=(110, 82, 58), outline=(60, 44, 32), w=3)
        flash(img, t, 0.2)
        speedlines(dr, t, 8)
    else:
        junk_bg(dr, t)
        p = (t - st[11]) / (ST[11][1] - st[11] + 0.15)
        x = 420 + max(0, p - 0.45) ** 2 * 2600
        jit = math.sin(t * 60) * 3
        e30(dr, x, 1420, 1.2, -t * 20, jitter=jit)
        r = random.Random(int(t * 15))
        for i in range(5):
            sx = x - 230 - i * 50 + r.uniform(-20, 20)
            rr = 24 + i * 10
            dr.circ(sx, 1380 - i * 14 + r.uniform(-8, 8), rr, fill=(150, 150, 160))
        dr.text(700, 1020, 'VROOOM', 90 * pop(t - st[11]), GOLD, 800, stroke=6, sf=(20, 10, 10))
        flash(img, t, 0.2)
        stamp(img, 'FLOOR IT', 540, 600, 5, ORANGE, st[11] + 0.9, t, 80)

def sc_money(img, dr, t):
    sky(dr, (52, 26, 34), (36, 20, 28))
    a = ease((t - st[12]) / 0.3)
    y = 640 + (1 - a) * 60
    tilt = Image.new('RGBA', (int(600 * S), int(420 * S)), (0, 0, 0, 0))
    td = D(tilt)
    td.rect(20, 20, 580, 400, fill=CREAM, r=14)
    td.circ(70, 70, 14, fill=(30, 30, 40))
    if t < st[13]:
        td.text(300, 150, '95 LIKES', 70, INK, 800)
        td.text(300, 250, '= $95', 80 * pop(t - st[12] - 0.6), (40, 160, 80), 800)
    else:
        td.text(300, 120, '$95 + $50', 54, INK, 800)
        td.text(300, 250, f'${budget(t)}', 120 * pop(t - st[13] - 0.4), (40, 160, 80), 800)
    tilt = tilt.rotate(3, resample=Image.BICUBIC)
    img.alpha_composite(tilt, (int(240 * S), int(y * S)))
    if t > st[14]:
        jp = ease((t - st[14] - 0.6) / 0.25)
        if jp > 0:
            for i in range(10):
                bx = 40 + i * 112
                dr.rect(bx, 200 - (1 - jp) * 1800, bx + 26, 1920, fill=(120, 124, 135), outline=(60, 62, 70), w=3)
            dr.rect(0, 1020 - (1 - jp) * 1800, W, 1050 - (1 - jp) * 1800, fill=(120, 124, 135))
            stamp(img, "CAN'T SPEND IT IN JAIL", 540, 1350, -4, ORANGE, st[14] + 0.75, t, 62)

def sc_luck(img, dr, t):
    sky(dr, (28, 22, 52), (40, 22, 58))
    rolling = t < st[16]
    p = (t - st[15]) / (st[16] - st[15])
    face = 6 if not rolling else (int(t * 14) % 6) + 1
    ang = 0 if not rolling else (1 - p) * 720
    sc = 1 if not rolling else 0.8 + 0.2 * p
    tmp = Image.new('RGBA', (int(360 * S), int(360 * S)), (0, 0, 0, 0))
    td = D(tmp)
    td.rect(40, 40, 320, 320, fill=WHITE, r=40)
    pips = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
            5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}
    for px, py in pips[face]:
        td.circ(180 + px * 75, 180 + py * 75, 26, fill=(220, 40, 50) if face == 1 else INK)
    tmp = tmp.rotate(ang, resample=Image.BICUBIC)
    if sc != 1: tmp = tmp.resize((int(tmp.width * sc), int(tmp.height * sc)), Image.BICUBIC)
    if not rolling: glow(img, 540, 960, 380, GREEN, 1)
    img.alpha_composite(tmp, (int(540 * S - tmp.width / 2), int(960 * S - tmp.height / 2)))
    if rolling: dr.text(540, 1230, 'LUCK ROLL', 50, (190, 170, 230), 800)
    else: dr.text(540, 1250, 'GOOD LUCK', 110 * pop(t - st[16]), GREEN, 800, stroke=6, sf=(10, 30, 15))

def sc_rail(img, dr, t):
    sky(dr, (14, 14, 38), (30, 24, 56), 1250); stars(dr, t, 1150)
    dr.rect(0, 1250, W, H, fill=(48, 48, 56))
    # tracks at x ~ 520 vertical crossing shown as band
    dr.rect(470, 1250, 610, H, fill=(80, 64, 52))
    for yy in range(1260, H, 50): dr.rect(470, yy, 610, yy + 14, fill=(110, 84, 60))
    dr.rect(492, 1250, 500, H, fill=(170, 170, 180)); dr.rect(580, 1250, 588, H, fill=(170, 170, 180))
    # crossing sign + gate
    gp = ease((t - st[17]) / 2.4)
    on = int(t * 4) % 2
    for gx, sgn in ((440, -1), (640, 1)):
        dr.rect(gx - 6, 1000, gx + 6, 1250, fill=(200, 200, 210))
        dr.circ(gx - 22, 1040, 14, fill=RED if on else (90, 20, 20)); dr.circ(gx + 22, 1040, 14, fill=(90, 20, 20) if on else RED)
    # gate arm rotating down (left side gate)
    ang = math.radians(-80 + 80 * gp)
    gx, gy = 440, 1200
    ex, ey = gx - math.cos(ang) * 0 + math.cos(ang) * -0, gy
    L = 380
    tip = (gx - L * math.cos(ang), gy + L * math.sin(ang))
    dr.line([(gx, gy), tip], WHITE, 18)
    for i in range(1, 6):
        f = i / 6
        dr.circ(gx + (tip[0] - gx) * f, gy + (tip[1] - gy) * f, 9, fill=RED)
    rot = -t * 30
    # car passes under
    cp = (t - st[17]) / (st[18] - st[17] + 0.4)
    cx = -200 + cp * 1100 if t < st[19] else 900 + (t - st[19]) * 900
    e30(dr, cx, 1440, 0.95, rot)
    # cop behind, stops at gate
    if t < st[18]:
        px = -500 + cp * 800
    else:
        px = min(300, -500 + ((st[18] - st[17]) / (st[18] - st[17] + 0.4)) * 800)
    px = min(px, 250)
    copcar(dr, px, 1450, 0.95, t, rot if px < 250 else 0)
    # train
    if t > st[18] - 0.15:
        tp = (t - st[18] + 0.15)
        ty = -900 + tp * 2600
        for i in range(4):
            y0 = ty - i * 520
            dr.rect(476, y0, 604, y0 + 480, fill=(200, 80, 40) if i == 0 else (60, 80, 120), outline=(20, 20, 30), w=4, r=10)
            if i == 0: dr.rect(490, y0 + 380, 590, y0 + 440, fill=(255, 230, 150), r=6)
        if t < st[19] + 0.4:
            dr.text(540, 900, 'HOOOONK', 80 * pop(t - st[18] + 0.1), GOLD, 800, stroke=6, sf=(20, 10, 10))
    if t < st[18]:
        flash(img, t, 0.1)
    stamp(img, "YOU'RE GONE", 540, 600, -5, BLUE, st[19], t, 80)

def sc_dying(img, dr, t):
    sky(dr, (14, 14, 38), (30, 24, 56), 1250); stars(dr, t, 1150)
    road(dr, t, 600 * max(0.15, 1 - (t - st[20]) / 4))
    r = random.Random(int(t * 12))
    jit = r.uniform(-12, 12) if int(t * 5) % 3 == 0 else 0
    e30(dr, 540, 1440, 1.35, -t * 12, jitter=jit)
    for i in range(6):
        sx = 540 - 260 - i * 46 + r.uniform(-15, 15)
        dr.circ(sx, 1360 - i * 22 + r.uniform(-10, 10), 22 + i * 9, fill=(40, 40, 46))
    on = int(t * 4) % 2
    if on:
        dr.rect(300, 640, 780, 760, fill=(15, 15, 20), outline=ORANGE, w=6, r=20)
        dr.poly([(345, 728), (395, 728), (370, 680)], ORANGE)
        dr.text(370, 714, '!', 34, (15, 15, 20), 800)
        dr.text(570, 703, 'FUEL PUMP', 56, ORANGE, 800)
    if t > st[21]: stamp(img, 'SPUTTER... SPUTTER...', 540, 900, 4, ORANGE, st[21], t, 58)
    if t > st[22]:
        n = max(1, 10 - int((t - st[22]) * 2.2))
        dr.text(540, 1100, str(n), 170 * pop(t - st[22]), RED, 800, stroke=8, sf=(20, 10, 10))

def card(dr, y, letter, title, sub, col, a):
    if a <= 0: return
    x = (1 - ease(a)) * 1100
    dr.rect(60 + x, y, 1020 + x, y + 200, fill=col, r=16, outline=WHITE, w=4)
    dr.circ(150 + x, y + 100, 46, fill=WHITE, outline=INK, w=4)
    dr.text(150 + x, y + 104, letter, 52, INK, 800)
    dr.text(225 + x, y + 78, title, 60, WHITE, 800, anchor='lm')
    dr.text(227 + x, y + 140, sub, 36, WHITE, 700, anchor='lm')

def sc_vote(img, dr, t):
    sky(dr); stars(dr, t)
    on = int(t * 3) % 2
    glow(img, 120, 760, 200, POLR if on else POLB, 0.8)
    dr.text(540, 450, 'WHAT DO YOU DO?', 76, WHITE, 800)
    stickman(dr, 260, 880, 1.0, 'shock', t, face='shock')
    e30(dr, 680, 860, 0.85, 0)
    r = random.Random(int(t * 6))
    dr.circ(520 + r.uniform(-5, 5), 810, 26, fill=(70, 70, 80))
    card(dr, 1010, 'A', 'PULL OVER', 'Tell the truth', BLUE, (t - st[23]) / 0.4)
    card(dr, 1260, 'B', 'DITCH IT & RUN', 'Run for it on foot', ORANGE, (t - st[24]) / 0.4)
    if t > st[25]:
        s_ = pop(t - st[25])
        dr.text(540, 1600, 'COMMENT  A  OR  B', 66 * s_, GOLD, 800, stroke=5, sf=(10, 10, 20))
        dr.text(540, 1685, '1 like = $1 for Pt. 7', 42 * s_, WHITE, 700, stroke=4, sf=(10, 10, 20))

SCENES = [(0, sc_chase), (3, sc_comment), (5, sc_hide), (6, sc_meet), (9, sc_sirens), (12, sc_money),
          (15, sc_luck), (17, sc_rail), (20, sc_dying), (23, sc_vote)]

def frame(t):
    img = Image.new('RGBA', (int(W * S), int(H * S)), NAVY + (255,))
    dr = D(img)
    fn = SCENES[0][1]
    for i, f in SCENES:
        if t >= st[i] - 0.05: fn = f
    fn(img, dr, t)
    topbar(dr, t)
    caption(dr, t)
    out = img.convert('RGB').resize((W, H), Image.LANCZOS)
    # whip flash on scene change
    for i, f in SCENES[1:]:
        dt = t - (st[i] - 0.05)
        if 0 <= dt < 0.1:
            out = Image.blend(out, Image.new('RGB', (W, H), WHITE), 0.5 * (1 - dt / 0.1))
    return out

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'still':
        for tt in sys.argv[2:]:
            frame(float(tt)).save(f'/home/claude/cl6/still_{tt}.png')
    else:
        t0, t1, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
        n0, n1 = int(round(t0 * FPS)), int(round(t1 * FPS))
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for n in range(n0, n1):
            p.stdin.write(frame(n / FPS).tobytes())
        p.stdin.close(); p.wait()
