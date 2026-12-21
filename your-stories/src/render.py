import math, os, subprocess, sys, json, random
from PIL import Image, ImageDraw, ImageFont
import stories

S = 2
W, H = 1080, 1920
FPS = 30
INK = (43, 33, 24)
CREAM = (255, 244, 230)
ORANGE = (242, 107, 58)
GOLD = (255, 184, 107)
NAVY = (31, 42, 68)
GREEN = (91, 191, 138)
LOG = (150, 96, 60)
PINE = (52, 110, 72)
FD = '/tmp/fonts/package/files/'
_fc = {}

def font(sz, w=800):
    k = (round(sz, 1), w)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FD + f'baloo-2-latin-{w}-normal.woff', int(sz * S))
    return _fc[k]

def P(*v): return [int(x * S) for x in v]
def lerp(a, b, t): return a + (b - a) * t
def lc(c1, c2, t): t = max(0, min(1, t)); return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))
def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)

def grad(img, top, bot, y0=0, y1=H):
    d = ImageDraw.Draw(img)
    for y in range(int(y0 * S), int(y1 * S), 2):
        t = (y / S - y0) / max(1, (y1 - y0))
        d.rectangle([0, y, W * S, y + 2], fill=lc(top, bot, t))

def radial(img, center, inner, outer, rmax):
    d = ImageDraw.Draw(img)
    cx, cy = center
    for i in range(40, 0, -1):
        r = rmax * i / 40
        d.ellipse(P(cx - r, cy - r, cx + r, cy + r), fill=lc(inner, outer, i / 40))

def line(d, pts, w=9, c=INK):
    pp = [(x * S, y * S) for x, y in pts]
    d.line(pp, fill=c, width=int(w * S), joint='curve')
    r = w * S / 2
    for x, y in (pp[0], pp[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=c)

def curve(a, ctrl, b, n=12):
    return [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * ctrl[0] + t * t * b[0],
             (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * ctrl[1] + t * t * b[1]) for t in [i / n for i in range(n + 1)]]

def rr(d, box, r, fill=None, outline=INK, w=5):
    d.rounded_rectangle(P(*box), radius=int(r * S), fill=fill, outline=outline, width=int(w * S) if outline else 0)

def text_c(d, x, y, s, sz, fill=INK, w=800, stroke=0, sc=INK):
    d.text((x * S, y * S), s, font=font(sz, w), fill=fill, anchor='mm', stroke_width=int(stroke * S), stroke_fill=sc)

# ---------------- characters ----------------
def face(d, cx, cy, r, kind, blink=False):
    ew, eh = r * 0.14, r * 0.21
    ex, ey = r * 0.38, cy - r * 0.05
    if kind == 'scared': ew, eh = r * 0.19, r * 0.19
    if kind == 'determined': eh = r * 0.15
    if blink: eh = r * 0.03
    for s in (-1, 1):
        x = cx + s * ex
        d.ellipse(P(x - ew, ey - eh, x + ew, ey + eh), fill=INK)
        if not blink:
            d.ellipse(P(x - ew * 0.2, ey - eh * 0.7, x + ew * 0.5, ey - eh * 0.05), fill=CREAM)
    bw = max(3, r * 0.1)
    by = cy - r * 0.4
    for s in (-1, 1):
        x0, x1 = cx + s * r * 0.18, cx + s * r * 0.6
        if kind in ('happy', 'relieved'):
            line(d, curve((x0, by + 2), ((x0 + x1) / 2, by - r * 0.12), (x1, by + 2)), bw)
        elif kind in ('worried', 'scared', 'sad'):
            line(d, [(x0, by - r * 0.1), (x1, by + r * 0.05)], bw)
        else:
            line(d, [(x0, by + r * 0.08), (x1, by - r * 0.04)], bw)
    my = cy + r * 0.42
    if kind == 'happy':
        line(d, curve((cx - r * 0.3, my - r * 0.05), (cx, my + r * 0.22), (cx + r * 0.3, my - r * 0.05)), bw)
    elif kind == 'scared':
        d.ellipse(P(cx - r * 0.16, my - r * 0.08, cx + r * 0.16, my + r * 0.2), fill=INK)
        d.polygon(P(cx + r * 1.02, cy - r * 0.6, cx + r * 1.12, cy - r * 0.32, cx + r * 0.92, cy - r * 0.32), fill=(111, 183, 232))
    elif kind in ('worried', 'sad'):
        line(d, curve((cx - r * 0.26, my + r * 0.1), (cx, my - r * 0.1), (cx + r * 0.26, my + r * 0.1)), bw)
    else:
        line(d, [(cx - r * 0.24, my + r * 0.04), (cx + r * 0.24, my + r * 0.04)], bw)
    if kind in ('happy', 'relieved'):
        for s in (-1, 1):
            x = cx + s * r * 0.62
            d.ellipse(P(x - r * 0.15, cy + r * 0.15, x + r * 0.15, cy + r * 0.38), fill=(255, 196, 150))

def rook(d, cx, feet, h, kind='happy', t=0, arms='down', bandana=ORANGE, cap=None, shake=0, bun=False, hood=None, glasses=False, hair=(200, 200, 205), num=None):
    bob = math.sin(t * 3.2) * h * 0.01
    cx += math.sin(t * 40) * shake
    r = h * 0.17
    lw = max(5, h * 0.028)
    hy = feet - h + r + bob
    neck = hy + r
    hip = feet - h * 0.36 + bob
    line(d, curve((cx, hip), (cx - h * 0.06, (hip + feet) / 2), (cx - h * 0.1, feet)), lw)
    line(d, curve((cx, hip), (cx + h * 0.06, (hip + feet) / 2), (cx + h * 0.1, feet)), lw)
    line(d, [(cx, neck), (cx, hip)], lw)
    sh = neck + h * 0.08
    if arms == 'wave':
        wv = math.sin(t * 6) * h * 0.04
        A = [((cx - h * 0.14, sh + h * 0.12), (cx - h * 0.2, sh + h * 0.26)), ((cx + h * 0.16, sh - h * 0.02), (cx + h * 0.24 + wv, sh - h * 0.16))]
    elif arms == 'shrug':
        A = [((cx - h * 0.16, sh - h * 0.02), (cx - h * 0.26, sh - h * 0.08)), ((cx + h * 0.16, sh - h * 0.02), (cx + h * 0.26, sh - h * 0.08))]
    elif arms == 'phone':
        A = [((cx - h * 0.14, sh + h * 0.12), (cx - h * 0.2, sh + h * 0.26)), ((cx + h * 0.16, sh + h * 0.08), (cx + r * 0.75, hy + r * 0.2))]
    elif arms == 'fists':
        A = [((cx - h * 0.16, sh + h * 0.1), (cx - h * 0.1, sh + h * 0.2)), ((cx + h * 0.16, sh + h * 0.1), (cx + h * 0.1, sh + h * 0.2))]
    elif arms == 'point':
        A = [((cx - h * 0.14, sh + h * 0.12), (cx - h * 0.2, sh + h * 0.26)), ((cx + h * 0.18, sh - h * 0.04), (cx + h * 0.34, sh - h * 0.14))]
    elif arms == 'up':
        A = [((cx - h * 0.16, sh), (cx - h * 0.2, sh - h * 0.14)), ((cx + h * 0.16, sh), (cx + h * 0.2, sh - h * 0.14))]
    else:
        A = [((cx - h * 0.14, sh + h * 0.12), (cx - h * 0.2, sh + h * 0.26)), ((cx + h * 0.14, sh + h * 0.12), (cx + h * 0.2, sh + h * 0.26))]
    for mid, end in A:
        line(d, curve((cx, sh), mid, end, 8), lw)
    if bun:
        d.ellipse(P(cx - r * 0.45, hy - r * 1.45, cx + r * 0.45, hy - r * 0.6), fill=hair, outline=INK, width=int(lw * 0.7 * S))
    d.ellipse(P(cx - r, hy - r, cx + r, hy + r), fill=CREAM, outline=INK, width=int(lw * 0.9 * S))
    if bun:
        d.chord(P(cx - r * 1.0, hy - r * 1.0, cx + r * 1.0, hy + r * 0.3), 190, 350, fill=hair, outline=INK, width=int(lw * 0.6 * S))
    if cap:
        d.chord(P(cx - r * 1.02, hy - r * 1.05, cx + r * 1.02, hy + r * 0.6), 180, 360, fill=cap, outline=INK, width=int(lw * 0.6 * S))
        d.rounded_rectangle(P(cx - r * 0.1, hy - r * 0.32, cx + r * 1.45, hy - r * 0.12), radius=int(r * 0.1 * S), fill=cap, outline=INK, width=int(lw * 0.5 * S))
    if hood:  # rain hat (sou'wester)
        d.chord(P(cx - r * 1.05, hy - r * 1.1, cx + r * 1.05, hy + r * 0.7), 180, 360, fill=hood, outline=INK, width=int(lw * 0.6 * S))
        d.polygon(P(cx - r * 1.5, hy - r * 0.2, cx + r * 1.5, hy - r * 0.2, cx + r * 1.2, hy - r * 0.05, cx - r * 1.2, hy - r * 0.05), fill=hood, outline=INK)
    if bandana:
        d.polygon(P(cx - r * 0.8, neck - r * 0.25, cx + r * 0.8, neck - r * 0.25, cx, neck + r * 0.55), fill=bandana, outline=INK, width=int(lw * 0.5 * S))
    if num:
        rr(d, (cx - h * 0.09, sh + h * 0.03, cx + h * 0.09, sh + h * 0.11), 4, fill=CREAM, w=3)
        text_c(d, cx, sh + h * 0.07, num, h * 0.05)
    face(d, cx, hy, r, kind, (t % 3.1) < 0.12)
    if glasses:
        for s in (-1, 1):
            x = cx + s * r * 0.38
            d.ellipse(P(x - r * 0.2, hy - r * 0.22, x + r * 0.2, hy + r * 0.12), outline=INK, width=int(lw * 0.35 * S))
        line(d, [(cx - r * 0.11, hy - r * 0.08), (cx + r * 0.11, hy - r * 0.08)], lw * 0.5)

def grandma(d, x, feet, h, kind, t, arms='down', shake=0):
    rook(d, x, feet, h, kind, t, arms, bandana=(150, 110, 200), bun=True, glasses=True, shake=shake)

def dad(d, x, feet, h, kind, t, arms='down', shake=0):
    rook(d, x, feet, h, kind, t, arms, bandana=None, hood=(250, 205, 40), shake=shake)

def sister(d, x, feet, h, kind, t, arms='down', shake=0):
    rook(d, x, feet, h, kind, t, arms, bandana=(240, 120, 170), bun=True, hair=(120, 74, 44), shake=shake)

def con(d, x, feet, h, kind, t, arms='down', shake=0):
    rook(d, x, feet, h, kind, t, arms, num='4471', shake=shake)

# ---------------- HUD + captions ----------------
def hud(d, title, counter=None):
    rr(d, (40, 70, 168, 118), 24, fill=ORANGE, outline=INK, w=4)
    text_c(d, 104, 95, 'PT. 1', 26)
    f = font(26)
    tw = f.getlength(title) / S
    d.text((186 * S, 95 * S), title, font=f, fill=CREAM, anchor='lm', stroke_width=3 * S, stroke_fill=INK)
    if counter:
        wdt = 30 + len(counter) * 16
        rr(d, (1040 - wdt, 70, 1040, 118), 24, fill=CREAM, outline=INK, w=4)
        text_c(d, 1040 - wdt / 2, 95, counter, 26)

def caption(d, txt, hi, y=250, size=84, t=1.0):
    f = font(size)
    words = txt.split()
    lines, cur = [], []
    for wd in words:
        test = ' '.join(cur + [wd])
        if f.getlength(test) / S + 8 * len(cur) > 960 and cur:
            lines.append(cur); cur = [wd]
        else:
            cur.append(wd)
    lines.append(cur)
    pop = (1 - ease(t / 0.18)) * 18
    lh = size * 1.05
    for i, ln in enumerate(lines):
        full = ' '.join(ln)
        x = W / 2 - (f.getlength(full) / S + 8 * (len(ln) - 1)) / 2
        yy = y + i * lh + pop
        for wd in ln:
            col = ORANGE if wd.strip('.,?!…"').upper() in hi else CREAM
            d.text((x * S, yy * S), wd, font=f, fill=col, anchor='lm', stroke_width=int(6 * S), stroke_fill=INK)
            x += f.getlength(wd + ' ') / S + 8

# ---------------- shared props ----------------
def sign(d, x, y, label, col=(46, 120, 80)):
    line(d, [(x + 60, y + 40), (x + 60, y + 140)], 8, (120, 80, 50))
    wdt = 40 + len(label) * 17
    rr(d, (x, y, x + wdt, y + 56), 10, fill=col, w=5)
    text_c(d, x + wdt / 2, y + 30, label, 28, fill=CREAM)

def phone_frame(d, fill, sh=0):
    rr(d, (290 + sh, 560, 790 + sh, 1520), 60, fill=INK, w=0)
    rr(d, (306 + sh, 576, 774 + sh, 1504), 48, fill=fill, outline=None)
    rr(d, (480 + sh, 594, 600 + sh, 620), 12, fill=INK, outline=None)

def card(d, x, y, w, h, title, icon, t):
    k = ease(t / 0.25)
    yy = y + (1 - k) * 40
    rr(d, (x, yy, x + w, yy + h), 26, fill=CREAM, w=6)
    icon(d, x + w / 2, yy + h * 0.42)
    text_c(d, x + w / 2, yy + h - 44, title, 34)

def gas_icon(d, x, y):
    rr(d, (x - 90, y - 60, x - 10, y + 50), 12, fill=(220, 70, 60), w=5)
    d.arc(P(x + 10, y - 50, x + 110, y + 50), 180, 360, fill=INK, width=int(7 * S))
    line(d, [(x + 60, y), (x + 60, y - 46)], 7, ORANGE)

def hose_icon(d, x, y):
    for r_ in (70, 52, 34):
        d.ellipse(P(x - r_, y - r_, x + r_, y + r_), outline=(60, 150, 80), width=int(14 * S))
    line(d, [(x + 60, y + 30), (x + 130, y + 60)], 12, (60, 150, 80))
    rr(d, (x + 120, y + 45, x + 160, y + 75), 6, fill=GOLD, w=4)

def fuel_icon(d, x, y):
    rr(d, (x - 60, y - 70, x + 60, y + 60), 14, fill=(200, 60, 50), w=5)
    rr(d, (x - 20, y - 95, x + 20, y - 70), 4, fill=(120, 120, 130), w=4)
    text_c(d, x, y - 4, 'FUEL', 30, fill=CREAM)
    d.rectangle(P(x - 50, y + 20, x + 50, y + 50), fill=GOLD)

def boat_icon(d, x, y):
    d.polygon(P(x - 120, y, x + 120, y, x + 80, y + 60, x - 80, y + 60), fill=(220, 90, 60), outline=INK, width=int(5 * S))
    line(d, [(x - 140, y + 75), (x - 70, y + 65), (x, y + 78), (x + 70, y + 66), (x + 140, y + 76)], 6, (70, 140, 200))
    line(d, [(x + 30, y), (x + 70, y - 50)], 6)

def avatar(d, x, y, r, who):
    d.ellipse(P(x - r, y - r, x + r, y + r), fill=(70, 90, 130))
    if who == 'SISTER':
        sister(d, x, y + r * 1.9, r * 2.6, 'happy', 0)
    elif who == 'GRANDMA':
        grandma(d, x, y + r * 1.9, r * 2.6, 'happy', 0)
    else:
        dad(d, x, y + r * 1.9, r * 2.6, 'happy', 0)

# ---------------- story backgrounds ----------------
def pine(d, x, base, h, col=PINE, sway=0):
    w = h * 0.42
    for i in range(3):
        y0 = base - h + i * h * 0.26
        ww = w * (0.55 + i * 0.25)
        d.polygon(P(x + sway * (3 - i), y0, x + ww, y0 + h * 0.42, x - ww, y0 + h * 0.42), fill=col, outline=INK, width=int(4 * S))
    d.rectangle(P(x - h * 0.05, base - h * 0.12, x + h * 0.05, base), fill=(110, 70, 40))

def cabin_bg(dusk=0.0, night=0.0, fire=0.0):
    img = Image.new('RGB', (W * S, H * S))
    top = lc(lc(lc((190, 225, 245), (120, 86, 150), dusk), (24, 30, 56), night), (150, 40, 20), fire)
    bot = lc(lc(lc((255, 230, 190), (246, 126, 84), dusk), (60, 50, 80), night), (250, 140, 40), fire)
    grad(img, top, bot, 0, 1000)
    d = ImageDraw.Draw(img)
    sun = lc(lc((255, 230, 150), (255, 120, 70), dusk), (230, 230, 240), night)
    sun = lc(sun, (255, 80, 40), fire)
    d.ellipse(P(130, 560, 260, 690), fill=sun)
    # ridges
    d.polygon(P(-50, 1000, 300, 640, 620, 1000), fill=lc(lc((90, 140, 110), (40, 56, 60), night), (110, 50, 40), fire))
    d.polygon(P(380, 1000, 760, 600, 1150, 1000), fill=lc(lc((70, 120, 95), (34, 48, 52), night), (90, 40, 34), fire))
    grad(img, lc(lc((120, 170, 90), (50, 74, 52), night), (130, 110, 60), fire), lc(lc((90, 140, 70), (34, 52, 40), night), (100, 80, 50), fire), 980, H)
    d = ImageDraw.Draw(img)
    pc = lc(lc(PINE, (30, 60, 46), night), (70, 60, 40), fire)
    for x, b, h in ((40, 1010, 260), (140, 1000, 200), (930, 1000, 230), (1040, 1015, 280), (560, 990, 150), (650, 995, 170)):
        pine(d, x, b, h, pc)
    # road winding away
    d.polygon(P(470, 990, 540, 990, 800, H, 380, H), fill=lc((200, 165, 115), (90, 76, 60), night))
    # cabin
    cx0, cy0 = 640, 1010
    lg = lc(LOG, (80, 56, 40), night)
    rr(d, (cx0, cy0 - 170, cx0 + 330, cy0 + 40), 6, fill=lg, w=6)
    for yy in range(int(cy0 - 140), int(cy0 + 40), 34):
        line(d, [(cx0 + 6, yy), (cx0 + 324, yy)], 4, lc((110, 70, 44), (60, 40, 30), night))
    d.polygon(P(cx0 - 30, cy0 - 160, cx0 + 165, cy0 - 300, cx0 + 360, cy0 - 160), fill=lc((90, 60, 50), (50, 36, 34), night), outline=INK, width=int(6 * S))
    rr(d, (cx0 + 250, cy0 - 300, cx0 + 290, cy0 - 210), 4, fill=(140, 130, 130), w=5)
    rr(d, (cx0 + 40, cy0 - 70, cx0 + 120, cy0 + 40), 4, fill=(110, 70, 44), w=5)
    win = (255, 214, 120) if night > 0.3 else (150, 200, 230)
    rr(d, (cx0 + 180, cy0 - 110, cx0 + 270, cy0 - 30), 4, fill=win, w=5)
    # porch rail
    for fx in range(0, W + 60, 90):
        line(d, [(fx, 1250), (fx, 1320)], 9, (120, 80, 50))
    line(d, [(0, 1262), (W, 1262)], 8, (120, 80, 50))
    return img

def sea_bg(dusk=0.0, night=0.0, storm=0.0):
    img = Image.new('RGB', (W * S, H * S))
    top = lc(lc(lc((150, 210, 240), (120, 86, 150), dusk), (20, 26, 50), night), (40, 46, 60), storm)
    bot = lc(lc(lc((240, 240, 220), (246, 150, 100), dusk), (50, 50, 80), night), (90, 96, 110), storm)
    grad(img, top, bot, 0, 1000)
    d = ImageDraw.Draw(img)
    if storm < 0.5:
        sun = lc(lc((255, 230, 150), (255, 120, 70), dusk), (230, 230, 240), night)
        d.ellipse(P(800, 600, 920, 720), fill=sun)
    grad(img, lc(lc((60, 140, 190), (30, 50, 90), night), (40, 60, 70), storm), lc(lc((30, 90, 150), (16, 28, 56), night), (24, 36, 46), storm), 960, H)
    d = ImageDraw.Draw(img)
    # distant land strip
    d.polygon(P(820, 965, 880, 945, 1000, 950, 1080, 960, 1080, 968, 820, 968), fill=lc((90, 120, 110), (30, 40, 50), max(night, storm)))
    # rock
    rc = lc((120, 116, 110), (60, 58, 62), max(night, storm * 0.6))
    d.polygon(P(120, 1520, 220, 1240, 420, 1180, 640, 1210, 760, 1300, 820, 1520), fill=rc, outline=INK, width=int(6 * S))
    d.polygon(P(300, 1520, 360, 1360, 470, 1330, 520, 1520), fill=lc(rc, INK, 0.25))
    return img

def lighthouse(d, x, base, h, t, beam=True, night=0.0):
    w0, w1 = h * 0.2, h * 0.13
    top = base - h
    d.polygon(P(x - w0, base, x + w0, base, x + w1, top + h * 0.16, x - w1, top + h * 0.16), fill=CREAM, outline=INK, width=int(6 * S))
    for i in range(3):
        y0 = base - h * (0.22 + i * 0.24)
        y1 = y0 - h * 0.1
        k0 = (base - y0) / h
        k1 = (base - y1) / h
        wa, wb = lerp(w0, w1, k0 / 0.84), lerp(w0, w1, k1 / 0.84)
        d.polygon(P(x - wa, y0, x + wa, y0, x + wb, y1, x - wb, y1), fill=(210, 60, 50), outline=INK, width=int(4 * S))
    rr(d, (x - w1 - 12, top + h * 0.12, x + w1 + 12, top + h * 0.17), 4, fill=INK, outline=None)
    lamp = (255, 230, 120) if beam else (90, 90, 100)
    rr(d, (x - w1 * 0.8, top + h * 0.02, x + w1 * 0.8, top + h * 0.12), 6, fill=lamp, w=5)
    d.polygon(P(x - w1 * 0.9, top + h * 0.02, x, top - h * 0.06, x + w1 * 0.9, top + h * 0.02), fill=(210, 60, 50), outline=INK, width=int(5 * S))
    rr(d, (x - h * 0.05, base - h * 0.14, x + h * 0.05, base), 6, fill=(110, 70, 44), w=4)
    if beam and night > 0.2:
        a = math.sin(t * 1.4)
        ly = top + h * 0.07
        bx = x + a * 900
        d.polygon(P(x, ly, bx, ly - 140, bx, ly + 140), fill=lc((255, 240, 170), (60, 60, 90), 0.55))

def wave_band(d, y, amp, t, col, phase=0, speed=2.0):
    pts = []
    for i in range(0, W + 41, 40):
        pts.append((i, y + math.sin(i / 90 + t * speed + phase) * amp))
    poly = pts + [(W, H), (0, H)]
    d.polygon(P(*[c for p in poly for c in p]), fill=col)
    line(d, pts, 6, lc(col, CREAM, 0.5))

def rain(d, t, n=90, seed=1, col=(200, 210, 230)):
    rnd = random.Random(seed)
    for i in range(n):
        x0 = rnd.random() * (W + 300)
        sp = 1400 + rnd.random() * 600
        y = (rnd.random() * H + t * sp) % H
        x = (x0 - (t * sp * 0.35)) % (W + 300) - 150
        line(d, [(x, y), (x - 18, y + 54)], 3, col)

def particles(d, t, n, seed, col, speed=120, size=8, drift=40):
    rnd = random.Random(seed)
    for i in range(n):
        x0 = rnd.random() * W
        y = (rnd.random() * H + t * speed * (0.6 + rnd.random() * 0.8)) % H
        x = x0 + math.sin(t * 1.5 + i) * drift
        s = size * (0.6 + rnd.random() * 0.8)
        d.ellipse(P(x - s, y - s, x + s, y + s), fill=col)

def flames(d, x, base, w, h, t, seed=0):
    rnd = random.Random(seed)
    for i in range(int(w / 40)):
        fx = x - w / 2 + i * 40 + rnd.random() * 20
        fh = h * (0.5 + 0.5 * abs(math.sin(t * 5 + i * 1.7)))
        for col, k in (((230, 60, 30), 1.0), ((255, 150, 40), 0.7), ((255, 220, 110), 0.4)):
            d.polygon(P(fx - 30 * k, base, fx, base - fh * k, fx + 30 * k, base), fill=col)

def smoke(d, x, y, t, n=5, col=(70, 66, 70), big=1.0):
    for p in range(n):
        ph = (t * 0.25 + p / n) % 1
        r = (40 + ph * 160) * big
        d.ellipse(P(x - r - ph * 120, y - ph * 600 - r, x + r - ph * 120, y - ph * 600 + r), fill=col)

def deer(d, x, y, s, t, flip=-1):
    run = math.sin(t * 14 + x)
    c = (170, 110, 60)
    for lx, ph in ((-36, 0), (-20, 1), (24, 2), (40, 3)):
        sw = math.sin(t * 14 + ph * 1.6) * 16 * s
        line(d, [(x + lx * s, y + 10 * s), (x + lx * s + sw, y + 60 * s)], 7 * s)
    d.ellipse(P(x - 58 * s, y - 26 * s, x + 58 * s, y + 24 * s), fill=c, outline=INK, width=int(5 * s * S))
    hx = x + flip * 62 * s
    line(d, [(x + flip * 40 * s, y - 10 * s), (hx, y - 48 * s - run * 4)], 14 * s, c)
    d.ellipse(P(hx - 22 * s, y - 72 * s, hx + 22 * s, y - 38 * s), fill=c, outline=INK, width=int(4 * s * S))
    for a in (-1, 1):
        line(d, [(hx + a * 8 * s, y - 70 * s), (hx + a * 22 * s, y - 104 * s), (hx + a * 34 * s, y - 112 * s)], 4 * s, (110, 80, 50))
    d.ellipse(P(hx + flip * 8 * s - 4 * s, y - 60 * s, hx + flip * 8 * s + 4 * s, y - 52 * s), fill=INK)
    d.ellipse(P(x - flip * 58 * s - 10 * s, y - 24 * s, x - flip * 58 * s + 10 * s, y - 4 * s), fill=CREAM, outline=INK)

def truck(d, x, y, s=1.0, col=(80, 110, 160)):
    rr(d, (x - 150 * s, y - 70 * s, x + 150 * s, y + 10 * s), 14, fill=col, w=5)
    rr(d, (x - 40 * s, y - 140 * s, x + 110 * s, y - 64 * s), 14, fill=col, w=5)
    rr(d, (x + 10 * s, y - 128 * s, x + 96 * s, y - 76 * s), 6, fill=(170, 210, 230), w=4)
    for wx in (-90, 90):
        d.ellipse(P(x + wx * s - 36 * s, y - 26 * s, x + wx * s + 36 * s, y + 46 * s), fill=INK)
        d.ellipse(P(x + wx * s - 14 * s, y - 4 * s, x + wx * s + 14 * s, y + 24 * s), fill=(150, 150, 150))

def fishing_boat(d, x, y, s, tilt, t):
    a = math.radians(tilt)
    def R(px, py):
        return (x + (px * math.cos(a) - py * math.sin(a)) * s, y + (px * math.sin(a) + py * math.cos(a)) * s)
    hull = [R(-170, 0), R(170, 0), R(120, 80), R(-130, 80)]
    d.polygon(P(*[c for p in hull for c in p]), fill=(230, 230, 230), outline=INK, width=int(6 * S))
    stripe = [R(-160, 20), R(160, 20), R(150, 36), R(-150, 36)]
    d.polygon(P(*[c for p in stripe for c in p]), fill=(40, 110, 180))
    cab = [R(-40, 0), R(70, 0), R(70, -90), R(-40, -90)]
    d.polygon(P(*[c for p in cab for c in p]), fill=CREAM, outline=INK, width=int(5 * S))
    win = [R(-20, -70), R(50, -70), R(50, -35), R(-20, -35)]
    d.polygon(P(*[c for p in win for c in p]), fill=(255, 214, 120) if int(t * 3) % 2 else (90, 90, 110))
    mast = [R(-110, 0), R(-110, -170)]
    line(d, mast, 6)

def radio_unit(d, cx, cy, t, label, lit=True, sh=0):
    cx += sh
    rr(d, (cx - 300, cy - 200, cx + 300, cy + 200), 30, fill=(60, 64, 72), w=7)
    rr(d, (cx - 250, cy - 150, cx + 60, cy - 30), 14, fill=(120, 210, 150) if lit else (40, 50, 46), w=5)
    if lit:
        text_c(d, cx - 95, cy - 112, 'CH 16', 34, fill=INK)
        text_c(d, cx - 95, cy - 64, label, 38, fill=INK)
    for i in range(5):
        line(d, [(cx + 110, cy - 150 + i * 30), (cx + 260, cy - 150 + i * 30)], 8, (30, 32, 38))
    for i, kx in enumerate((-200, -80, 40)):
        d.ellipse(P(cx + kx - 40, cy + 40, cx + kx + 40, cy + 120), fill=(30, 32, 38), outline=INK, width=int(4 * S))
        line(d, [(cx + kx, cy + 80), (cx + kx + 26 * math.cos(t * 2 + i), cy + 80 + 26 * math.sin(t * 2 + i))], 5, CREAM)
    rr(d, (cx + 140, cy + 30, cx + 260, cy + 140), 18, fill=(200, 60, 50), w=5)
    line(d, [(cx - 240, cy - 200), (cx - 280, cy - 380)], 8)

# ---------------- scene drawing ----------------
def scene_frame(st, sc, base, t, T):
    img = base.copy()
    d = ImageDraw.Draw(img)
    k = sc['k']
    tt = t + sc['s']
    fire = st is stories.FIRE
    if st is stories.RUN and k in RUN_KINDS:
        img = run_scene(st, sc, img, k, t, tt)
        if sc.get('cap'):
            caption(ImageDraw.Draw(img), sc['cap'], sc['hi'], t=t)
        hud(ImageDraw.Draw(img), st['hudtitle'], sc.get('hud'))
        return img.reduce(S)
    if k in ('cabin', 'cabin_town', 'cabin_road', 'cabin_dusk'):
        if k == 'cabin_dusk':
            img = cabin_bg(0.5 + ease(t / 3) * 0.5, ease(t / 3) * 0.85); d = ImageDraw.Draw(img)
        smoke(d, 905, 700, tt, 3, (200, 200, 205), 0.4)
        if k != 'cabin':
            sign(d, 60, 1040, 'TOWN 30 MI')
        if k in ('cabin_road', 'cabin_dusk'):
            sign(d, 60, 1110, 'ONLY ROAD OUT', (160, 90, 40))
        rook(d, 520, 1620, 560, 'relieved' if k == 'cabin_dusk' else 'happy', tt, 'wave')
    elif k in ('rock', 'rock_land', 'rock_boat', 'rock_dusk'):
        if k == 'rock_dusk':
            img = sea_bg(0.5 + ease(t / 3) * 0.5, ease(t / 3) * 0.85); d = ImageDraw.Draw(img)
        night = ease(t / 3) * 0.85 if k == 'rock_dusk' else 0
        lighthouse(d, 560, 1250, 640, tt, True, night)
        wave_band(d, 1500, 14, tt, (40, 110, 170) if k != 'rock_dusk' else lc((40, 110, 170), (20, 34, 70), night))
        if k in ('rock_land', 'rock_boat', 'rock_dusk'):
            rr(d, (760, 860, 1040, 920), 20, fill=CREAM, w=5)
            text_c(d, 900, 890, '9 MILES TO LAND', 30)
        if k in ('rock_boat', 'rock_dusk'):
            rr(d, (60, 860, 400, 920), 20, fill=CREAM, w=5)
            text_c(d, 230, 890, 'SUPPLY BOAT: 1/MO', 28)
            fishing_boat(d, 120 + (t * 30), 1010, 0.4, 0, tt)
        rook(d, 300, 1240, 300, 'relieved' if k == 'rock_dusk' else 'happy', tt, 'wave')
    elif k in ('alarm', 'alert'):
        radial(img, (540, 1040), (60, 70, 110) if k == 'alarm' else (150, 40, 40), (16, 18, 32) if k == 'alarm' else (40, 10, 14), 900)
        d = ImageDraw.Draw(img)
        phone_frame(d, (30, 38, 64) if k == 'alarm' else (120, 30, 34))
        text_c(d, 540, 760, '6:00', 150, fill=CREAM)
        text_c(d, 540, 850, 'Thursday, August 14', 30, fill=CREAM, w=700)
        if k == 'alarm':
            shake = math.sin(t * 50) * 6
            rr(d, (340 + shake, 900, 740 + shake, 980), 22, fill=CREAM, w=0)
            text_c(d, 540 + shake, 940, 'Alarm · 6:00 AM', 34)
        else:
            k2 = ease(t / 0.3)
            yy = (1 - k2) * -60
            rr(d, (334, 900 + yy, 746, 1170 + yy), 26, fill=CREAM, w=0)
            text_c(d, 540, 950 + yy, '! EMERGENCY ALERT !', 32, fill=(200, 40, 40))
            msg = ['WILDFIRE WARNING.', 'EVACUATE NOW.', 'ALL ZONES NORTH', 'OF HWY 33.'] if fire else ['HURRICANE WARNING.', 'CATEGORY 4.', 'SEEK SHELTER', 'INLAND.']
            for i, s in enumerate(msg):
                text_c(d, 540, 1010 + i * 40 + yy, s, 32)
    elif k in ('map', 'safe'):
        if fire:
            grad(img, (60, 90, 70), (30, 50, 40), 0, H); d = ImageDraw.Draw(img)
            for x, b, h in ((120, 600, 140), (300, 520, 110), (880, 1300, 160), (980, 900, 120), (180, 1150, 130)):
                pine(d, x, b, h, (40, 80, 56))
            flames(d, 780, 760, 300, 140, tt, 2)
            smoke(d, 780, 640, tt, 4, (80, 70, 70), 0.8)
        else:
            grad(img, (40, 90, 140), (20, 50, 90), 0, H); d = ImageDraw.Draw(img)
            for i in range(4):
                a = tt * 2 + i * math.pi / 2
                d.arc(P(620 - 120 - i * 30, 600 - 120 - i * 30, 900 + 120 + i * 30, 880 + 120 + i * 30), math.degrees(a), math.degrees(a) + 120, fill=CREAM, width=int(10 * S))
            d.ellipse(P(730, 710, 790, 770), fill=CREAM, outline=INK, width=int(4 * S))
        prog = ease(t / 1.6) if k == 'map' else 1
        pts = curve((260, 1400), (300, 1000), (740, 780), 40)
        n = max(2, int(len(pts) * prog))
        for i in range(0, n - 1, 2):
            line(d, [pts[i], pts[i + 1]], 7, CREAM)
        if prog > 0.95:
            rr(d, (370, 1020, 650, 1090), 30, fill=CREAM, w=5)
            text_c(d, 510, 1055, '50 MILES' if fire else '200 MILES', 40)
        if fire:
            rr(d, (150, 1420, 260, 1500), 4, fill=LOG, w=5)
            d.polygon(P(140, 1425, 205, 1370, 270, 1425), fill=(90, 60, 50), outline=INK, width=int(5 * S))
        else:
            lighthouse(d, 200, 1500, 160, tt, False)
        rook(d, 380, 1560, 300, 'happy' if k == 'safe' else 'worried', tt, 'shrug' if k == 'safe' else 'down')
    elif k == 'deer':
        smoke(d, 900, 900, tt, 4, (110, 100, 100), 0.9)
        for i, (sx, sy, s) in enumerate(((1, 1330, 1.2), (0.6, 1420, 1.0), (0.2, 1360, 1.3))):
            x = 1200 - ((t * 520 + sx * 900) % 1500)
            jump = abs(math.sin(tt * 7 + i)) * 40
            deer(d, x, sy - jump, s, tt, -1)
        rook(d, 760, 1720, 480, 'worried', tt, 'down')
    elif k in ('ash', 'sky', 'wind'):
        if k == 'wind':
            for x, b, h in ((60, 1060, 300), (1020, 1060, 320)):
                pine(d, x, b, h, (60, 70, 46), sway=math.sin(tt * 4) * 18 + 30)
            flames(d, 540, 990, 1080, 150, tt, 4)
            smoke(d, 300, 900, tt, 5, (60, 50, 50), 1.2)
        particles(d, tt, 70 if k != 'sky' else 40, 7, (220, 215, 210), 140, 7, 60)
        if k == 'wind':
            for i in range(6):
                y = 600 + i * 150
                x = (t * 900 + i * 260) % (W + 400) - 200
                line(d, curve((x, y), (x + 120, y - 30), (x + 260, y)), 6, CREAM)
        kind = {'ash': 'worried', 'sky': 'scared', 'wind': 'scared'}[k]
        rook(d, 540, 1720, 520, kind, tt, 'up' if k != 'ash' else 'down', shake=2 if k == 'wind' else 0)
    elif k == 'gulls':
        lighthouse(d, 760, 1300, 600, tt, False)
        wave_band(d, 1480, 26, tt, (40, 100, 150), 0, 2.5)
        f = 1 - ease(t / 1.8)
        rnd = random.Random(5)
        for i in range(8):
            gx = 100 + rnd.random() * 900 + t * 300 * (1 + rnd.random())
            gy = 400 + rnd.random() * 300 - t * 200
            if f > 0.05:
                line(d, [(gx - 30, gy), (gx - 10, gy - 14 * f - 4), (gx, gy), (gx + 10, gy - 14 * f - 4), (gx + 30, gy)], 5)
        fx, fy = 380 + math.sin(tt * 2) * 60, 500 + t * 160
        d.ellipse(P(fx - 14, fy - 40, fx + 14, fy + 40), fill=CREAM, outline=INK, width=int(3 * S))
        rook(d, 330, 1260, 330, 'worried', tt, 'point')
    elif k == 'waves':
        img = sea_bg(0.2, 0.2, 0.6); d = ImageDraw.Draw(img)
        lighthouse(d, 560, 1250, 640, tt, False)
        surge = abs(math.sin(tt * 1.6))
        d.polygon(P(-40, 1600, 200, 1600 - surge * 480, 360, 1180 - surge * 200, 420, 1600), fill=(70, 130, 170))
        particles(d, tt, 30, 3, CREAM, -400, 10, 30)
        wave_band(d, 1420 - surge * 120, 40, tt, (40, 90, 130), 0, 3)
        rook(d, 840, 1260, 300, 'scared', tt, 'up', shake=2)
    elif k in ('storm', 'stormhit'):
        img = sea_bg(0, 0.6, 1.0); d = ImageDraw.Draw(img)
        if k == 'storm':
            cx, cy = 540, 700
            for i in range(5):
                a = tt * 1.2 + i * 1.256
                d.arc(P(cx - 380 + i * 40, cy - 380 + i * 40, cx + 380 - i * 40, cy + 380 - i * 40), math.degrees(a), math.degrees(a) + 160, fill=(150, 160, 175), width=int(24 * S))
            d.ellipse(P(cx - 50, cy - 50, cx + 50, cy + 50), fill=(30, 34, 44))
        lighthouse(d, 560, 1250, 640, tt, True, 0.6)
        wave_band(d, 1420, 46, tt, (30, 60, 80), 0, 3.5)
        rain(d, tt, 110 if k == 'stormhit' else 60)
        if k == 'stormhit' and (tt * 1.3) % 1 < 0.12:
            line(d, [(820, 120), (760, 420), (840, 460), (740, 860)], 14, (255, 250, 200))
            d.rectangle([0, 0, 4, 4])
        if k == 'stormhit':
            rook(d, 280, 1240, 300, 'scared', tt, 'up', shake=3)
    elif k in ('check', 'gas', 'hose', 'fuel', 'boat'):
        for x in range(0, W, 120):
            d.rectangle(P(x, 0, x + 116, H), fill=(110, 70, 46) if (x // 120) % 2 else (122, 78, 52))
        if k == 'check':
            rook(d, 540, 1500, 620, 'determined', tt, 'fists')
        else:
            first = ('HALF A TANK', gas_icon) if fire else ('1 NIGHT OF FUEL', fuel_icon)
            second = ('1 GARDEN HOSE', hose_icon) if fire else ('1 TINY BOAT', boat_icon)
            card(d, 70 if k in ('hose', 'boat') else 320, 560, 440, 400, first[0], first[1], t + (5 if k in ('hose', 'boat') else 0))
            if k in ('hose', 'boat'):
                card(d, 570, 560, 440, 400, second[0], second[1], t)
            rook(d, 540, 1780, 420, 'determined', tt, 'fists')
    elif k in ('ring', 'answer'):
        who = st['caller']
        if fire:
            radial(img, (540, 1040), (40, 140, 90) if k == 'ring' else (50, 80, 150), (12, 18, 24), 900)
            d = ImageDraw.Draw(img)
            sh = math.sin(t * 60) * 8 if k == 'ring' else 0
            phone_frame(d, (30, 36, 52), sh)
            avatar(d, 540 + sh, 780, 80, who)
            text_c(d, 540 + sh, 930, who, 52, fill=CREAM)
            if k == 'ring':
                text_c(d, 540 + sh, 985, 'incoming call…', 30, fill=(200, 200, 210), w=700)
                d.ellipse(P(380 + sh, 1300, 470 + sh, 1390), fill=(225, 70, 60))
                d.ellipse(P(610 + sh, 1300, 700 + sh, 1390), fill=GREEN)
            else:
                text_c(d, 540, 985, f'00:0{min(int(t), 9)}', 30, fill=(200, 200, 210), w=700)
                for i in range(13):
                    hgt = 20 + abs(math.sin(tt * 8 + i * 1.3)) * 70
                    rr(d, (392 + i * 23, 1120 - hgt / 2, 404 + i * 23, 1120 + hgt / 2), 6, fill=(110, 180, 240), outline=None)
                d.ellipse(P(495, 1300, 585, 1390), fill=(225, 70, 60))
        else:
            grad(img, (60, 50, 44), (30, 24, 22), 0, H); d = ImageDraw.Draw(img)
            sh = math.sin(t * 60) * 6 if k == 'ring' else 0
            radio_unit(d, 540, 1000, tt, 'DAD' if k == 'answer' else '???', True, sh)
            for p in range(3):
                ph = (tt * 1.2 + p / 3) % 1
                d.arc(P(540 - 200 - ph * 260, 1000 - 200 - ph * 260, 540 + 200 + ph * 260, 1000 + 200 + ph * 260), 300, 360, fill=lc(CREAM, (40, 32, 28), ph), width=int(6 * S))
            if k == 'answer':
                avatar(d, 540, 640, 90, who)
            rook(d, 860, 1640, 380, 'worried' if k == 'ring' else 'scared', tt, 'down')
    elif k == 'trapped':
        if fire:
            img = cabin_bg(0, 0, 0.7); d = ImageDraw.Draw(img)
            truck(d, 540, 1450, 1.4, (90, 120, 170))
            for p in range(3):
                ph = (tt * 0.6 + p / 3) % 1
                d.ellipse(P(700 + ph * 60 - 30 - ph * 40, 1320 - ph * 300 - 30 - ph * 40, 700 + ph * 60 + 30 + ph * 40, 1320 - ph * 300 + 30 + ph * 40), fill=(90, 86, 90))
            grandma(d, 250, 1640, 380, 'scared', tt, 'phone')
        else:
            img = sea_bg(0, 0.8, 1.0); d = ImageDraw.Draw(img)
            wave_band(d, 1250, 50, tt, (26, 50, 70), 0, 3)
            fishing_boat(d, 540, 1230 + math.sin(tt * 3) * 20, 1.8, 18 + math.sin(tt * 2) * 6, tt)
            wave_band(d, 1330, 60, tt, (30, 60, 84), 1.5, 3.4)
            rain(d, tt, 90)
            rr(d, (360, 1600, 720, 1680), 30, fill=CREAM, w=5)
            text_c(d, 540, 1640, '2 MILES OUT', 44)
    elif k == 'mountain':
        img = cabin_bg(0, 0, 1.0); d = ImageDraw.Draw(img)
        d.polygon(P(-100, 1600, 540, 560, 1180, 1600), fill=(80, 56, 46), outline=INK, width=int(6 * S))
        line(d, curve((540, 1700), (200, 1200), (560, 800), 30), 14, (200, 165, 115))
        rr(d, (520, 760, 620, 840), 4, fill=CREAM, w=5)
        d.polygon(P(505, 770, 570, 720, 635, 770), fill=(140, 80, 60), outline=INK, width=int(4 * S))
        prog = min(1, t / 3)
        flames(d, 820, 900 + (1 - prog) * 100, 360, 200, tt, 9)
        smoke(d, 860, 700, tt, 5, (50, 40, 40), 1.3)
        rr(d, (420, 860, 720, 920), 24, fill=CREAM, w=5)
        text_c(d, 570, 890, "GRANDMA'S", 34)
    elif k == 'rocks':
        img = sea_bg(0, 1.0, 1.0); d = ImageDraw.Draw(img)
        for x, h in ((140, 260), (330, 380), (560, 300), (790, 420), (970, 280)):
            d.polygon(P(x - 110, 1500, x - 30, 1500 - h, x + 20, 1500 - h * 0.8, x + 100, 1500), fill=(40, 40, 48), outline=INK, width=int(5 * S))
        wave_band(d, 1460, 30, tt, (20, 34, 52), 0, 3)
        fishing_boat(d, 540 + math.sin(tt) * 80, 900, 0.6, math.sin(tt * 2) * 10, tt)
        rain(d, tt, 90, 3, (120, 130, 150))
    elif k == 'please':
        if fire:
            img = cabin_bg(0, 0, 1.0); d = ImageDraw.Draw(img)
            flames(d, 540, 1000, 1080, 180, tt, 11)
            particles(d, tt, 50, 8, (255, 170, 80), -200, 6, 40)
            grandma(d, 540, 1700, 560, 'scared', tt, 'phone', shake=2)
        else:
            img = sea_bg(0, 0.8, 1.0); d = ImageDraw.Draw(img)
            wave_band(d, 1350, 60, tt, (28, 56, 80), 0, 3.4)
            dad(d, 540, 1640 + math.sin(tt * 3) * 20, 560, 'scared', tt, 'phone', shake=2)
            wave_band(d, 1560, 50, tt, (34, 66, 92), 2, 3.8)
            rain(d, tt, 100)
    elif k == 'dead':
        if fire:
            radial(img, (540, 1040), (150, 30, 34), (20, 6, 8), 900); d = ImageDraw.Draw(img)
            phone_frame(d, (110, 24, 28))
            avatar(d, 540, 780, 80, 'GRANDMA')
            text_c(d, 540, 930, 'GRANDMA', 52, fill=CREAM)
            text_c(d, 540, 1010, 'CALL FAILED', 64, fill=(255, 110, 90))
            text_c(d, 540, 1075, 'No Service', 30, fill=CREAM, w=700)
            line(d, [(450, 1190), (640, 1310)], 8, (255, 90, 70))
        else:
            grad(img, (40, 30, 30), (16, 12, 12), 0, H); d = ImageDraw.Draw(img)
            radio_unit(d, 540, 1000, tt, '', lit=False)
            rnd = random.Random(int(tt * 20))
            for i in range(300):
                x, y = 300 + rnd.random() * 300, 860 + rnd.random() * 110
                d.rectangle(P(x, y, x + 4, y + 4), fill=(140, 150, 140))
            text_c(d, 540, 1300, '...static...', 46, fill=(200, 200, 200), w=700)
    elif k == 'choice':
        grad(img, (40, 26, 22), (70, 36, 26), 0, H); d = ImageDraw.Draw(img)
        text_c(d, 540, 420, 'WHAT DO YOU DO?', 96, fill=CREAM, stroke=8)
        rook(d, 540, 900, 380, 'determined', tt, 'fists')
        (la, ta, sa), (lb, tb, sbb) = st['choice']
        tA, tB, tC = sc['tA'], sc['tB'], sc['tC']
        for (lab, title, sub, col, tc, ts) in ((la, ta, sa, GREEN, (16, 48, 31), tA), (lb, tb, sbb, ORANGE, (43, 14, 2), tB)):
            if t > ts:
                kk = ease((t - ts) / 0.3)
                y0 = (1000 if lab == 'A' else 1230) + (1 - kk) * 60
                rr(d, (110, y0, 970, y0 + 190), 34, fill=col, outline=CREAM, w=8)
                d.ellipse(P(145, y0 + 40, 255, y0 + 150), fill=CREAM, outline=INK, width=int(5 * S))
                text_c(d, 200, y0 + 98, lab, 80, fill=INK)
                fs = 56 if len(title) <= 18 else 48
                d.text((290 * S, (y0 + 78) * S), title, font=font(fs), fill=tc, anchor='lm')
                d.text((292 * S, (y0 + 136) * S), sub, font=font(34, 700), fill=tc, anchor='lm')
        if t > tC:
            pulse = 1 + math.sin(tt * 6) * 0.03
            text_c(d, 540, 1550, 'COMMENT  A  OR  B', 72 * pulse, fill=GOLD, stroke=7)
            text_c(d, 540, 1635, 'Most votes decides Pt. 2', 38, fill=CREAM, w=700)
    if sc.get('cap'):
        caption(d, sc['cap'], sc['hi'], t=t)
    hud(d, st['hudtitle'], sc.get('hud'))
    return img.reduce(S)

# ---------------- ON THE RUN (prison break) ----------------
RUN_KINDS = {'wall', 'cell', 'fence', 'sirens', 'alarm', 'search', 'map', 'safe', 'roadblock', 'heli', 'news', 'reward',
             'jacket', 'cash', 'ring', 'answer', 'trapped', 'cophouse', 'copcar'}

def night_sky(img, top=(14, 18, 36), bot=(40, 44, 70), y1=1100):
    grad(img, top, bot, 0, y1)
    d = ImageDraw.Draw(img)
    rnd = random.Random(4)
    for i in range(40):
        x, y = rnd.random() * W, rnd.random() * 800
        d.ellipse(P(x - 2, y - 2, x + 2, y + 2), fill=(220, 220, 240))
    d.ellipse(P(820, 520, 920, 620), fill=(240, 236, 220))
    return d

def prison_wall(d, y=1100, tt=0):
    d.rectangle(P(0, y - 420, W, y), fill=(120, 118, 124), outline=INK, width=int(6 * S))
    for yy in range(int(y - 380), int(y), 60):
        for xx in range(-40 + (yy // 60 % 2) * 60, W, 120):
            d.rectangle(P(xx, yy, xx + 116, yy + 56), outline=(96, 94, 100), width=int(3 * S))
    for xx in range(0, W + 40, 40):
        line(d, [(xx, y - 440), (xx + 20, y - 460), (xx + 40, y - 440)], 4, (180, 180, 190))
    rr(d, (840, y - 760, 980, y - 420), 6, fill=(100, 98, 104), w=6)
    rr(d, (810, y - 820, 1010, y - 740), 6, fill=(80, 78, 86), w=6)

def siren_light(img, tt, strength=1.0):
    on = int(tt * 4) % 2
    col = (200, 40, 50) if on else (40, 80, 220)
    d = ImageDraw.Draw(img)
    for i in range(10, 0, -1):
        r = 140 * i
        x = 160 if on else 920
        c = lc((20, 20, 30), col, strength * (1 - i / 10) * 0.8)
        d.ellipse(P(x - r, 300 - r, x + r, 300 + r), fill=c)
    return d

def cop_car(d, x, y, s, tt, flip=1):
    rr(d, (x - 190 * s, y - 80 * s, x + 190 * s, y + 10 * s), 20, fill=CREAM, w=5)
    rr(d, (x - 110 * s, y - 150 * s, x + 90 * s, y - 74 * s), 18, fill=(30, 34, 44), w=5)
    d.rectangle(P(x - 190 * s, y - 50 * s, x + 190 * s, y - 20 * s), fill=(30, 34, 44))
    on = int(tt * 4) % 2
    rr(d, (x - 50 * s, y - 175 * s, x - 2 * s, y - 150 * s), 6, fill=(230, 50, 50) if on else (110, 30, 30), w=3)
    rr(d, (x + 2 * s, y - 175 * s, x + 50 * s, y - 150 * s), 6, fill=(60, 110, 255) if not on else (30, 40, 110), w=3)
    for wx in (-115, 115):
        d.ellipse(P(x + wx * s - 40 * s, y - 30 * s, x + wx * s + 40 * s, y + 50 * s), fill=INK)
        d.ellipse(P(x + wx * s - 16 * s, y - 6 * s, x + wx * s + 16 * s, y + 26 * s), fill=(150, 150, 150))
    hx = x + flip * 185 * s
    d.ellipse(P(hx - 18 * s, y - 60 * s, hx + 18 * s, y - 30 * s), fill=(255, 240, 170))

def dog(d, x, y, s, tt):
    c = (40, 34, 30)
    for lx, ph in ((-30, 0), (-14, 1), (20, 2), (34, 3)):
        sw = math.sin(tt * 12 + ph * 1.6) * 12 * s
        line(d, [(x + lx * s, y), (x + lx * s + sw, y + 40 * s)], 7 * s, c)
    d.ellipse(P(x - 46 * s, y - 22 * s, x + 46 * s, y + 14 * s), fill=c)
    d.ellipse(P(x + 30 * s, y - 50 * s, x + 70 * s, y - 14 * s), fill=c)
    d.polygon(P(x + 60 * s, y - 34 * s, x + 90 * s, y - 26 * s, x + 64 * s, y - 18 * s), fill=c)
    d.polygon(P(x + 36 * s, y - 46 * s, x + 44 * s, y - 70 * s, x + 52 * s, y - 46 * s), fill=c)
    line(d, [(x - 44 * s, y - 14 * s), (x - 70 * s, y - 40 * s)], 6 * s, c)
    d.ellipse(P(x + 52 * s, y - 40 * s, x + 58 * s, y - 34 * s), fill=(255, 220, 120))

def tv(d, img, tt):
    d.rectangle(P(0, 1300, W, H), fill=(90, 60, 44))
    rr(d, (90, 560, 990, 1180), 30, fill=(30, 30, 36), w=8)
    rr(d, (130, 600, 950, 1140), 14, fill=(40, 70, 120), outline=None)
    rr(d, (390, 640, 690, 990), 10, fill=(220, 210, 190), w=5)
    for yy in range(680, 990, 40):
        line(d, [(392, yy), (688, yy)], 2, (170, 160, 150))
    rook(d, 540, 1100, 440, 'sad', tt, 'down', num='4471')
    d.rectangle(P(130, 1020, 950, 1140), fill=(200, 40, 40))
    text_c(d, 540, 1056, 'BREAKING NEWS', 40, fill=CREAM)
    text_c(d, 540, 1104, 'ESCAPED INMATE #4471', 34, fill=CREAM, w=700)
    line(d, [(540, 1190), (540, 1300)], 14)
    rr(d, (380, 1290, 700, 1320), 8, fill=(30, 30, 36), w=4)

def poster(d, tt):
    for x in range(0, W, 120):
        d.rectangle(P(x, 0, x + 116, H), fill=(130, 120, 110) if (x // 120) % 2 else (140, 130, 120))
    rr(d, (170, 520, 910, 1500), 8, fill=(240, 222, 180), w=7)
    text_c(d, 540, 610, 'WANTED', 120, fill=(150, 40, 30))
    rr(d, (330, 690, 750, 1110), 6, fill=(220, 206, 170), w=5)
    rook(d, 540, 1220, 480, 'determined', tt, 'down', num='4471')
    d.rectangle(P(175, 1113, 905, 1495), fill=(240, 222, 180))
    text_c(d, 540, 1190, 'REWARD', 64, fill=INK)
    text_c(d, 540, 1300, '$50,000', 130, fill=(150, 40, 30))
    text_c(d, 540, 1420, 'ESCAPED INMATE #4471', 36, fill=INK, w=700)
    for px, py in ((200, 550), (880, 550), (200, 1470), (880, 1470)):
        d.ellipse(P(px - 12, py - 12, px + 12, py + 12), fill=(200, 60, 50), outline=INK)

def payphone(d, x, y, s=1.0):
    rr(d, (x - 120 * s, y - 300 * s, x + 120 * s, y + 80 * s), 14, fill=(160, 166, 176), w=6)
    rr(d, (x - 90 * s, y - 270 * s, x + 90 * s, y - 220 * s), 6, fill=(40, 90, 170), w=4)
    text_c(d, x, y - 245 * s, 'PHONE', 30 * s, fill=CREAM)
    for r_ in range(4):
        for c_ in range(3):
            bx, by = x - 50 * s + c_ * 50 * s, y - 160 * s + r_ * 50 * s
            rr(d, (bx - 18 * s, by - 18 * s, bx + 18 * s, by + 18 * s), 6, fill=CREAM, w=3)
    rr(d, (x - 150 * s, y - 220 * s, x - 110 * s, y - 60 * s), 16, fill=INK, outline=None)
    line(d, curve((x - 130 * s, y - 60 * s), (x - 150 * s, y + 40 * s), (x - 80 * s, y + 40 * s)), 5 * s)
    line(d, [(x, y + 80 * s), (x, y + 420 * s)], 16 * s, (120, 124, 132))

def street(img, night=True):
    if night:
        d = night_sky(img, (14, 18, 36), (50, 46, 70), 1200)
    else:
        grad(img, (250, 190, 140), (255, 230, 190), 0, 1200); d = ImageDraw.Draw(img)
    for bx, bh in ((0, 420), (220, 300), (700, 380), (900, 460)):
        d.rectangle(P(bx, 1200 - bh, bx + 200, 1200), fill=(40, 40, 56) if night else (170, 140, 130), outline=INK, width=int(4 * S))
        for wy in range(int(1200 - bh + 40), 1160, 80):
            for wx in range(bx + 30, bx + 180, 60):
                d.rectangle(P(wx, wy, wx + 30, wy + 40), fill=(255, 214, 120) if (wx * 7 + wy) % 5 == 0 else ((60, 60, 80) if night else (120, 100, 100)))
    d.rectangle(P(0, 1200, W, H), fill=(60, 60, 70) if night else (120, 116, 118))
    for i in range(6):
        line(d, [(i * 200 + 40, 1560), (i * 200 + 140, 1560)], 10, GOLD)
    return d

def run_scene(st, sc, img, k, t, tt):
    d = ImageDraw.Draw(img)
    if k in ('wall', 'fence', 'sirens'):
        d = night_sky(img)
        if k == 'sirens':
            d = siren_light(img, tt, 0.6)
        prison_wall(d, 1150, tt)
        d.rectangle(P(0, 1150, W, H), fill=(50, 60, 50))
        if k == 'fence':
            for xx in range(0, W + 60, 60):
                line(d, [(xx, 1250), (xx + 120, 1700)], 3, (170, 170, 180))
                line(d, [(xx + 120, 1250), (xx, 1700)], 3, (170, 170, 180))
            line(d, [(0, 1250), (W, 1250)], 8, (150, 150, 160))
            d.ellipse(P(380, 1460, 640, 1720), fill=(50, 60, 50))
        if k == 'sirens':
            for i, x in enumerate((120, 960)):
                cop_car(d, x, 1380, 0.85, tt + i * 0.25, 1 if i == 0 else -1)
        run_x = 540 if k != 'wall' else 300 + ease(t / 2) * 300
        con(d, run_x, 1820, 560, 'scared' if k != 'wall' else 'determined', tt, 'up' if k == 'sirens' else 'fists', shake=2 if k == 'sirens' else 0)
    elif k == 'cell':
        grad(img, (70, 70, 80), (40, 40, 50), 0, H); d = ImageDraw.Draw(img)
        d.rectangle(P(0, 1450, W, H), fill=(60, 60, 66))
        n = min(60, int(10 + t * 30))
        for i in range(n):
            gx, gy = 120 + (i % 50 // 5) * 80 + (i % 5) * 12, 560 + (i // 50) * 90
            if i % 5 == 4:
                line(d, [(gx - 54, gy + 10), (gx - 2, gy + 56)], 4, CREAM)
            else:
                line(d, [(gx, gy), (gx, gy + 64)], 4, CREAM)
        rr(d, (690, 1180, 1000, 1300), 10, fill=(120, 110, 100), w=5)
        con(d, 520, 1700, 600, 'sad', tt, 'down')
        for xx in range(40, W, 110):
            d.rectangle(P(xx, 0, xx + 26, H), fill=(80, 84, 92), outline=INK, width=int(4 * S))
        d.rectangle(P(0, 440, W, 476), fill=(80, 84, 92), outline=INK, width=int(4 * S))
    elif k in ('alarm', 'search'):
        d = night_sky(img, (20, 10, 14), (40, 20, 26))
        for i, (x, h) in enumerate(((60, 300), (200, 360), (880, 330), (1020, 280), (520, 240))):
            pine(d, x, 1150, h, (20, 40, 30))
        d.rectangle(P(0, 1150, W, H), fill=(24, 36, 28))
        for j in range(2):
            a = math.sin(tt * 1.3 + j * 2) * 0.6
            bx = 540 + j * 200 - 100
            ex = bx + math.sin(a) * 900
            d.polygon(P(bx, 0, ex - 160, 1650, ex + 160, 1650), fill=lc((24, 36, 28), (255, 245, 190), 0.2))
        if k == 'alarm':
            on = int(tt * 5) % 2
            d.ellipse(P(440, 520, 640, 720), fill=(255, 40, 40) if on else (120, 20, 20), outline=INK, width=int(6 * S))
            text_c(d, 540, 800, 'WEEE-OOO', 70, fill=CREAM, stroke=6)
            con(d, 540, 1800, 520, 'scared', tt, 'up', shake=2)
        else:
            for i in range(3):
                x = -200 + ((t * 260 + i * 170) % 1400)
                dog(d, x, 1500 + i * 40, 1.6, tt + i)
            con(d, 820, 1780, 440, 'scared', tt, 'down', shake=1)
    elif k in ('map', 'safe'):
        grad(img, (30, 40, 40), (16, 24, 24), 0, H); d = ImageDraw.Draw(img)
        for x, b, h in ((120, 600, 140), (300, 520, 110), (880, 1300, 160), (980, 900, 120), (180, 1150, 130), (600, 1250, 140)):
            pine(d, x, b, h, (30, 56, 42))
        d.polygon(P(560, 560, 1080, 420, 1080, 520, 600, 640), fill=(80, 80, 90), outline=INK)
        line(d, [(620, 560), (1080, 450)], 4, GOLD)
        prog = ease(t / 1.6) if k == 'map' else 1
        pts = curve((260, 1400), (300, 1000), (760, 560), 40)
        n = max(2, int(len(pts) * prog))
        for i in range(0, n - 1, 2):
            line(d, [pts[i], pts[i + 1]], 7, CREAM)
        if prog > 0.95:
            rr(d, (380, 1020, 640, 1090), 30, fill=CREAM, w=5)
            text_c(d, 510, 1055, '1 MILE', 40)
        rr(d, (700, 640, 980, 700), 14, fill=(46, 120, 80), w=5)
        text_c(d, 840, 670, 'HIGHWAY 9', 32, fill=CREAM)
        con(d, 380, 1600, 340, 'happy' if k == 'safe' else 'worried', tt, 'shrug' if k == 'safe' else 'down')
    elif k == 'roadblock':
        d = street(img, False)
        for i, x in enumerate((230, 850)):
            cop_car(d, x, 1500, 0.85, tt + i * 0.3, 1 if i == 0 else -1)
        for bx in (420, 560):
            rr(d, (bx, 1440, bx + 160, 1480), 6, fill=(255, 140, 40), w=4)
            line(d, [(bx + 20, 1480), (bx + 10, 1560)], 6)
            line(d, [(bx + 140, 1480), (bx + 150, 1560)], 6)
        rr(d, (330, 1240, 750, 1310), 20, fill=CREAM, w=5)
        text_c(d, 540, 1275, 'ROAD CLOSED', 40, fill=(200, 40, 40))
        con(d, 540, 1900, 300, 'worried', tt, 'down')
    elif k == 'heli':
        grad(img, (250, 180, 130), (255, 225, 190), 0, H); d = ImageDraw.Draw(img)
        for x, b, h in ((60, 1300, 300), (1020, 1320, 320), (200, 1260, 220), (880, 1250, 240)):
            pine(d, x, b, h, (60, 90, 60))
        d.rectangle(P(0, 1300, W, H), fill=(110, 130, 80))
        hx = 540 + math.sin(tt * 0.8) * 200
        d.polygon(P(hx, 760, hx - 260, 1800, hx + 260, 1800), fill=lc((110, 130, 80), (255, 250, 210), 0.45))
        rr(d, (hx - 150, 600, hx + 120, 760), 70, fill=(40, 44, 56), w=6)
        rr(d, (hx - 80, 620, hx + 30, 700), 30, fill=(150, 200, 230), w=4)
        line(d, [(hx + 100, 680), (hx + 330, 650)], 16, (40, 44, 56))
        line(d, [(hx - 60, 600), (hx - 60, 570)], 8)
        wv = math.cos(tt * 30) * 280
        line(d, [(hx - 60 - wv, 565), (hx - 60 + wv, 565)], 10)
        for xx in (-80, 60):
            line(d, [(hx + xx, 760), (hx + xx, 790)], 6)
        line(d, [(hx - 130, 790), (hx + 110, 790)], 8)
        con(d, 540, 1780, 460, 'scared', tt, 'up', shake=2)
    elif k == 'news':
        grad(img, (70, 50, 40), (40, 28, 22), 0, H); d = ImageDraw.Draw(img)
        tv(d, img, tt)
    elif k == 'reward':
        poster(d, tt)
    elif k in ('jacket', 'cash'):
        for x in range(0, W, 120):
            d.rectangle(P(x, 0, x + 116, H), fill=(60, 60, 70) if (x // 120) % 2 else (70, 70, 80))
        def jacket_icon(dd, x, y):
            dd.polygon(P(x - 90, y - 60, x - 30, y - 80, x, y - 50, x + 30, y - 80, x + 90, y - 60, x + 110, y + 60, x - 110, y + 60), fill=(120, 90, 60), outline=INK, width=int(5 * S))
            line(dd, [(x, y - 50), (x, y + 60)], 5)
        def cash_icon(dd, x, y):
            for i in range(3):
                rr(dd, (x - 110 + i * 14, y - 50 + i * 10, x + 70 + i * 14, y + 30 + i * 10), 8, fill=(120, 190, 120), w=4)
            text_c(dd, x + 8, y + 10, '$6', 50, fill=(30, 80, 40))
        card(d, 70 if k == 'cash' else 320, 560, 440, 400, 'STOLEN JACKET', jacket_icon, t + (5 if k == 'cash' else 0))
        if k == 'cash':
            card(d, 570, 560, 440, 400, '$6 CASH', cash_icon, t)
        con(d, 540, 1780, 420, 'determined', tt, 'fists')
    elif k in ('ring', 'answer', 'copcar'):
        d = street(img, True)
        payphone(d, 300, 1300, 1.2)
        if k == 'copcar':
            cop_car(d, 1400 - ease(t / 2.2) * 560, 1500, 1.1, tt, -1)
        if k == 'answer':
            avatar(d, 760, 760, 110, 'SISTER')
            for p in range(3):
                ph = (tt * 1.2 + p / 3) % 1
                d.arc(P(760 - 140 - ph * 80, 760 - 140 - ph * 80, 760 + 140 + ph * 80, 760 + 140 + ph * 80), 200, 340, fill=lc(CREAM, (40, 40, 60), ph), width=int(5 * S))
        con(d, 560, 1820, 460, {'ring': 'worried', 'answer': 'relieved', 'copcar': 'scared'}[k], tt,
            'phone' if k != 'ring' else 'point', shake=2 if k == 'copcar' else 0)
    elif k == 'trapped':
        grad(img, (60, 50, 70), (30, 26, 36), 0, H); d = ImageDraw.Draw(img)
        d.rectangle(P(0, 1400, W, H), fill=(90, 70, 60))
        rr(d, (560, 900, 900, 1150), 10, fill=(240, 200, 120), w=6)
        text_c(d, 730, 990, 'PROOF', 54, fill=(150, 40, 30))
        for i in range(3):
            line(d, [(600, 1050 + i * 28), (860, 1050 + i * 28)], 4, (170, 140, 90))
        sister(d, 360, 1700, 560, 'determined', tt, 'point')
    elif k == 'cophouse':
        d = night_sky(img, (14, 18, 36), (40, 44, 70), 1200)
        d = siren_light(img, tt, 0.5)
        d.rectangle(P(0, 1200, W, H), fill=(40, 56, 44))
        rr(d, (300, 860, 780, 1210), 6, fill=(200, 180, 160), w=6)
        d.polygon(P(270, 870, 540, 680, 810, 870), fill=(120, 70, 60), outline=INK, width=int(6 * S))
        for wx in (350, 640):
            rr(d, (wx, 920, wx + 90, 1010), 4, fill=(255, 214, 120), w=4)
        rr(d, (490, 1060, 590, 1210), 4, fill=(110, 70, 44), w=5)
        for i, x in enumerate((200, 880)):
            cop_car(d, x, 1500, 0.9, tt + i * 0.25, 1 if i == 0 else -1)
        rr(d, (330, 1640, 750, 1710), 24, fill=CREAM, w=5)
        text_c(d, 540, 1675, "SISTER'S HOUSE", 40)
    return img


def build_scenes(st):
    tm = json.load(open(f"{st['slug']}-times.json"))
    times, total = tm['times'], tm['total']
    lines = st['lines']
    scenes = []
    nchoice = sum(1 for l in lines if l[1] is None)
    first_choice = len(lines) - nchoice
    for i in range(first_choice):
        txt, kind, hi, hudl = lines[i]
        s = 0.0 if i == 0 else times[i][0] - 0.12
        e = times[i + 1][0] - 0.12
        scenes.append(dict(s=s, e=e, k=kind, cap=stories.cap_text(txt), hi=hi, hud=hudl))
    cs = times[first_choice][0] - 0.12
    scenes.append(dict(s=cs, e=total, k='choice', cap=None, hi=(), hud=lines[-1][3],
                       tA=times[first_choice + 1][0] - cs, tB=times[first_choice + 2][0] - cs, tC=times[first_choice + 3][0] - cs))
    return scenes

def base_bg(st, sc):
    k = sc['k']
    if k.startswith('cabin') or k in ('deer', 'ash', 'sky', 'wind'):
        fire = {'deer': 0.3, 'ash': 0.5, 'sky': 0.9, 'wind': 1.0}.get(k, 0)
        dusk = 0.15 * ('cabin_town' == k) + 0.3 * ('cabin_road' == k)
        return cabin_bg(dusk, 0, fire)
    if k.startswith('rock') or k == 'gulls':
        return sea_bg(0.2 if k == 'gulls' else 0.15 * (k == 'rock_land') + 0.3 * (k == 'rock_boat'), 0, 0.3 if k == 'gulls' else 0)
    return Image.new('RGB', (W * S, H * S), (20, 16, 20))

def render(args):
    name, i, outdir = args
    st = getattr(stories, name)
    sc = build_scenes(st)[i]
    bg = base_bg(st, sc)
    n = round(sc['e'] * FPS) - round(sc['s'] * FPS)
    tmp = f'{outdir}/s{i:02d}.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for f in range(n):
        p.stdin.write(scene_frame(st, sc, bg, f / FPS, n / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.rename(tmp, f'{outdir}/s{i:02d}.mp4')

if __name__ == '__main__':
    name, mode = sys.argv[1], sys.argv[2]
    st = getattr(stories, name)
    scenes = build_scenes(st)
    outdir = f"/tmp/{st['slug']}"
    os.makedirs(outdir, exist_ok=True)
    if mode == 'test':
        ims = []
        for i, sc in enumerate(scenes):
            tt = min(1.0, (sc['e'] - sc['s']) * 0.6) if sc['k'] != 'choice' else sc['tC'] + 0.5
            ims.append(scene_frame(st, sc, base_bg(st, sc), tt, sc['e'] - sc['s']).resize((270, 480)))
        cols = 6
        rows = (len(ims) + cols - 1) // cols
        sheet = Image.new('RGB', (270 * cols, 480 * rows), 'white')
        for j, im in enumerate(ims):
            sheet.paste(im, ((j % cols) * 270, (j // cols) * 480))
        sheet.save(f'{outdir}/sheet.jpg', quality=85)
        print(f'{outdir}/sheet.jpg', len(scenes))
    else:
        from multiprocessing import Pool
        with Pool(2) as pool:
            pool.map(render, [(name, i, outdir) for i in range(len(scenes))])
        print('done')
