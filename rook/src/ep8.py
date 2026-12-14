import sys, math, random
from rk import *

R = random.Random(8)
STAL = [(x, R.uniform(30, 70), R.uniform(60, 220)) for x in range(-40, W + 80, 85)]
DRIPS = [(R.choice(STAL), R.uniform(0, 3)) for _ in range(7)]
RAIN = [(R.uniform(-200, W + 200), R.uniform(0, H), R.uniform(0.7, 1.3)) for _ in range(260)]
BUB = [(R.uniform(0, W), R.uniform(0, H), R.uniform(4, 14), R.uniform(0.6, 1.4)) for _ in range(60)]
SILT = [(R.uniform(0, W), R.uniform(0, H), R.uniform(1.5, 4)) for _ in range(120)]
BOYS = [(110 + i * 70 + R.uniform(-12, 12), R.choice(['sit', 'hug', 'sit']), R.choice(['worried', 'sad', 'flat'])) for i in range(12)]


def cam(ctx, z, cx, cy, sx=0, sy=0):
    ctx.translate(W / 2 + sx, H / 2 + sy); ctx.scale(z, z); ctx.translate(-cx, -cy)


def shake(t, amt):
    return amt * math.sin(t * 53) * math.sin(t * 7.3), amt * math.cos(t * 47) * math.sin(t * 5.1)


def cave_bg(ctx, t, ledge_y=1330, water_y=1520, light=1.0):
    vgrad(ctx, -400, H + 400, '#3a2c22', '#120d0a', -400, W + 400)
    # back-wall blotches
    for i, (x, w, l) in enumerate(STAL[::2]):
        ctx.set_source_rgba(0.3, 0.24, 0.19, 0.25 * light)
        circle(ctx, x + 30, 700 + (i % 3) * 180, 120 + l * 0.4); ctx.fill()
    # ceiling with stalactites
    ctx.move_to(-400, -400); ctx.line_to(-400, 320)
    for x, w, l in STAL:
        ctx.line_to(x - w / 2, 320 + (x % 37)); ctx.line_to(x, 320 + l); ctx.line_to(x + w / 2, 320 + (x % 41))
    ctx.line_to(W + 400, 320); ctx.line_to(W + 400, -400); ctx.close_path()
    rgb(ctx, '#1b1410'); ctx.fill_preserve(); ctx.set_line_width(5); rgb(ctx, INK); ctx.stroke()
    # drips
    for (x, w, l), ph in DRIPS:
        k = ((t + ph) % 2.2) / 2.2
        y = 320 + l + k * (water_y - 320 - l)
        rgb(ctx, '#9fc7d0', 0.8 * light); circle(ctx, x, y, 6); ctx.fill()
    # water
    water(ctx, water_y, t, '#2c4a44', '#0d1a18', amp=7, a=1.0, x0=-400, x1=W + 400)
    # ledge
    ctx.move_to(-400, ledge_y + 10)
    ctx.curve_to(200, ledge_y - 30, 700, ledge_y + 20, W + 400, ledge_y - 10)
    ctx.line_to(W + 400, ledge_y + 110); ctx.curve_to(700, ledge_y + 150, 300, ledge_y + 90, -400, ledge_y + 130); ctx.close_path()
    fill_stroke(ctx, '#5a4232', 6)
    ctx.move_to(-400, ledge_y + 10); ctx.curve_to(200, ledge_y - 30, 700, ledge_y + 20, W + 400, ledge_y - 10)
    ctx.set_line_width(8); rgb(ctx, '#7b5c45'); ctx.stroke()


def mountain_ext(ctx, t, storm=0.0):
    sky0 = tuple(lerp(a, b, storm) for a, b in zip(hexc('#79c4ee'), hexc('#3a4555')))
    sky1 = tuple(lerp(a, b, storm) for a, b in zip(hexc('#d6f0fb'), hexc('#6c7787')))
    vgrad(ctx, -300, 1300, sky0, sky1, -300, W + 300)
    if storm < 0.5:
        glow(ctx, 860, 560, 160, '#fff2a8', 0.7 * (1 - storm * 2)); circle(ctx, 860, 560, 70); rgb(ctx, '#ffe27a', 1 - storm * 2); ctx.fill()
    for i in range(4):
        cx = (i * 330 + t * 25) % (W + 500) - 250
        cloud(ctx, cx, 520 + (i % 2) * 90, 1.1 + 0.2 * (i % 2), c=(lerp(1, 0.25, storm),) * 3, a=0.95)
    # mountain
    ctx.move_to(-300, 1350); ctx.line_to(-300, 900)
    for x, y in ((50, 760), (250, 640), (420, 700), (600, 560), (820, 690), (1000, 640), (W + 300, 820)):
        ctx.line_to(x, y)
    ctx.line_to(W + 300, 1350); ctx.close_path(); fill_stroke(ctx, '#3d7a49', 6)
    # jungle dots
    for i in range(22):
        x = (i * 97) % (W + 200) - 60; y = 830 + (i * 53) % 260
        rgb(ctx, '#2d613a'); circle(ctx, x, y, 38); ctx.fill()
    # cave mouth
    ctx.move_to(380, 1350); ctx.curve_to(390, 1060, 700, 1060, 710, 1350); ctx.close_path(); fill_stroke(ctx, '#120d0a', 6)
    # ground
    vgrad(ctx, 1340, H + 300, '#7a8f4a', '#4f6332', -300, W + 300)
    ctx.move_to(-300, 1345); ctx.line_to(W + 300, 1345); ctx.set_line_width(6); rgb(ctx, INK); ctx.stroke()


def bike(ctx, x, y, s=1.0, c='#2f6fd6'):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_line_width(6); rgb(ctx, INK)
    circle(ctx, -45, -32, 32); ctx.stroke(); circle(ctx, 45, -32, 32); ctx.stroke()
    ctx.move_to(-45, -32); ctx.line_to(-10, -32); ctx.line_to(25, -75); ctx.line_to(-20, -75); ctx.close_path()
    ctx.move_to(25, -75); ctx.line_to(45, -32); ctx.move_to(-20, -75); ctx.line_to(-24, -90)
    ctx.set_line_width(7); rgb(ctx, c); ctx.stroke()
    ctx.restore()


def rain(ctx, t, a=0.5, speed=1900):
    ctx.set_line_width(3); ctx.set_source_rgba(0.85, 0.9, 1, a)
    for x, y, s in RAIN:
        yy = (y + t * speed * s) % (H + 200) - 100; xx = x - (yy * 0.12)
        ctx.move_to(xx, yy); ctx.line_to(xx - 8, yy + 60)
    ctx.stroke()


def bubbles(ctx, t, a=0.5):
    ctx.set_line_width(3)
    for x, y, r, s in BUB:
        yy = (y - t * 160 * s) % (H + 100) - 50
        ctx.set_source_rgba(0.85, 0.97, 1, a); circle(ctx, x + 10 * math.sin(t * 2 + y), yy, r); ctx.stroke()


def silt(ctx, t, a=0.35):
    for x, y, r in SILT:
        ctx.set_source_rgba(0.75, 0.8, 0.7, a); circle(ctx, (x + t * 20 * r) % W, (y + 15 * math.sin(t + x)) % H, r); ctx.fill()


def underwater_bg(ctx, t, dark=0.0):
    vgrad(ctx, -200, H + 200, tuple(lerp(a, 0.02, dark) for a in hexc('#2e6a6a')), tuple(lerp(a, 0.01, dark) for a in hexc('#0a1e22')), -300, W + 300)


def rock_pinch(ctx, gap_cx, gap_w, gap_y=1050):
    for sgn in (-1, 1):
        ctx.move_to(-300, gap_y + sgn * 900)
        pts = []
        for x in range(-300, W + 320, 60):
            d = abs(x - gap_cx)
            hh = gap_w / 2 + min(d * 0.9, 520) + 35 * math.sin(x * 0.05) * sgn
            pts.append((x, gap_y + sgn * hh))
        for p in pts: ctx.line_to(*p)
        ctx.line_to(W + 300, gap_y + sgn * 900); ctx.close_path()
        fill_stroke(ctx, '#2a2c26', 6)


def diver(ctx, x, y, s, t, ang=0, beam_on=True, tow=False):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    if beam_on:
        beam(ctx, 0, -250 * s, -math.pi / 2, 700 * s, 0.3, 0.3)
    # tank
    rrect(ctx, -60 * s, -205 * s, 34 * s, 110 * s, 14 * s); fill_stroke(ctx, '#f2c230', 5)
    person(ctx, 0, 0, s, 'up' if ang else 'stand', 'flat', t, hat='mask', run=0.6 if ang else 0)
    if tow:
        ctx.set_line_width(4); rgb(ctx, '#f0e6c0'); ctx.move_to(0, -60 * s); ctx.line_to(0, 140 * s); ctx.stroke()
        person(ctx, 0, 330 * s, s * 0.9, 'up', 'flat', t, rook=True, hat='mask')
    ctx.restore()


def gauge(ctx, cx, cy, val, t):
    r = 230
    ctx.arc(cx, cy, r + 30, math.pi, 2 * math.pi); ctx.close_path(); fill_stroke(ctx, (1, 1, 1), 7)
    for lo, hi, c in ((0, 0.35, '#e03b2f'), (0.35, 0.6, '#f2a33a'), (0.6, 1.0, '#3fae5a')):
        ctx.set_line_width(46); rgb(ctx, c); ctx.arc(cx, cy, r - 25, math.pi + lo * math.pi, math.pi + hi * math.pi); ctx.stroke()
    k = clamp((val - 10) / 12)
    a = math.pi + k * math.pi + 0.03 * math.sin(t * 25)
    ctx.set_line_width(14); rgb(ctx, INK); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(cx, cy); ctx.line_to(cx + math.cos(a) * (r - 40), cy + math.sin(a) * (r - 40)); ctx.stroke()
    circle(ctx, cx, cy, 22); rgb(ctx, INK); ctx.fill()
    big_text(ctx, f'OXYGEN {val:.0f}%', cy + 80, 64, 1.0)


def panel(ctx, x, y, w, h):
    rrect(ctx, x, y, w, h, 34); ctx.clip()


def choice_bg(ctx, t):
    vgrad(ctx, 0, H, '#3b2a20', '#140e0a')
    vignette(ctx, 0.5)


# --------------------------------------------------------------------------
DARK = {'hook','hook2','flood','ledge','days','light','diver','found','o2','choice','choiceA','choiceB','vote','squeeze'}


def draw(ctx, sc, lt, t, sub, dur, line):
    k = lt / dur
    RIM[0] = (0.93, 0.82, 0.66, 0.55) if sc in DARK else None
    if sc in ('hook', 'hook2'):
        ctx.save()
        if sc == 'hook':
            z = lerp(1.0, 1.12, ease(k)); cam(ctx, z, 540, 1150)
        else:
            sx, sy = shake(t, 4); cam(ctx, lerp(1.7, 1.85, k), 540, 1050, sx, sy)
        cave_bg(ctx, t, water_y=lerp(1520, 1470, k) if sc == 'hook' else 1460)
        others = [(250, 'hug'), (380, 'sit'), (720, 'sit'), (850, 'hug')]
        for x, p in others:
            person(ctx, x, 1330, 0.85, p, 'sad', t + x, head_c=(0.85, 0.8, 0.7), shirt='#d23b33')
        person(ctx, 540, 1335, 1.35, 'sit' if sc == 'hook' else 'scared', 'worried' if sc == 'hook' else 'scared', t, rook=True, hat='cap')
        beam(ctx, 560, 1040, math.pi * 0.62 + 0.08 * math.sin(t * 1.3), 620, 0.22, 0.28)
        ctx.restore()
        vignette(ctx, 0.75 if sc == 'hook' else 0.6, (0.4, 0, 0) if sc == 'hook2' else (0, 0, 0))
    elif sc == 'field':
        ctx.save(); cam(ctx, lerp(1.06, 1.0, ease(k)), 540, 1000)
        mountain_ext(ctx, t)
        ctx.restore()
        # field stripes
        for i in range(6):
            ctx.rectangle(-50, 1345 + i * 100, W + 100, 50); ctx.set_source_rgba(1, 1, 1, 0.06); ctx.fill()
        # goal
        ctx.set_line_width(10); rgb(ctx, (1, 1, 1)); ctx.move_to(800, 1420); ctx.line_to(800, 1220); ctx.line_to(1040, 1220); ctx.line_to(1040, 1420); ctx.stroke()
        for i, x in enumerate((140, 250, 680, 930)):
            person(ctx, x, 1440 + (i % 2) * 40, 0.9, 'wave' if i == 2 else 'stand', 'smile', t + i, shirt='#d23b33', bob=-abs(math.sin(t * 4 + i)) * 10)
        person(ctx, 460, 1600, 1.5, 'stand', 'happy', t, rook=True, hat='cap', shirt='#d23b33')
        by = 1600 - 40 - abs(math.sin(t * 4.2)) * 260
        circle(ctx, 560, by, 38); fill_stroke(ctx, (1, 1, 1), 5)
        rgb(ctx, INK); circle(ctx, 560, by, 12); ctx.fill()
    elif sc == 'mouth':
        ctx.save(); cam(ctx, lerp(1.0, 1.25, ease(k)), lerp(540, 560, k), lerp(1150, 1250, k))
        mountain_ext(ctx, t)
        for i in range(5):
            bike(ctx, 90 + i * 55, 1430 + i * 6, 0.85, ['#2f6fd6', '#d23b33', '#2fa05a', '#f2a33a', '#7d4fd1'][i])
        for i in range(6):
            x = lerp(760 - i * 70, 600 - i * 35, ease(k));
            person(ctx, x, 1420 + i * 5, 0.75, 'stand', 'smile', t + i, run=0.5, shirt='#d23b33', flip=True)
        person(ctx, lerp(900, 700, ease(k)), 1490, 1.1, 'point', 'smile', t, rook=True, hat='cap', shirt='#d23b33', run=0.0)
        ctx.restore()
        if sub == 1:
            kk = clamp((lt - (line['start'] - (t - lt))) / 0.4)
            ctx.save(); ctx.translate(780, 800); ctx.rotate(-0.12); ctx.scale(back(kk), back(kk))
            rrect(ctx, -150, -70, 300, 140, 30); fill_stroke(ctx, ORANGE, 7)
            ctx.translate(-W / 2, 0); big_text(ctx, '1 HOUR', 8, 70, 1.0); ctx.restore()
    elif sc == 'rain':
        sx, sy = shake(t, 5 if lt > 0.5 else 0)
        ctx.save(); cam(ctx, 1.0 + 0.04 * k, 540, 960, sx, sy)
        mountain_ext(ctx, t * 3, storm=ease(lt / 0.8))
        # streams pouring in
        ctx.set_line_width(26); ctx.set_source_rgba(0.55, 0.7, 0.85, 0.75)
        for i in range(3):
            ctx.move_to(200 + i * 300, 1340); ctx.curve_to(300 + i * 150, 1360, 450, 1330, 540, 1300); ctx.stroke()
        ctx.restore()
        rain(ctx, t, 0.55)
        fl = 1 if (0.55 < lt < 0.63 or 0.7 < lt < 0.76) else 0
        if fl: ctx.set_source_rgba(1, 1, 1, 0.6); ctx.paint()
    elif sc == 'flood':
        sx, sy = shake(t, 9)
        ctx.save(); cam(ctx, 1.0, 540, 960, sx, sy)
        vgrad(ctx, 0, H, '#24190f', '#0c0806', -200, W + 200)
        # tunnel walls
        for top in (True, False):
            ctx.move_to(-200, -100 if top else H + 100)
            for x in range(-200, W + 260, 60):
                y = (760 + 40 * math.sin(x * 0.011)) if top else (1520 + 40 * math.sin(x * 0.009 + 1))
                ctx.line_to(x, y)
            ctx.line_to(W + 260, -100 if top else H + 100); ctx.close_path(); fill_stroke(ctx, '#3a2b20', 6)
        front = -250 + ease(lt / (dur * 0.95)) * 1250
        for i, x0 in enumerate((470, 650, 810, 960)):
            person(ctx, x0 + lt * 60 - 60, 1500, 1.15, 'stand', 'scared', t + i, run=1, shirt='#d23b33' if i else None,
                   rook=(i == 0), hat='cap' if i == 0 else None)
        # water wall
        ctx.move_to(-300, 1600); ctx.line_to(-300, 740)
        ctx.curve_to(front - 200, 760, front - 40, 900 + 60 * math.sin(t * 8), front, 1250 + 50 * math.sin(t * 6))
        ctx.curve_to(front + 40, 1450, front - 20, 1520, front + 60, 1600); ctx.close_path()
        g = cairo.LinearGradient(front - 600, 0, front, 0)
        g.add_color_stop_rgba(0, 0.17, 0.32, 0.3, 1); g.add_color_stop_rgba(1, 0.45, 0.62, 0.58, 1)
        ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(6); rgb(ctx, INK); ctx.stroke()
        for j in range(30):
            a = (j * 0.7 + t * 3) % 1
            ctx.set_source_rgba(0.9, 0.97, 1, 0.8 * (1 - a))
            circle(ctx, front + 20 + a * 140 * math.cos(j), 1000 + j * 18 - a * 120, 9 * (1 - a) + 3); ctx.fill()
        ctx.restore()
        vignette(ctx, 0.6)
    elif sc == 'ledge':
        if sub == 0:
            ctx.save(); cam(ctx, lerp(0.95, 1.02, k * 2), 540, 1100)
        else:
            kk = ease((lt - 2.6) / 1.0) if dur > 3 else 1
            kk = ease(clamp((t - line['start']) / 0.7))
            ctx.save(); cam(ctx, lerp(1.02, 1.7, kk), lerp(540, 860, kk), lerp(1100, 1060, kk))
        cave_bg(ctx, t, water_y=1480)
        for i, (x, p, e) in enumerate(BOYS):
            person(ctx, x, 1325 + (i % 2) * 8, 0.66, p, e, t + i, shirt='#d23b33', head_c=(0.9, 0.84, 0.72))
        # rook at wall on right
        person(ctx, 930, 1318, 1.05, 'wall' if sub == 1 else 'sit', 'sad', t, rook=True, hat='cap', shirt='#d23b33')
        for j in range(6):
            yy = 980 + j * 45 + ((t * 40 + j * 30) % 60)
            rgb(ctx, '#bfe3ee', 0.9); circle(ctx, 1010 + (j % 2) * 18, yy, 6); ctx.fill()
        beam(ctx, 940, 1070, math.pi * 0.0 + 0.1 * math.sin(t), 300, 0.3, 0.25)
        ctx.restore()
        vignette(ctx, 0.7)
    elif sc == 'days':
        vgrad(ctx, 0, H, '#2a201a', '#0e0a08')
        n = 1 if k < 0.28 else (5 if k < 0.55 else 9)
        # tally marks on wall
        ctx.set_line_width(9); ctx.set_source_rgba(0.85, 0.8, 0.7, 0.85); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(n):
            g5, j = divmod(i, 5)
            x = 260 + g5 * 260 + j * 40
            if j == 4:
                ctx.move_to(x - 175, 900); ctx.line_to(x + 5, 760)
            else:
                ctx.move_to(x, 740); ctx.line_to(x - 10, 920)
            ctx.stroke()
        stamp_t = (k - (0 if n == 1 else 0.28 if n == 5 else 0.55)) * dur
        big_text(ctx, f'DAY {n}', 1120, 170, eout(stamp_t / 0.3), color=(255, 122, 43) if n == 9 else (255, 255, 255))
        flick = 0.75 + 0.25 * math.sin(t * 17) * math.sin(t * 5)
        person(ctx, 540, 1700, 1.4, 'hug', 'sad', t, rook=True, hat='cap', shirt='#d23b33')
        glow(ctx, 540, 1400, 500, '#ffd27a', 0.18 * flick * (1 - k * 0.6))
        vignette(ctx, 0.85)
    elif sc == 'light':
        ctx.set_source_rgb(0.02, 0.02, 0.02); ctx.paint()
        water(ctx, 1250, t, '#0f2422', '#030807', amp=6, foam=False)
        gr = ease(k)
        glow(ctx, 540, 1420, lerp(80, 520, gr), '#d8fff4', lerp(0.2, 0.85, gr))
        for i in range(3):
            rr = ((t * 160 + i * 120) % 360)
            ctx.save(); ctx.translate(540, 1255); ctx.scale(1, 0.25)
            ctx.set_line_width(6); ctx.set_source_rgba(0.8, 1, 0.95, 0.5 * gr * (1 - rr / 360)); circle(ctx, 0, 0, rr + 40); ctx.stroke()
            ctx.restore()
        person(ctx, 200, 1260, 1.2, 'sit', 'shock', t, rook=True, hat='cap', head_c=(0.5, 0.46, 0.4), look=8)
    elif sc == 'diver':
        foc = [(1.45, 360, 1200), (1.45, 740, 1150), (1.05, 540, 1150)][min(sub, 2)]
        ctx.save(); cam(ctx, *foc)
        cave_bg(ctx, t, water_y=1460)
        for i, (x, p, e) in enumerate(BOYS[4:]):
            person(ctx, x + 330, 1325, 0.62, 'up' if sub >= 1 else p, 'happy' if sub == 2 else 'shock', t + i, shirt='#d23b33', head_c=(0.9, 0.84, 0.72))
        person(ctx, 740, 1330, 1.0, 'wave' if sub >= 1 else 'scared', 'talk' if sub == 1 else ('happy' if sub == 2 else 'shock'), t, rook=True, hat='cap', shirt='#d23b33')
        # diver head above water
        ctx.save(); ctx.rectangle(-500, -500, W + 1000, 1962); ctx.clip()
        rise = eout(lt / 0.6)
        diver(ctx, 300, lerp(1850, 1680, rise), 0.95, t, beam_on=False)
        ctx.restore()
        beam(ctx, 330, 1440, -0.3 + 0.05 * math.sin(t * 2), 700, 0.2, 0.4)
        water(ctx, 1460, t, '#2c4a44', '#0d1a18', amp=6, x0=-400, x1=W + 400, a=0.35)
        ctx.restore()
        vignette(ctx, 0.6)
    elif sc == 'found':
        late = k > 0.42
        sx, sy = shake(t, 6 if late else 0)
        ctx.save(); cam(ctx, lerp(1.9, 2.1, k), 540, 1070, sx, sy)
        cave_bg(ctx, t, water_y=1470)
        person(ctx, 540, 1330, 1.0, 'up' if not late else 'scared', 'happy' if not late else 'worried', t, rook=True, hat='cap', shirt='#d23b33')
        ctx.restore()
        if late:
            vignette(ctx, 0.7, (0.55, 0, 0))
        else:
            vignette(ctx, 0.5)
    elif sc == 'tunnel':
        vgrad(ctx, 0, H, '#89c7ea', '#d7f0fb')
        ctx.move_to(-50, H + 60); ctx.line_to(-50, 820); ctx.line_to(180, 700); ctx.line_to(420, 560); ctx.line_to(650, 640); ctx.line_to(860, 560); ctx.line_to(W + 50, 700); ctx.line_to(W + 50, H + 60); ctx.close_path()
        fill_stroke(ctx, '#8a6b4f', 7)
        ctx.move_to(-50, 820); ctx.line_to(180, 700); ctx.line_to(420, 560); ctx.line_to(650, 640); ctx.line_to(860, 560); ctx.line_to(W + 50, 700)
        ctx.set_line_width(40); rgb(ctx, '#3d7a49'); ctx.stroke()
        path = [(60, 1450), (220, 1380), (330, 1480), (470, 1400), (600, 1500), (720, 1420), (830, 1480), (960, 1380)]
        flooded = [(1, 2), (3, 4), (4, 5), (6, 7)]
        prog = ease(k / 0.85) * (len(path) - 1)
        for i in range(len(path) - 1):
            a, b = path[i], path[i + 1]
            ctx.set_line_width(34); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            rgb(ctx, '#3a8fd6' if (i, i + 1) in flooded else '#2a1d14')
            ctx.move_to(*a); ctx.line_to(*b); ctx.stroke()
        # moving diver dot from chamber back toward entrance
        p = (len(path) - 1) - prog
        i = min(int(p), len(path) - 2); f = p - i
        dx = lerp(path[i][0], path[i + 1][0], f); dy = lerp(path[i][1], path[i + 1][1], f)
        glow(ctx, dx, dy, 60, '#fff2a8', 0.9); circle(ctx, dx, dy, 18); fill_stroke(ctx, ORANGE, 5)
        ctx.save(); ctx.translate(-430, 0); big_text(ctx, 'ENTRANCE', 1550, 44, 1.0); ctx.restore()
        ctx.save(); ctx.translate(410, 0); big_text(ctx, 'YOU', 1300, 54, 1.0, color=(255, 122, 43)); ctx.restore()
        big_text(ctx, '2.5 MILES', 1680, 80, eout(lt / 0.5))
    elif sc == 'squeeze':
        underwater_bg(ctx, t)
        gx = 540
        rock_pinch(ctx, gx, 230 + 30 * math.sin(t))
        ctx.set_line_width(5); rgb(ctx, '#f0e6c0'); ctx.move_to(-100, 1040); ctx.line_to(W + 100, 1060); ctx.stroke()
        px = lerp(1300, 0, ease(k))
        diver(ctx, px, 1060, 0.8, t, ang=-math.pi / 2, tow=True)
        silt(ctx, t); bubbles(ctx, t, 0.4)
        vignette(ctx, 0.8, (0, 0.05, 0.06))
    elif sc == 'memorial':
        underwater_bg(ctx, t, dark=0.55)
        ctx.set_line_width(5); rgb(ctx, '#d8cfa8', 0.8); ctx.move_to(-100, 1150); ctx.curve_to(300, 1100, 700, 1200, W + 100, 1120); ctx.stroke()
        for i in range(5):
            x = 150 + i * 190; y = 1150 + 30 * math.sin(i)
            ctx.save(); ctx.translate(x, y); ctx.rotate(0.3 * math.sin(i * 2))
            rrect(ctx, -22, -70, 44, 140, 18); fill_stroke(ctx, '#e9b92c', 5); ctx.restore()
        glow(ctx, 540, 900, 380, '#cfe9ff', 0.45 * (1 - 0.6 * k))
        silt(ctx, t * 0.5, 0.25)
        vignette(ctx, 0.85)
    elif sc == 'o2':
        cave_bg(ctx, t, water_y=1480, light=0.7)
        breathe = math.sin(t * 6) * 6
        person(ctx, 540, 1400, 1.3, 'hug', 'worried', t, rook=True, hat='cap', shirt='#d23b33', bob=breathe)
        for i, x in enumerate((260, 380, 700, 820)):
            person(ctx, x, 1360, 0.85, 'hug', 'sad', t + i, shirt='#d23b33', head_c=(0.9, 0.84, 0.72))
        val = lerp(21, 15, ease(k / 0.7))
        gauge(ctx, 540, 1000, val, t)
        pulse = 0.35 + 0.25 * (0.5 + 0.5 * math.sin(t * 6))
        vignette(ctx, pulse + 0.3, (0.5, 0, 0))
        cloud(ctx, 760, 700, 0.8, c=(0.3, 0.33, 0.4));
        ctx.set_line_width(4); ctx.set_source_rgba(0.7, 0.8, 1, 0.9)
        for j in range(6):
            yy = 750 + ((t * 300 + j * 40) % 120); ctx.move_to(790 + j * 18, yy); ctx.line_to(784 + j * 18, yy + 25)
        ctx.stroke()
    elif sc == 'choice':
        choice_bg(ctx, t)
        big_text(ctx, 'TWO CHOICES', 560, 120, eout(lt / 0.35))
        person(ctx, 540, 1450, 2.0, 'shrug', 'worried', t, rook=True, hat='cap', shirt='#d23b33')
    elif sc in ('choiceA', 'choiceB'):
        choice_bg(ctx, t)
        ctx.save(); panel(ctx, 90, 220, 900, 860)
        if sc == 'choiceA':
            underwater_bg(ctx, t); rock_pinch(ctx, 540, 260, 650)
            diver(ctx, lerp(1150, 0, (lt / dur)), 650, 0.72, t, ang=-math.pi / 2, tow=True); bubbles(ctx, t, 0.4)
        else:
            ctx.save(); ctx.translate(0, -420); cave_bg(ctx, t, water_y=1480)
            person(ctx, 540, 1330, 1.0, 'hug', 'sad', t, rook=True, hat='cap', shirt='#d23b33'); ctx.restore()
            months = ['JULY', 'AUG', 'SEPT', 'OCT']
            m = months[min(3, int(lt / dur * 4))]
            rrect(ctx, 650, 300, 260, 250, 22); fill_stroke(ctx, (1, 1, 1), 6)
            ctx.rectangle(650, 300, 260, 70); rgb(ctx, '#e03b2f'); ctx.fill()
            ctx.save(); ctx.translate(240, 0); big_text(ctx, m, 465, 76, 1.0, color=(224, 59, 47)); ctx.restore()
        ctx.restore()
        rrect(ctx, 90, 220, 900, 860, 34); ctx.set_line_width(8); rgb(ctx, (1, 1, 1)); ctx.stroke()
        choice_buttons(ctx, 'Dive out now', 'Wait months on the ledge', active='A' if sc == 'choiceA' else 'B', t=t, y=1170, appear=1.0)
    elif sc == 'vote':
        choice_bg(ctx, t)
        big_text(ctx, 'WHAT DO YOU DO?', 420, 96, eout(lt / 0.35))
        person(ctx, 540, 1080, 1.5, 'shrug', 'worried', t, rook=True, hat='cap', shirt='#d23b33')
        choice_buttons(ctx, 'Dive out now', 'Wait months on the ledge', t=t, y=1170, appear=eout(lt / 0.6))
        big_text(ctx, 'COMMENT A OR B', 1660, 62, eout((lt - 0.6) / 0.4), color=(255, 210, 120))
    elif sc == 'follow':
        follow_screen(ctx, lt, hat='cap')


LABELS = {'hook': 'JULY 2018', 'hook2': 'JULY 2018', 'field': 'JUNE 23, 2018', 'mouth': 'THAM LUANG CAVE', 'rain': 'MONSOON',
          'flood': 'JUNE 23', 'ledge': 'DAY 2', 'days': lambda lt, s: 'TRAPPED', 'light': 'JULY 2', 'diver': 'JULY 2',
          'found': 'JULY 2', 'tunnel': 'THE WAY OUT', 'squeeze': 'UNDERWATER', 'memorial': 'JULY 6', 'o2': 'RUNNING OUT'}
NOCAP = ('vote', 'follow', 'choice', 'choiceA', 'choiceB')

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'stills':
        import json
        L = json.load(open('ep8/lines.json'))
        sc = scenes_from_lines(L)
        ts = [s['start'] + min(1.2, (s['end'] - s['start']) * 0.6) for s in sc]
        if len(sys.argv) > 2: ts = [float(x) for x in sys.argv[2].split(',')]
        stills, total, _ = render('ep8', 11, draw, LABELS, None, no_caption=NOCAP, t_only=ts)
        contact(stills, 'ep8/sheet.png', cols=6, w=180)
        print('total', total, len(ts))
    else:
        _, total, _ = render('ep8', 11, draw, LABELS, 'ep8/video.mp4', no_caption=NOCAP)
        print('rendered', total)
