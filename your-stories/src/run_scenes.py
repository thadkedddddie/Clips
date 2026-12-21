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
