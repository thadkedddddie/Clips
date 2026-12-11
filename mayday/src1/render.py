import sys, json, math, random, subprocess
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
ST = json.load(open('/home/claude/may/vo_times.json'))
st = [a for a, b in ST]
en = [b for a, b in ST]
END = ST[-1][1] + 2.6

WHITE = (255, 255, 255); BLACK = (8, 8, 14); RED = (226, 44, 52); YEL = (255, 204, 40)
ORANGE = (255, 140, 40); SKIN = (196, 138, 102); SKIN2 = (160, 106, 76); NAVY = (18, 22, 44)
CAP = 'Baloo 2 ExtraBold'; HEAD = 'Bebas Neue'; UI = 'Inter ExtraBold'

def cl(x): return max(0.0, min(1.0, x))
def ease(x): x = cl(x); return 1 - (1 - x) ** 3
def pop(x):
    x = cl(x / 0.25)
    return 1 + 0.22 * math.sin(x * math.pi) if x < 1 else 1.0
def lerp(a, b, f): return a + (b - a) * f
def mix(c1, c2, f): return tuple(int(lerp(c1[i], c2[i], f)) for i in range(3))

def src(c, col, a=1.0): c.set_source_rgba(col[0] / 255, col[1] / 255, col[2] / 255, a)
def rr(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()
def box(c, x, y, w, h, col, r=0, a=1.0):
    rr(c, x, y, w, h, r) if r else c.rectangle(x, y, w, h)
    src(c, col, a); c.fill()
def poly(c, pts, col, a=1.0):
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.close_path(); src(c, col, a); c.fill()
def circ(c, x, y, r, col, a=1.0):
    c.arc(x, y, r, 0, 2 * math.pi); src(c, col, a); c.fill()
def ell(c, x, y, rx, ry, col, a=1.0):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); src(c, col, a); c.fill()
def vgrad(c, x, y, w, h, stops):
    g = cairo.LinearGradient(x, y, x, y + h)
    for o, col in stops: g.add_color_stop_rgb(o, col[0] / 255, col[1] / 255, col[2] / 255)
    c.rectangle(x, y, w, h); c.set_source(g); c.fill()
def glow(c, x, y, r, col, a):
    if a <= 0: return
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, col[0] / 255, col[1] / 255, col[2] / 255, a)
    g.add_color_stop_rgba(1, col[0] / 255, col[1] / 255, col[2] / 255, 0)
    c.arc(x, y, r, 0, 2 * math.pi); c.set_source(g); c.fill()
def vignette(c, a=0.75):
    g = cairo.RadialGradient(540, 900, 380, 540, 900, 1250)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, a)
    c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
def wash(c, col, a):
    if a > 0: c.rectangle(-50, -50, W + 100, H + 100); src(c, col, a); c.fill()

def font(c, f, size): c.select_font_face(f); c.set_font_size(size)
def tw(c, s, f, size): font(c, f, size); return c.text_extents(s)[4]
def text(c, x, y, s, size, col=WHITE, f=CAP, anchor='c', stroke=0, scol=BLACK, a=1.0):
    font(c, f, size)
    xb, yb, w, h, xa, ya = c.text_extents(s)
    asc, desc = c.font_extents()[:2]
    bx = x - xa / 2 if anchor == 'c' else (x if anchor == 'l' else x - xa)
    by = y + (asc - desc) / 2 * 0.86
    c.move_to(bx, by); c.text_path(s)
    if stroke:
        c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_width(stroke * 2); src(c, scol, a); c.stroke_preserve()
    src(c, col, a); c.fill()

def stamp(c, s, x, y, ang, col, t0, t, size=86):
    if t < t0: return
    k = pop(t - t0) * (1.5 - 0.5 * ease((t - t0) / 0.14))
    c.save(); c.translate(x, y); c.rotate(math.radians(ang)); c.scale(k, k)
    w = tw(c, s, HEAD, size) + 60
    rr(c, -w / 2, -size * 0.62, w, size * 1.24, 14); src(c, BLACK, 0.55); c.fill_preserve()
    c.set_line_width(8); src(c, col); c.stroke()
    text(c, 0, 4, s, size, col, HEAD)
    c.restore()

# ---------------- outside view (sky / ocean) ----------------
rnd = random.Random(4)
CLOUDS = [(rnd.uniform(-200, 1300), rnd.uniform(0.55, 0.95), rnd.uniform(60, 160)) for _ in range(16)]
def outside(c, x, y, w, h, t, horizon=0.45, tilt=0.0, dark=0.0, island=None, drift=40):
    c.save(); c.rectangle(x, y, w, h); c.clip()
    cx, cy = x + w / 2, y + h * horizon
    c.translate(cx, cy); c.rotate(tilt); c.translate(-cx, -cy)
    ext = 900
    sky0, sky1 = mix((34, 52, 108), (8, 10, 24), dark), mix((236, 150, 96), (60, 40, 50), dark)
    vgrad(c, x - ext, y - ext, w + 2 * ext, cy - y + ext, [(0, sky0), (0.82, mix(sky0, sky1, 0.6)), (1, sky1)])
    vgrad(c, x - ext, cy, w + 2 * ext, h + ext, [(0, mix((70, 96, 130), (20, 22, 34), dark)), (0.35, mix((22, 48, 82), (10, 14, 26), dark)), (1, (6, 14, 30))])
    # sun glare on horizon
    glow(c, x + w * 0.3, cy, 260, mix((255, 190, 120), (80, 50, 50), dark), 0.55)
    # sea glints
    r = random.Random(11)
    for i in range(70):
        gx = r.uniform(x - 200, x + w + 200); gy = cy + (r.random() ** 2) * (h * (1 - horizon) + 300)
        gx = (gx - t * drift * (0.3 + (gy - cy) / 400) - x) % (w + 400) + x - 200
        lw = 8 + (gy - cy) * 0.12
        box(c, gx, gy, lw, 2 + (gy - cy) * 0.006, (180, 200, 230), 0.25 * (1 - dark))
    if island is not None:
        ix, iy, isc = island
        ell(c, ix, cy + 2, 120 * isc, 14 * isc, (230, 206, 150))
        ell(c, ix - 20 * isc, cy - 4 * isc, 85 * isc, 34 * isc, (40, 92, 58))
        ell(c, ix + 30 * isc, cy - 8 * isc, 50 * isc, 30 * isc, (52, 110, 66))
        box(c, ix - 110 * isc, cy - 1, 220 * isc, 3 * isc, (255, 255, 255), 0.5)
    c.restore()

def clouds_below(c, x, y, w, h, t, horizon=0.45, a=0.8):
    c.save(); c.rectangle(x, y, w, h); c.clip()
    cy = y + h * horizon
    for cx0, f, r in CLOUDS:
        cxp = (cx0 - t * 50 * f) % (w + 500) + x - 250
        cyp = cy + (f - 0.5) * h * 1.1
        for k in range(3):
            ell(c, cxp + k * r * 0.6, cyp - k * 6, r * (1 - k * 0.2), r * 0.32, (230, 225, 235), a * 0.55)
    c.restore()

# ---------------- scenes ----------------
WX, WY, WW, WH = 230, 330, 620, 860   # window opening

def cabin_wall(c, t):
    vgrad(c, 0, 0, W, H, [(0, (44, 50, 78)), (0.6, (30, 34, 56)), (1, (14, 16, 30))])
    # wall panel seams
    for xx in (120, 960): box(c, xx, 0, 4, H, (24, 26, 44))
    box(c, 0, 1500, W, 14, (22, 24, 40))
    # outer frame
    rr(c, WX - 70, WY - 70, WW + 140, WH + 140, 300); src(c, (74, 80, 112)); c.fill()
    rr(c, WX - 34, WY - 34, WW + 68, WH + 68, 270); src(c, (52, 56, 84)); c.fill()

def window_view(c, t, fire=0.0, smoke=0.0, dark=0.0, shake=0.0):
    cabin_wall(c, t)
    c.save(); rr(c, WX, WY, WW, WH, 250); c.clip()
    outside(c, WX, WY, WW, WH, t, 0.42, math.sin(t * 0.7) * 0.02 + shake * 0.04, dark)
    clouds_below(c, WX, WY, WW, WH, t, 0.42, 0.7 * (1 - dark * 0.5))
    # wing (looking out left side; nose to the right)
    poly(c, [(WX + WW + 40, WY + 640), (WX + 70, WY + 520), (WX + 60, WY + 536), (WX + WW + 40, WY + 770)], (150, 158, 176))
    poly(c, [(WX + WW + 40, WY + 640), (WX + 70, WY + 520), (WX + 72, WY + 526), (WX + WW + 40, WY + 660)], (196, 202, 216))
    # engine nacelle
    c.save(); c.translate(WX + 360, WY + 660); c.rotate(-0.24)
    rr(c, -120, -10, 260, 92, 46); src(c, (120, 126, 146)); c.fill()
    rr(c, -120, -10, 260, 38, 19); src(c, (168, 174, 192)); c.fill()
    ell(c, 140, 36, 18, 46, (40, 42, 52))
    box(c, -10, -40, 40, 34, (140, 146, 164))
    ex, ey = -120, 40
    c.restore()
    exw, eyw = WX + 360 - 118, WY + 660 + 18
    if smoke > 0:
        r = random.Random(5)
        for i in range(26):
            ph = (t * 0.9 + i / 26) % 1
            px = exw - ph * 620 + r.uniform(-20, 20); py = eyw - ph * 260 + r.uniform(-20, 20) + math.sin(t * 3 + i) * 10
            circ(c, px, py, 18 + ph * 90, (34, 32, 36), smoke * 0.55 * (1 - ph))
    if fire > 0:
        r = random.Random(int(t * 24))
        glow(c, exw + 10, eyw, 200 * fire, (255, 120, 30), 0.55 * fire)
        for i in range(34):
            ph = r.random()
            px = exw - ph * 300 * fire + r.uniform(-12, 12); py = eyw - ph * 110 + r.uniform(-22, 22)
            col = mix((255, 240, 160), (230, 60, 20), ph)
            circ(c, px, py, (30 - ph * 18) * fire + 4, col, 0.9 * (1 - ph * 0.7))
    c.restore()
    # glass reflection
    c.save(); rr(c, WX, WY, WW, WH, 250); c.clip()
    poly(c, [(WX + 60, WY), (WX + 200, WY), (WX - 40, WY + 600), (WX - 160, WY + 600)], WHITE, 0.06)
    c.restore()
    if fire > 0: glow(c, WX, WY + 700, 700, (255, 110, 30), 0.18 * fire)

def seat_screen(c, t, mode='map'):
    vgrad(c, 0, 0, W, H, [(0, (30, 32, 50)), (1, (12, 12, 22))])
    # seatback
    rr(c, 90, 260, 900, 1500, 90); src(c, (42, 44, 62)); c.fill()
    rr(c, 150, 420, 780, 560, 26); src(c, (8, 8, 12)); c.fill()
    sx, sy, sw, sh = 170, 440, 740, 520
    c.save(); rr(c, sx, sy, sw, sh, 16); c.clip()
    if mode == 'map':
        vgrad(c, sx, sy, sw, sh, [(0, (22, 70, 130)), (1, (14, 46, 92))])
        # coast (Florida-ish)
        poly(c, [(sx, sy + 300), (sx + 120, sy + 280), (sx + 190, sy + 330), (sx + 220, sy + 420), (sx + 260, sy + 520), (sx, sy + 520)], (70, 120, 80))
        circ(c, sx + 210, sy + 430, 10, YEL)
        text(c, sx + 210, sy + 470, 'MIAMI', 28, WHITE, UI)
        # route
        p0, p1 = (sx + 690, sy + 60), (sx + 210, sy + 430)
        n = 26
        for i in range(n):
            f = i / n
            circ(c, lerp(p0[0], p1[0], f), lerp(p0[1], p1[1], f) - math.sin(f * math.pi) * 60, 4, WHITE, 0.7)
        f = 0.18
        px, py = lerp(p0[0], p1[0], f), lerp(p0[1], p1[1], f) - math.sin(f * math.pi) * 60
        c.save(); c.translate(px, py); c.rotate(math.atan2(p1[1] - p0[1], p1[0] - p0[0]) + math.pi / 2)
        poly(c, [(0, -26), (6, -8), (26, 4), (6, 4), (4, 18), (12, 24), (-12, 24), (-4, 18), (-6, 4), (-26, 4), (-6, -8)], WHITE)
        c.restore()
        box(c, sx + 420, sy + 330, 290, 160, (0, 0, 0), 14, 0.5)
        text(c, sx + 440, sy + 368, 'TIME TO DESTINATION', 20, (180, 200, 230), UI, 'l')
        text(c, sx + 440, sy + 412, '2:04', 52, WHITE, UI, 'l')
        text(c, sx + 440, sy + 462, 'OVER ATLANTIC OCEAN', 20, (180, 200, 230), UI, 'l')
    else:
        box(c, sx, sy, sw, sh, (40, 6, 10))
        on = int(t * 4) % 2
        text(c, sx + sw / 2, sy + 70, 'ENGINE STATUS', 40, (255, 200, 200), UI)
        for i, (lab, st_) in enumerate([('ENG 1', 'FIRE'), ('ENG 2', 'FAIL')]):
            gx = sx + 200 + i * 340; gy = sy + 280
            c.arc(gx, gy, 120, math.pi * 0.8, math.pi * 2.2); c.set_line_width(16); src(c, (90, 30, 34)); c.stroke()
            ang = math.pi * 0.8 + 0.08
            c.move_to(gx, gy); c.line_to(gx + math.cos(ang) * 100, gy + math.sin(ang) * 100); c.set_line_width(8); src(c, WHITE); c.stroke()
            text(c, gx, gy + 60, '0%', 40, WHITE, UI)
            text(c, gx, gy - 160, lab, 32, WHITE, UI)
            box(c, gx - 100, gy + 110, 200, 64, RED if on else (120, 20, 26), 10)
            text(c, gx, gy + 142, st_, 40, WHITE, UI)
    c.restore()
    box(c, 470, 1040, 140, 18, (28, 30, 44), 9)

def aisle(c, t, masks=0.0, flicker=False, door=0.0, att=None, heads=True, dark=0.0):
    vx, vy = 540, 760
    vgrad(c, 0, 0, W, H, [(0, (34, 38, 60)), (1, (16, 16, 28))])
    # ceiling and floor
    poly(c, [(0, 0), (W, 0), (vx + 90, vy - 120), (vx - 90, vy - 120)], (48, 52, 78))
    poly(c, [(0, H), (W, H), (vx + 70, vy + 120), (vx - 70, vy + 120)], (36, 34, 52))
    poly(c, [(250, H), (830, H), (vx + 26, vy + 120), (vx - 26, vy + 120)], (70, 40, 46))
    # light strips
    lit = 1.0
    if flicker:
        r = random.Random(int(t * 12)); lit = 0.25 if r.random() < 0.35 else 1.0
    for s in (-1, 1):
        poly(c, [(vx + s * 300, 0), (vx + s * 380, 0), (vx + s * 62, vy - 118), (vx + s * 54, vy - 118)], (255, 236, 200), 0.55 * lit)
    # end wall + cockpit door
    box(c, vx - 90, vy - 120, 180, 240, (54, 58, 86))
    box(c, vx - 40, vy - 90, 80, 210, (30, 32, 48))
    if door > 0:
        dw = 80 * door
        box(c, vx - 40, vy - 90, dw, 210, (255, 240, 220))
        glow(c, vx, vy, 360, (255, 230, 200), 0.5 * door)
    # seat rows
    rows = []
    for i in range(9, 0, -1):
        z = 0.45 + i * 0.55
        s = 1 / z
        rows.append((i, s))
    for i, s in rows:
        for side in (-1, 1):
            xin = vx + side * 170 * s * 1.6
            xout = vx + side * 900 * s * 1.6
            top = vy - 60 * s * 2.2; bot = vy + 330 * s * 1.5
            x0, x1 = min(xin, xout), max(xin, xout)
            rr(c, x0, top, x1 - x0, bot - top, 30 * s); src(c, mix((60, 66, 104), (22, 24, 40), cl(1 - s * 1.4))); c.fill()
            box(c, x0, top, x1 - x0, 40 * s, (90, 96, 140), 20 * s)
            if heads:
                for k in range(2):
                    hx = lerp(xin, xout, 0.3 + k * 0.4)
                    circ(c, hx, top - 18 * s, 70 * s, (24, 20, 26))
            if masks > 0 and s > 0.22:
                for k in range(2):
                    hx = lerp(xin, xout, 0.3 + k * 0.4) + side * 10 * s
                    ytop = max(-20, vy - 120 - 620 * s)
                    drop = ease(masks * 1.4 - k * 0.15 - (1 - s) * 0.3)
                    sw_ = math.sin(t * 5 + hx * 0.01) * 18 * s
                    my = ytop + (300 * s) * drop
                    c.move_to(hx, ytop); c.line_to(hx + sw_, my); c.set_line_width(max(1.5, 4 * s)); src(c, (230, 230, 230)); c.stroke()
                    ell(c, hx + sw_, my + 30 * s, 44 * s, 36 * s, YEL)
                    ell(c, hx + sw_, my + 22 * s, 30 * s, 14 * s, (200, 150, 20))
    if att is not None:
        z = att  # 0 far .. 1 near
        s = lerp(0.18, 1.25, ease(z))
        bx, by = vx, lerp(vy + 60, 1500, ease(z))
        bob = math.sin(t * 14) * 10 * s
        # legs / body / head (navy uniform, red scarf)
        poly(c, [(bx - 120 * s, by - 520 * s + bob), (bx + 120 * s, by - 520 * s + bob), (bx + 150 * s, by + 40 * s), (bx - 150 * s, by + 40 * s)], (24, 30, 64))
        poly(c, [(bx - 40 * s, by - 520 * s + bob), (bx + 40 * s, by - 520 * s + bob), (bx, by - 430 * s + bob)], RED)
        circ(c, bx, by - 620 * s + bob, 92 * s, (150, 100, 78))
        ell(c, bx, by - 680 * s + bob, 100 * s, 60 * s, (40, 26, 20))
        circ(c, bx - 30 * s, by - 615 * s + bob, 9 * s, BLACK); circ(c, bx + 30 * s, by - 615 * s + bob, 9 * s, BLACK)
        ell(c, bx, by - 570 * s + bob, 16 * s, 20 * s, (60, 20, 20))
    wash(c, BLACK, dark)
    vignette(c, 0.7)

def hand(c, x, y, sc=1.0, ang=0.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(sc, sc)
    box(c, -110, 120, 220, 700, (40, 44, 64), 60)        # sleeve
    box(c, -100, -60, 200, 220, SKIN, 70)                # palm
    for i, (fx, fl) in enumerate([(-78, 190), (-26, 230), (26, 220), (76, 180)]):
        box(c, fx - 24, -60 - fl, 48, fl + 60, SKIN, 24)
        box(c, fx - 24 + 8, -60 - fl + 10, 18, 40, (220, 170, 140), 9)
    c.save(); c.translate(-110, 40); c.rotate(-0.6); box(c, -30, -110, 56, 150, SKIN2, 28); c.restore()
    c.restore()

def cockpit(c, t, smoke=0.0, pilots=True, tilt=None, island=None, alarm=False, dark=0.0):
    tl = math.sin(t * 0.8) * 0.05 if tilt is None else tilt
    outside(c, 0, 0, W, 1000, t, 0.6, tl, dark, island, drift=60)
    clouds_below(c, 0, 0, W, 1000, t, 0.6, 0.35)
    # frame + pillars
    poly(c, [(0, 0), (W, 0), (W, 200), (0, 200)], (26, 28, 36))
    poly(c, [(0, 200), (170, 200), (60, 1000), (0, 1000)], (30, 32, 42))
    poly(c, [(W, 200), (W - 170, 200), (W - 60, 1000), (W, 1000)], (30, 32, 42))
    poly(c, [(520, 200), (560, 200), (580, 980), (500, 980)], (30, 32, 42))
    box(c, 0, 170, W, 40, (40, 42, 54))
    # glareshield + panel
    rr(c, -40, 900, W + 80, 160, 60); src(c, (22, 22, 28)); c.fill()
    box(c, 0, 1000, W, H - 1000, (34, 36, 44))
    for i, sx in enumerate((70, 330, 590, 850)):
        box(c, sx, 1080, 170, 200, (6, 8, 12), 12)
        c.save(); rr(c, sx + 8, 1088, 154, 184, 8); c.clip()
        if i % 2 == 0:
            vgrad(c, sx, 1088 + math.sin(t + i) * 10, 170, 200, [(0, (40, 110, 210)), (0.5, (40, 110, 210)), (0.5, (150, 92, 50)), (1, (120, 70, 36))])
        else:
            box(c, sx, 1088, 170, 200, (10, 24, 18))
            for k in range(5): box(c, sx + 20, 1110 + k * 34, 60 + (k * 37 % 70), 10, (70, 220, 120), 0, 0.8)
        c.restore()
    if alarm:
        on = int(t * 3) % 2
        box(c, 470, 1030, 140, 36, RED if on else (90, 20, 20), 8)
        text(c, 540, 1050, 'MASTER WARN', 18, WHITE, UI)
        if on: glow(c, 540, 1050, 300, RED, 0.25)
    # yoke
    box(c, 515, 1400, 50, 520, (20, 20, 26))
    rr(c, 360, 1360, 360, 70, 30); src(c, (24, 24, 30)); c.fill()
    if pilots:
        for side in (-1, 1):
            sx = 540 + side * 360
            box(c, sx - 170, 1250, 340, 800, (52, 40, 34), 70)
            box(c, sx - 140, 1180, 280, 140, (60, 46, 38), 50)
            # slumped head
            c.save(); c.translate(sx + side * 40, 1230); c.rotate(side * 0.6)
            circ(c, 0, 0, 78, (34, 26, 22))
            box(c, -86, -80, 172, 50, (16, 18, 30), 18)
            box(c, -40, -96, 80, 22, YEL, 6)
            c.restore()
    if smoke > 0:
        r = random.Random(3)
        for i in range(30):
            px = (r.uniform(-200, 1300) + t * r.uniform(-30, 30)) % 1400 - 160
            py = r.uniform(100, 1700) + math.sin(t * 0.6 + i) * 40
            circ(c, px, py, r.uniform(120, 260), (150, 150, 158), 0.11 * smoke)
    wash(c, BLACK, dark)
    vignette(c, 0.6)

def polaroid(c, t, t0):
    vgrad(c, 0, 0, W, H, [(0, (26, 24, 36)), (1, (10, 10, 18))])
    a = ease((t - t0) / 0.4)
    c.save(); c.translate(540, 840 + (1 - a) * 80); c.rotate(-0.06 + (1 - a) * 0.1)
    box(c, -380, -420, 760, 900, (240, 236, 226), 8)
    c.save(); c.rectangle(-330, -370, 660, 640); c.clip()
    vgrad(c, -330, -370, 660, 640, [(0, (120, 170, 220)), (0.62, (200, 220, 230)), (0.62, (110, 140, 80)), (1, (90, 120, 60))])
    # little Cessna (high wing)
    c.save(); c.translate(0, 40)
    poly(c, [(-230, 0), (180, -20), (230, 10), (200, 40), (-200, 40)], (245, 245, 245))
    box(c, -260, -60, 520, 26, (235, 235, 235), 8)
    box(c, -20, -60, 14, 70, (210, 210, 210))
    box(c, -60, -14, 160, 34, (90, 140, 200), 6)
    poly(c, [(-230, 0), (-300, -80), (-260, -80), (-190, 10)], (230, 60, 60))
    circ(c, 0, 80, 16, (30, 30, 30)); circ(c, 150, 80, 16, (30, 30, 30))
    box(c, 0, 40, 6, 40, (80, 80, 80)); box(c, 150, 40, 6, 40, (80, 80, 80))
    ell(c, 240, 10, 8, 50, (120, 120, 120), 0.6)
    c.restore(); c.restore()
    text(c, 0, 350, "uncle's cessna", 54, (40, 40, 60), CAP)
    c.restore()
    vignette(c, 0.6)

def altimeter(c, t, alt):
    vgrad(c, 0, 0, W, H, [(0, (12, 12, 18)), (1, (4, 4, 8))])
    box(c, 110, 380, 860, 880, (6, 8, 12), 30)
    c.save(); rr(c, 140, 410, 800, 820, 20); c.clip()
    roll = math.sin(t * 1.3) * 0.12
    c.save(); c.translate(540, 900); c.rotate(roll); c.translate(-540, -900)
    vgrad(c, -400, -400, 1900, 1300 + math.sin(t) * 20, [(0, (30, 90, 200)), (1, (70, 140, 230))])
    box(c, -400, 900 + math.sin(t) * 20 + 0, 1900, 1200, (130, 80, 40))
    box(c, -400, 896 + math.sin(t) * 20, 1900, 6, WHITE)
    c.restore()
    poly(c, [(380, 900), (470, 900), (500, 930), (540, 900), (580, 930), (610, 900), (700, 900), (700, 912), (380, 912)], YEL)
    # altitude tape
    box(c, 780, 410, 160, 820, (0, 0, 0), 0, 0.55)
    for k in range(-6, 7):
        v = int(alt / 100) * 100 + k * 100
        y = 900 - (v - alt) * 0.8
        box(c, 780, y - 2, 30, 4, WHITE)
        if v % 500 == 0: text(c, 870, y, f'{v:,}', 30, WHITE, UI)
    box(c, 770, 860, 180, 80, BLACK, 8)
    c.rectangle(770, 860, 180, 80); c.set_line_width(4); src(c, YEL); c.stroke()
    text(c, 860, 900, f'{int(alt):,}', 42, YEL, UI)
    c.restore()
    on = int(t * 3) % 2
    box(c, 290, 1620, 500, 110, RED if on else (80, 16, 20), 18)
    text(c, 540, 1676, 'SINK RATE', 70, WHITE, HEAD)
    text(c, 540, 330, 'ALTITUDE', 64, (200, 200, 210), HEAD)

def radio(c, t, talking):
    cockpit(c, t, smoke=0.6, pilots=False, alarm=True, dark=0.55)
    # headset
    c.save(); c.translate(540, 700)
    c.arc(0, 0, 250, math.pi * 1.05, math.pi * 1.95); c.set_line_width(40); src(c, (96, 98, 112)); c.stroke()
    for s in (-1, 1):
        box(c, s * 250 - 80, -30, 160, 240, (90, 92, 106), 70)
        box(c, s * 250 - 60, -10, 120, 200, (130, 132, 150), 56)
    c.move_to(-250, 160); c.curve_to(-250, 330, -60, 360, 40, 330); c.set_line_width(14); src(c, (96, 98, 112)); c.stroke()
    circ(c, 50, 328, 28, (60, 60, 70))
    c.restore()
    # radio panel
    box(c, 190, 1080, 700, 230, (16, 18, 22), 20)
    box(c, 230, 1110, 360, 110, (20, 30, 10), 10)
    text(c, 410, 1166, '121.50', 76, (150, 255, 120), UI)
    text(c, 740, 1140, 'EMERG', 30, RED, UI)
    for i in range(14):
        hgt = 10 + (abs(math.sin(t * 17 + i * 1.7)) * 60 if talking else 4)
        box(c, 640 + i * 16, 1270 - hgt, 10, hgt, (150, 255, 120))

def timer_scene(c, t, left):
    cockpit(c, t, smoke=0.4, pilots=True, alarm=True, dark=0.35)
    box(c, 240, 520, 600, 300, (0, 0, 0), 30, 0.7)
    m, s = int(left) // 60, int(left) % 60
    text(c, 540, 590, 'TIME LEFT', 56, (255, 200, 200), HEAD)
    text(c, 540, 710, f'{m}:{s:02d}', 190, RED, HEAD)

def vote(c, t):
    cockpit(c, t, smoke=0.3, pilots=False, island=(900, 0, 0.6), dark=0.45, alarm=True)
    text(c, 540, 330, 'WHAT DO YOU DO?', 120, WHITE, HEAD, stroke=6)
    def card(y, letter, title, sub, col, a):
        if a <= 0: return
        x = (1 - ease(a)) * 1100
        box(c, 60 + x, y, 960, 210, col, 22)
        circ(c, 160 + x, y + 105, 58, WHITE)
        text(c, 160 + x, y + 110, letter, 80, BLACK, HEAD)
        text(c, 250 + x, y + 80, title, 76, WHITE, HEAD, 'l')
        text(c, 252 + x, y + 150, sub, 38, WHITE, CAP, 'l')
    card(560, 'A', 'DITCH IN THE WATER', 'Like the Hudson landing', (30, 110, 200), (t - st[22]) / 0.4)
    card(820, 'B', 'GLIDE TO THE ISLAND', "If you can make it...", (220, 100, 30), (t - st[23]) / 0.4)
    if t > st[24]:
        k = pop(t - st[24])
        box(c, 100, 1070, 880, 140, BLACK, 24, 0.7)
        text(c, 540, 1140, 'COMMENT  A  OR  B', 96 * k, YEL, HEAD, stroke=6)

# ---------------- HUD + captions ----------------
CAPS = [
    "You're on a flight to ^Miami. Seat 14C.",
    "Somewhere over the ^ocean. Two hours from land.",
    "You're half asleep... when the whole plane ~JOLTS.",
    "~BANG! Then ~another ~one!",
    "Out your window, the left engine is on ~FIRE.",
    "Then the right one... goes ^quiet.",
    "~Both ~engines. Gone.",
    "The lights flicker. The ^oxygen ^masks drop.",
    "Then the ^cockpit ^door flies open.",
    "A flight attendant runs down the aisle, white as a ghost.",
    '"Is anyone on this plane a ~PILOT?!"',
    "Nobody moves.",
    "You've flown before. Your uncle's little ^Cessna. That's it.",
    "But your hand... goes ^up.",
    "The cockpit is full of smoke. Both pilots are ~out ~cold.",
    "The altitude is dropping. ~8,000 ~feet... ~7,000...",
    "The radio crackles.",
    '"^Mayday, ^mayday. Who am I talking to?"',
    "~200 ~people are behind you. You have about ~4 ~minutes.",
    "Off to the right, there's a tiny ^island with a strip of beach.",
    "But it's ~FAR. You might not make it.",
    "Straight ahead... nothing but ^open ^ocean.",
    "Do you ^ditch ^it in the water, like the Hudson landing?",
    "Or try to ~glide it all the way to the island?",
    "Comment ^A or ~B! The top comment decides Pt. 2.",
]
def cap_idx(t):
    i = 0
    for k, s0 in enumerate(st):
        if t >= s0 - 0.05: i = k
    return i

def captions(c, t):
    i = cap_idx(t)
    if i >= 22: return  # vote cards carry the text
    toks = []
    for w in CAPS[i].split(' '):
        col = WHITE
        q = ''
        if w.startswith('"'): q, w = '"', w[1:]
        if w.startswith('~'): col, w = (255, 80, 70), w[1:]
        elif w.startswith('^'): col, w = YEL, w[1:]
        w = q + w
        toks.append((w, col))
    size = 66
    sp = tw(c, ' ', CAP, size)
    lines, cur, cw = [], [], 0
    for w, col in toks:
        ww = tw(c, w, CAP, size)
        if cur and cw + sp + ww > 920:
            lines.append((cur, cw)); cur, cw = [], 0
        cw += (sp if cur else 0) + ww; cur.append((w, col, ww))
    if cur: lines.append((cur, cw))
    a = ease((t - st[i] + 0.05) / 0.16)
    y = 1420 - (len(lines) - 1) * 40 + (1 - a) * 14
    for ln, lw in lines:
        x = 540 - lw / 2
        for w, col, ww in ln:
            text(c, x, y, w, size, col, CAP, 'l', stroke=9, a=a)
            x += ww + sp
        y += 80

def altitude(t):
    if t < st[3]: return 35000
    if t < st[15]: return lerp(35000, 8200, ease((t - st[3]) / (st[15] - st[3])) ** 0.9)
    if t < en[15]: return lerp(8200, 7000, (t - st[15]) / (en[15] - st[15]))
    return max(2500, 7000 - (t - en[15]) * 120)

def hud(c, t):
    text(c, 40, 92, 'MAYDAY  ·  PT. 1', 62, WHITE, HEAD, 'l', stroke=4)
    y = 150
    if t > st[6] - 0.05:
        w = tw(c, 'BOTH ENGINES OUT', HEAD, 40) + 28
        box(c, 36, y - 26, w, 52, RED, 8); text(c, 50, y + 2, 'BOTH ENGINES OUT', 40, WHITE, HEAD, 'l'); y += 64
    w = tw(c, '200 ON BOARD', HEAD, 34) + 26
    rr(c, 38, y - 22, w, 44, 8); c.set_line_width(3); src(c, YEL); c.stroke()
    text(c, 51, y + 1, '200 ON BOARD', 34, YEL, HEAD, 'l')
    # right box
    if t >= st[18] - 0.05:
        left = max(0, 240 - (t - st[18]))
        lab, val, col = 'TIME LEFT', f'{int(left) // 60}:{int(left) % 60:02d}', RED
    else:
        alt = altitude(t)
        lab, val = 'ALTITUDE', f'{int(alt) // 100 * 100:,} FT'
        col = RED if t > st[3] else WHITE
    box(c, 700, 44, 340, 140, BLACK, 16, 0.75)
    rr(c, 700, 44, 340, 140, 16); c.set_line_width(4); src(c, col); c.stroke()
    text(c, 870, 80, lab, 34, WHITE, HEAD)
    text(c, 870, 138, val, 68, col, HEAD)

# ---------------- timeline ----------------
def scene(c, t):
    i = cap_idx(t)
    if i == 0: window_view(c, t)
    elif i == 1: seat_screen(c, t, 'map')
    elif i == 2:
        window_view(c, t, shake=cl((t - en[2] + 0.8) / 0.8))
    elif i == 3:
        window_view(c, t, smoke=0.4, shake=1)
        f = max(0, 1 - (t - st[3]) / 0.25) + max(0, 1 - abs(t - st[3] - 0.62) / 0.12) * 0.8
        wash(c, WHITE, 0.7 * cl(f))
        stamp(c, 'BANG!', 540, 560, -6, ORANGE, st[3] + 0.02, t, 140)
    elif i == 4: window_view(c, t, fire=ease((t - st[4] - 0.4) / 0.6), smoke=1.0)
    elif i == 5:
        window_view(c, t, fire=1.0, smoke=1.0, dark=0.3)
        stamp(c, 'SILENCE', 540, 560, 5, (180, 200, 255), st[5] + 1.0, t, 110)
    elif i == 6: seat_screen(c, t, 'alert')
    elif i == 7: aisle(c, t, masks=cl((t - st[7] - 1.0) / 1.2), flicker=True)
    elif i == 8: aisle(c, t, masks=1, flicker=True, door=ease((t - st[8] - 0.4) / 0.35))
    elif i == 9: aisle(c, t, masks=1, flicker=True, door=1, att=cl((t - st[9]) / (en[9] - st[9] + 0.2)) * 0.8)
    elif i == 10: aisle(c, t, masks=1, flicker=True, door=1, att=0.85 + 0.05 * cl((t - st[10]) / 1))
    elif i == 11: aisle(c, t, masks=1, door=1, att=0.9, dark=0.25)
    elif i == 12: polaroid(c, t, st[12])
    elif i == 13:
        aisle(c, t, masks=1, door=1, att=0.9, dark=0.2)
        p = ease((t - st[13] - 0.5) / 0.6)
        hand(c, 700, 2150 - p * 900, 1.15, 0.12)
    elif i == 14: cockpit(c, t, smoke=1.0, alarm=True)
    elif i == 15: altimeter(c, t, altitude(t))
    elif i in (16, 17): radio(c, t, i == 17 and t < en[17])
    elif i == 18:
        timer_scene(c, t, max(0, 240 - (t - st[18])))
        stamp(c, '200 PEOPLE', 540, 1000, -4, YEL, st[18] + 0.3, t, 100)
    elif i in (19, 20, 21):
        pan = ease((t - st[21]) / 0.8) if i == 21 else 0
        isc = 1.0
        cockpit(c, t, smoke=0.3, pilots=False, island=(880 + pan * 700, 0, isc), alarm=True)
        if i == 19 and t > st[19] + 0.8:
            a = ease((t - st[19] - 0.8) / 0.3)
            c.arc(880, 600, 130, 0, 2 * math.pi); c.set_line_width(8); c.set_dash([24, 16]); src(c, YEL, a); c.stroke(); c.set_dash([])
            text(c, 880, 430, 'ISLAND', 64, YEL, HEAD, stroke=4, a=a)
        if i == 20: stamp(c, 'TOO FAR?', 540, 400, -5, RED, st[20] + 0.3, t, 110)
        if i == 21: stamp(c, 'OPEN OCEAN', 540, 400, 4, (120, 190, 255), st[21] + 0.9, t, 110)
    else: vote(c, t)

SHAKE = lambda t: (1.0 if st[3] <= t < st[8] else 0.4 if st[8] <= t < st[14] else 0.25 if t >= st[14] else 0.0)

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_antialias(cairo.ANTIALIAS_GOOD)
    i = cap_idx(t)
    sk = SHAKE(t)
    if st[3] <= t < st[3] + 1.2: sk = 4 * (1 - (t - st[3]) / 1.2) + 1
    r = random.Random(int(t * 30))
    c.save()
    zoom = 1.0 + 0.04 * cl((t - st[i]) / max(0.5, (en[i] - st[i] + 0.3)))
    c.translate(540, 960); c.scale(zoom, zoom); c.translate(-540, -960)
    c.translate(r.uniform(-1, 1) * 6 * sk, r.uniform(-1, 1) * 6 * sk)
    scene(c, t)
    c.restore()
    hud(c, t)
    captions(c, t)
    # dip on scene change
    for k in range(1, len(st)):
        dt = t - (st[k] - 0.05)
        if 0 <= dt < 0.09 and k not in (11, 17, 20, 21, 23, 24, 3, 10):
            wash(c, BLACK, 0.6 * (1 - dt / 0.09))
    if t > END - 0.5: wash(c, BLACK, cl((t - END + 0.5) / 0.5))
    surf.flush()
    return bytes(surf.get_data())

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'still':
        for tt in sys.argv[2:]:
            surf = cairo.ImageSurface.create_for_data(bytearray(frame(float(tt))), cairo.FORMAT_ARGB32, W, H)
            surf.write_to_png(f'/home/claude/may/stills/s_{tt}.png')
    else:
        t0, t1, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
        n0, n1 = int(round(t0 * FPS)), int(round(t1 * FPS))
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for n in range(n0, n1):
            p.stdin.write(frame(n / FPS))
        p.stdin.close(); p.wait()
