import sys, math, random, json
import rk
from rk import *
R = random.Random(16)
DUST = [(R.uniform(0, W), R.uniform(1150, 1750), R.uniform(30, 90), R.uniform(.4, 1.3)) for _ in range(26)]
TREES = [(i * 330 + R.uniform(-60, 60), R.uniform(.8, 1.2)) for i in range(9)]
CROWD = [(R.uniform(-20, W + 20), r, R.choice(['#7b5a45', '#94704f', '#5e6b78', '#a8553f', '#6f7f5a', '#c79a4f']), R.random()) for r in range(4) for _ in range(15)]
CONF = [(R.uniform(0, W), R.uniform(0, H), R.choice(['#ff7a2b', '#f6c945', '#36a852', '#e8e8e8', '#c8312f']), R.uniform(0, 6)) for _ in range(90)]
FRED = dict(shirt='#f4efe2'); ROOK = dict(rook=True, shirt='#f4efe2')
G = 1560


def cam(ctx, z, cx, cy, sx=0, sy=0):
    ctx.translate(cx + sx, cy + sy); ctx.scale(z, z); ctx.translate(-cx, -cy)


def sun(ctx, x, y, t, s=1.0):
    glow(ctx, x, y, 420 * s, '#fff0b0', .75)
    ctx.save(); ctx.translate(x, y); ctx.rotate(t * .2)
    for i in range(12):
        ctx.rotate(math.pi / 6); ctx.move_to(-14 * s, 125 * s); ctx.line_to(14 * s, 125 * s); ctx.line_to(0, (175 + 12 * math.sin(t * 4 + i)) * s); ctx.close_path(); rgb(ctx, '#f6b52e'); ctx.fill()
    ctx.restore(); circle(ctx, x, y, 100 * s); fill_stroke(ctx, '#ffd34d', 6)


def tree(ctx, x, y, s, apples=False):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-20, 0); ctx.line_to(-13, -190); ctx.line_to(13, -190); ctx.line_to(20, 0); ctx.close_path(); fill_stroke(ctx, '#7a5233', 5)
    pts = ((0, -270, 95), (-75, -215, 70), (75, -215, 70))
    for a, b, r in pts: circle(ctx, a, b, r + 5); rgb(ctx, INK); ctx.fill()
    for a, b, r in pts: circle(ctx, a, b, r); rgb(ctx, '#7f9a4a'); ctx.fill()
    if apples:
        for a, b in ((-90, -210), (-35, -290), (30, -230), (80, -260), (95, -195), (-20, -210)): circle(ctx, a, b, 15); fill_stroke(ctx, '#d2382c', 4)
    ctx.restore()


def country(ctx, t, speed=0.0, dust=.35, top='#f2c777', bot='#fbe9bd', sunx=850, suny=860):
    vgrad(ctx, -300, 1400, top, bot, -300, W + 300)
    if sunx is not None: sun(ctx, sunx, suny, t, .8)
    ctx.move_to(-300, 1400)
    for x in range(-300, W + 320, 20): ctx.line_to(x, 1270 + 45 * math.sin((x + t * speed * .1) * .006) + 18 * math.sin((x + t * speed * .1) * .017))
    ctx.line_to(W + 300, 1500); ctx.line_to(-300, 1500); ctx.close_path(); fill_stroke(ctx, '#c9b365', 5)
    for x, s in TREES:
        tree(ctx, (x - t * speed * .45) % 2970 - 300, 1425, s * .75)
    ctx.rectangle(-300, 1420, W + 600, 900); rgb(ctx, '#d9b075'); ctx.fill()
    ctx.set_line_width(6); rgb(ctx, INK); ctx.move_to(-300, 1420); ctx.line_to(W + 300, 1420); ctx.stroke()
    for i in range(14):
        x = (i * 173 - t * speed) % 1500 - 200; y = 1470 + (i * 67) % 400
        ctx.set_line_width(7); rgb(ctx, '#b98d55'); ctx.move_to(x, y); ctx.line_to(x + 70, y); ctx.stroke()
    for x, y, r, v in DUST:
        ctx.set_source_rgba(.93, .8, .58, dust * .55); circle(ctx, (x - t * (speed * .8 + 60) * v) % (W + 300) - 150, y - 20 * math.sin(t * v + x), r); ctx.fill()


def wheel(ctx, x, y, r, a):
    circle(ctx, x, y, r); ctx.set_line_width(16); rgb(ctx, INK); ctx.stroke()
    circle(ctx, x, y, r - 9); ctx.set_line_width(5); rgb(ctx, '#c8a24a'); ctx.stroke()
    for i in range(8):
        ctx.move_to(x, y); ctx.line_to(x + math.cos(a + i * math.pi / 4) * (r - 9), y + math.sin(a + i * math.pi / 4) * (r - 9))
    ctx.set_line_width(5); rgb(ctx, '#8a5a2b'); ctx.stroke(); circle(ctx, x, y, 12); fill_stroke(ctx, '#c8a24a', 4)


def car(ctx, x, y, s, t, passenger=None, driving=True, smoke=False):
    """1904 open car facing right; origin = ground under middle"""
    b = 5 * math.sin(t * 22) if driving else 0
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.save(); ctx.translate(0, b)
    person(ctx, 70, -62, .92, 'point', 'smile', t, hat='sailor', shirt='#6b4a35')
    if passenger: person(ctx, -115, -66, .92, **passenger, t=t)
    # body in front of riders
    ctx.move_to(-250, -75); ctx.line_to(-250, -185); ctx.curve_to(-245, -215, -190, -215, -180, -175); ctx.line_to(-10, -160)
    ctx.line_to(20, -150); ctx.line_to(130, -150); ctx.line_to(140, -190); ctx.line_to(158, -190); ctx.line_to(165, -160); ctx.line_to(290, -150); ctx.line_to(300, -75); ctx.close_path()
    fill_stroke(ctx, '#a83226', 7)
    ctx.set_line_width(5); rgb(ctx, '#f0c04a'); ctx.move_to(-235, -95); ctx.line_to(285, -95); ctx.stroke()
    for i in range(4): ctx.move_to(195 + i * 22, -138); ctx.line_to(195 + i * 22, -108)
    rgb(ctx, INK); ctx.stroke()
    circle(ctx, 300, -165, 24); fill_stroke(ctx, '#f0c04a', 5)
    # steering
    ctx.set_line_width(8); rgb(ctx, INK); ctx.move_to(145, -170); ctx.line_to(112, -225); ctx.stroke(); ctx.set_line_width(9); ctx.move_to(90, -212); ctx.line_to(136, -240); ctx.stroke()
    ctx.restore()
    wheel(ctx, -170, -62, 62, t * 9 if driving else 0); wheel(ctx, 220, -62, 62, t * 9 if driving else 0)
    if smoke:
        for i in range(10):
            a = ((t * .7 + i / 10) % 1); ctx.set_source_rgba(.3, .28, .28, .6 * (1 - a)); circle(ctx, 235 + 30 * math.sin(i * 2 + t), -165 - a * 330, 24 + 55 * a); ctx.fill()
    ctx.restore()


def bib(ctx, x, y, s, n):
    rrect(ctx, x - 23 * s, y - 180 * s, 46 * s, 36 * s, 4); fill_stroke(ctx, (1, 1, 1), 3)
    im = text_cache(n, int(28 * s)); ctx.set_source_surface(im, x - im.get_width() / 2, y - 162 * s - im.get_height() / 2 + 3 * s); ctx.paint()


_tc = {}
def text_cache(n, sz, col=(26, 22, 20), st=0):
    if (n, sz, col, st) not in _tc: _tc[(n, sz, col, st)] = pil_to_surface(text_image(n, sz, color=col, stroke=st))
    return _tc[(n, sz, col, st)]


def label(ctx, txt, x, y, sz=52, col=(255, 255, 255), k=1.0, rot=0, box=None):
    if k <= 0: return
    im = text_cache(txt, sz, col, 0 if box else 8); b = back(k)
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(b, b)
    if box: rrect(ctx, -im.get_width() / 2 - 26, -im.get_height() / 2 - 8, im.get_width() + 52, im.get_height() + 12, 24); fill_stroke(ctx, box, 6)
    ctx.set_source_surface(im, -im.get_width() / 2, -im.get_height() / 2 + (4 if box else 0)); ctx.paint(); ctx.restore()


def stadium(ctx, t, cheer=1.0, mood='happy'):
    vgrad(ctx, 0, 1300, '#f2c777', '#fbe9bd')
    ctx.rectangle(-60, 1090, W + 120, 330); rgb(ctx, '#5a3f2c'); ctx.fill()
    for x, r, c, p in sorted(CROWD, key=lambda q: q[1]):
        y = 960 + r * 105 - abs(math.sin(t * 7 + p * 6)) * 26 * cheer
        rrect(ctx, x - 42, y + 38, 84, 150, 26); fill_stroke(ctx, c, 4)
        if cheer and p > .4:
            ctx.set_line_width(10); rgb(ctx, INK)
            for sx in (-1, 1): ctx.move_to(x + sx * 36, y + 60); ctx.line_to(x + sx * 58, y - 30)
            ctx.stroke()
        circle(ctx, x, y, 38); fill_stroke(ctx, SKIN, 5); face(ctx, x, y, 38, mood, t + p * 9)
        if p < .5: rrect(ctx, x - 48, y - 34, 96, 12, 5); fill_stroke(ctx, '#e2c98d', 4); rrect(ctx, x - 28, y - 62, 56, 30, 6); fill_stroke(ctx, '#e2c98d', 4)
    ctx.rectangle(-60, 1400, W + 120, 36); fill_stroke(ctx, '#8a5a2b', 5)
    ctx.rectangle(-60, 1436, W + 120, 600); rgb(ctx, '#c98a56'); ctx.fill()
    for y in (1610, 1760): ctx.set_line_width(7); rgb(ctx, '#f3e3c4'); ctx.move_to(0, y); ctx.line_to(W, y); ctx.stroke()


def confetti(ctx, t):
    for x, y, c, p in CONF:
        ctx.save(); ctx.translate(x + 30 * math.sin(t * 2 + p), (y + t * 260) % H); ctx.rotate(t * 3 + p); ctx.rectangle(-10, -6, 20, 12); rgb(ctx, c); ctx.fill(); ctx.restore()


def finish_tape(ctx, x, k):
    for px in (x,):
        ctx.rectangle(px, 1180, 16, 380); fill_stroke(ctx, '#8a5a2b', 4)
    label(ctx, 'FINISH', x + 8, 1150, 50, (255, 255, 255), 1, 0, '#a83226')


def bottle(ctx, x, y, s, col, txt, rot=0, skull=False):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    rrect(ctx, -20, -205, 40, 75, 8); fill_stroke(ctx, col, 6); rrect(ctx, -24, -228, 48, 32, 8); fill_stroke(ctx, '#b98d55', 5)
    rrect(ctx, -65, -145, 130, 190, 26); fill_stroke(ctx, col, 7); rrect(ctx, -56, -92, 112, 96, 6); fill_stroke(ctx, '#fff6df', 4)
    if skull:
        circle(ctx, 0, -56, 24); rgb(ctx, INK); ctx.fill(); rrect(ctx, -13, -42, 26, 22, 4); ctx.fill()
        rgb(ctx, '#fff6df'); circle(ctx, -9, -57, 7); ctx.fill(); circle(ctx, 9, -57, 7); ctx.fill()
    im = text_cache(txt, 24); ctx.set_source_surface(im, -im.get_width() / 2, -20 if skull else -62); ctx.paint(); ctx.restore()


def bg_choice(ctx): vgrad(ctx, 0, H, '#5a3a20', '#1d110a'); vignette(ctx, .5)


def panel(ctx, f):
    ctx.save(); rrect(ctx, 90, 220, 900, 860, 34); ctx.clip(); ctx.translate(0, -580); f(); ctx.restore()
    rrect(ctx, 90, 220, 900, 860, 34); ctx.set_line_width(8); rgb(ctx, (1, 1, 1)); ctx.stroke()


def draw(ctx, sc, lt, t, sub, dur, line):
    k = clamp(lt / dur)
    rk.RIM[0] = (.93, .85, .7, .55) if sc in ('choiceA', 'choiceB', 'vote', 'halluc') else None
    if sc == 'hook':
        ctx.save(); cam(ctx, lerp(1, 1.12, k), 540, 1300)
        country(ctx, t, 620, .5)
        for i in range(3): person(ctx, lerp(1500, -900, k) + i * 230, 1540, .95, expr='shock', t=t + i, run=1, shirt=['#8fb0c9', '#d98b5f', '#a7bd7a'][i], flip=False)
        car(ctx, 520, 1690, 1.45, t, dict(pose='wave', expr='happy', **FRED))
        ctx.restore()
        label(ctx, 'OLYMPIC RUNNER', 330, 1040, 44, (26, 22, 20), clamp((lt - .5) / .3), -.05, '#ffffff')
    elif sc == 'start':
        ctx.save(); cam(ctx, lerp(1.0, 1.1, ease(k)), 540, 1450)
        stadium(ctx, t, .5)
        cols = ['#8fb0c9', '#d98b5f', '#a7bd7a', '#e2c044', '#b58ab8']
        for i in range(6): person(ctx, 60 + i * 192, 1610, .95, 'stand', ('smile', 'neutral')[i % 2], t + i, shirt=cols[i % 5])
        person(ctx, 540, 1770, 1.5, 'hands_hips', 'smile', t, **ROOK); bib(ctx, 540, 1770, 1.5, '31')
        ctx.restore()
        kk = clamp((lt - 4.9) / .3)
        if kk > 0: label(ctx, 'YOU', 810, 1330, 74, (255, 255, 255), kk, .08, ORANGE)
    elif sc == 'road':
        country(ctx, t, 420, 1.0, '#f0a94f', '#fbdc9a', 540, 900)
        person(ctx, 540, 1690, 1.6, expr='worried', t=t, run=1, **ROOK); bib(ctx, 540, 1690, 1.6, '31')
        for i in range(5):
            a = (t * 1.4 + i / 5) % 1; rgb(ctx, '#5db3e6', 1 - a); sx = -1 if i % 2 else 1
            circle(ctx, 540 + sx * (80 + 60 * a), 1260 + 90 * a - i * 12, 11); ctx.fill()
        kk = clamp((lt - 3.2) / .3)
        if kk > 0:
            b = back(kk); ctx.save(); ctx.translate(870, 1330); ctx.scale(b, b)
            ctx.move_to(-60, -80); ctx.line_to(60, -80); ctx.line_to(46, 80); ctx.line_to(-46, 80); ctx.close_path(); fill_stroke(ctx, (.92, .97, 1), 7)
            ctx.move_to(-48, 58); ctx.line_to(48, 58); ctx.line_to(44, 76); ctx.line_to(-44, 76); ctx.close_path(); rgb(ctx, '#5db3e6'); ctx.fill()
            ctx.set_line_width(20); rgb(ctx, '#d2382c'); ctx.move_to(-85, -95); ctx.line_to(85, 95); ctx.stroke(); ctx.restore()
    elif sc == 'cramp':
        s = 9 * math.exp(-lt * 2) if lt > 1.2 else 0
        ctx.save(); cam(ctx, lerp(1.05, 1.2, ease(k)), 540, 1450, s * math.sin(t * 60), 0)
        country(ctx, 9, 0, .7)
        ctx.rectangle(180, 1290, 16, 230); fill_stroke(ctx, '#7a5233', 5); label(ctx, 'MILE 9', 188, 1280, 50, (26, 22, 20), 1, -.04, '#f3e3c4')
        if lt < 1.1: person(ctx, 580, 1690, 1.6, expr='worried', t=t * .6, run=1, **ROOK)
        else:
            person(ctx, 580, 1730, 1.6, 'sit', 'scared', t, **ROOK)
            for a in range(6):
                an = -math.pi * .95 + a * .18 * math.pi; r0 = 125 + 12 * math.sin(t * 20)
                for bx in (480, 680):
                    ctx.move_to(bx + math.cos(an) * 34, 1650 + math.sin(an) * 34); ctx.line_to(bx + math.cos(an) * 66, 1650 + math.sin(an) * 66)
            ctx.set_line_width(8); rgb(ctx, '#d2382c'); ctx.stroke()
        ctx.restore()
    elif sc == 'car':
        ctx.save(); cam(ctx, 1.05, 540, 1400); country(ctx, 9, 0, .5)
        e = eout(lt / 1.1); car(ctx, lerp(-420, 400, e), 1640, 1.3, t, None, lt < 1.1)
        person(ctx, 900, 1740, 1.35, 'shrug', 'shock' if lt < 1.5 else 'smile', t, flip=True, **ROOK); ctx.restore()
        kk = clamp((lt - 1.45) / .3)
        if kk > 0:
            y = 1170 + 12 * math.sin(t * 6); label(ctx, 'EMPTY SEAT', 270, y - 60, 50, (255, 255, 255), kk, 0, ORANGE)
            ctx.move_to(225, y); ctx.line_to(315, y); ctx.line_to(270, y + 62); ctx.close_path(); fill_stroke(ctx, ORANGE, 6)
    elif sc in ('choiceA', 'choiceB'):
        bg_choice(ctx)
        def a(): country(ctx, t, 500, .5, sunx=880, suny=940); car(ctx, 500, 1600, 1.2, t, dict(pose='wave', expr='happy', **ROOK))
        def b(): country(ctx, t, 420, 1.0, '#f0a94f', '#fbdc9a', 880, 940); person(ctx, 540, 1610, 1.6, expr='worried', t=t, run=1, **ROOK)
        panel(ctx, a if sc == 'choiceA' else b)
        choice_buttons(ctx, 'Get in the car', 'Keep running', active=sc[-1], t=t, y=1170)
    elif sc == 'vote':
        bg_choice(ctx); big_text(ctx, 'WHAT DO YOU DO?', 420, 96, eout(lt / .35))
        person(ctx, 540, 1080, 1.5, 'shrug', 'worried', t, **ROOK)
        choice_buttons(ctx, 'Get in the car', 'Keep running', t=t, y=1170, appear=1)
        big_text(ctx, 'COMMENT A OR B', 1660, 62, eout((lt - .3) / .4), color=(255, 210, 120))
    elif sc == 'ride':
        country(ctx, t, 760, .55)
        for i in range(4):
            x = lerp(1250 + i * 420, -900 + i * 420, k); person(ctx, x, 1540, .95, expr=('shock', 'sad')[i % 2], t=t + i * .3, run=1, shirt=['#8fb0c9', '#d98b5f', '#a7bd7a', '#b58ab8'][i])
        car(ctx, 520, 1700, 1.45, t, dict(pose='wave', expr='happy', **FRED))
        label(ctx, 'FRED LORZ', 300, 1010, 46, (26, 22, 20), clamp((lt - .5) / .3), -.05, '#ffffff')
        if lt > 2.6: label(ctx, f'{int(lerp(0, 11, ease((lt - 2.6) / 1.4)))} MILES', 800, 1010, 60, (255, 255, 255), clamp((lt - 2.6) / .3), .04, ORANGE)
    elif sc == 'broke':
        if lt < 1.75:
            country(ctx, 9, 0, .5); car(ctx, 480, 1690, 1.4, t, dict(pose='shrug', expr='shock', **FRED), False, True)
        else:
            stadium(ctx, t, 1.0); l2 = lt - 1.75; finish_tape(ctx, 760, 0)
            person(ctx, lerp(-60, 640, eout(l2 / 1.6)), 1740, 1.6, expr='happy', t=t, run=1 if l2 < 1.5 else 0, pose='up', **FRED)
            label(ctx, '1ST?!', 300, 1200, 96, (255, 255, 255), clamp((l2 - 1.2) / .3), -.08, ORANGE)
    elif sc == 'crowd':
        caught = lt > 2.75
        stadium(ctx, t, 0 if caught else 1.3, 'shock' if caught else 'happy')
        rrect(ctx, 330, 1680, 420, 130, 8); fill_stroke(ctx, '#f3e3c4', 6); label(ctx, '1', 540, 1745, 80, (26, 22, 20), 1, 0, '#f3e3c4')
        person(ctx, 540, 1680, 1.45, 'scared' if caught else 'up', 'scared' if caught else 'happy', t, **FRED)
        if not caught:
            person(ctx, 860, 1760, 1.35, 'point', 'smile', t, hat='sailor', shirt='#33405a', flip=True)
            circle(ctx, 690, 1510, 34); fill_stroke(ctx, '#f6c945', 6); confetti(ctx, t)
        else:
            person(ctx, 170, 1760, 1.45, 'point', 'talk', t, shirt='#6b4a35')
            label(ctx, 'HE TOOK A CAR!', 400, 1040, 66, (26, 22, 20), clamp((lt - 2.75) / .25), -.05, '#ffffff')
    elif sc == 'hicks':
        country(ctx, 9 + t * .3, 60, .8, '#f0a94f', '#fbdc9a')
        w = 14 * math.sin(t * 3)
        person(ctx, 540 + w, 1700, 1.6, expr='sad', t=t * .45, run=1, shirt='#f4efe2', head_c=(.86, .9, .72)); bib(ctx, 540 + w, 1700, 1.6, '20')
        person(ctx, 270, 1720, 1.5, 'point', 'neutral', t, hat='sailor', shirt='#6b4a35'); person(ctx, 830, 1720, 1.5, 'point', 'neutral', t + 1, hat='sailor', shirt='#33405a', flip=True)
        label(ctx, 'THOMAS HICKS', 540, 1080, 46, (26, 22, 20), clamp((lt - .6) / .3), 0, '#ffffff')
        k1 = clamp((lt - 2.9) / .3); k2 = clamp((lt - 3.9) / .3)
        if k1 > 0: bottle(ctx, 125, 1215, 1.0 * back(k1), '#6fa06a', 'POISON', -.1 + .05 * math.sin(t * 5), True)
        if k2 > 0: bottle(ctx, 955, 1215, 1.0 * back(k2), '#b0622a', 'BRANDY', .15 + .05 * math.sin(t * 5))
    elif sc == 'halluc':
        vgrad(ctx, 0, H, '#7b3f8f', '#e07a3f')
        ctx.save(); ctx.translate(540, 1300); ctx.rotate(t * .7)
        for i in range(12): ctx.move_to(0, 0); ctx.arc(0, 0, 1800, i * math.pi / 6, i * math.pi / 6 + math.pi / 12); ctx.close_path(); ctx.set_source_rgba(*[(1, .85, .3), (.4, .9, .7), (1, .5, .6)][i % 3], .35); ctx.fill()
        ctx.restore()
        for i in range(3):
            o = (0, -120, 120)[i] * math.sin(t * 3); person(ctx, 540 + o, 1720, 1.75, 'stand', 'shock', t, shirt='#f4efe2', head_c=(.86, .9, .72), alpha=1) if i == 0 else None
        for i in range(6):
            an = t * 2 + i * math.pi / 3; x = 540 + 340 * math.cos(an); y = 1270 + 110 * math.sin(an)
            circle(ctx, x, y, 30); fill_stroke(ctx, ['#f6c945', '#5db3e6', '#d2382c'][i % 3], 5); face(ctx, x, y, 30, 'happy', t)
    elif sc in ('apples', 'fourth'):
        if sc == 'apples':
            country(ctx, 9, 0, .25); tree(ctx, 250, 1640, 2.0, True)
            if lt < 1.75:
                person(ctx, 640, 1720, 1.6, 'wave', 'smile' if lt < 1.1 else 'sad', t, hat='tricorn' if False else None, shirt='#ffffff', head_c=SKIN if lt < 1.1 else (.72, .84, .55))
                circle(ctx, 768, 1290, 32); fill_stroke(ctx, '#d2382c', 6); label(ctx, 'FELIX CARVAJAL', 720, 1120, 44, (26, 22, 20), clamp(lt / .3), .03, '#ffffff')
            else:
                ctx.save(); ctx.translate(480, 1700); ctx.rotate(math.pi / 2 * .97); ctx.translate(0, 0); person(ctx, 0, -10, 1.5, 'stand', 'happy', t, shirt='#ffffff', head_c=(.72, .84, .55)); ctx.restore()
                for i in range(3):
                    a = (t * .6 + i / 3) % 1; label(ctx, 'Z', 850 + 70 * a, 1580 - 330 * a, int(60 + i * 18), (255, 255, 255), 1, .15)
        else:
            stadium(ctx, t, 1.0); finish_tape(ctx, 830, 0)
            person(ctx, lerp(150, 560, eout(lt / .9)), 1740, 1.6, 'up', 'happy', t, run=1 if lt < .8 else 0, shirt='#ffffff')
            label(ctx, '4TH!', 300, 1200, 110, (255, 255, 255), clamp((lt - .55) / .25), -.08, ORANGE)
    elif sc == 'stat':
        vgrad(ctx, 0, H, '#f2c777', '#d9a25a')
        for i in range(32):
            c, r = i % 8, i // 8; x = 142 + c * 114; y = 1010 + r * 215
            out = i >= 14 and lt > 1.15 + (i - 14) * .035
            person(ctx, x, y, .66, 'stand', 'sad' if out else 'smile', t + i, shirt='#8d8579' if out else '#ff7a2b', head_c=(.7, .66, .6) if out else SKIN)
            if out:
                ctx.set_line_width(12); rgb(ctx, '#d2382c'); ctx.move_to(x - 38, y - 150); ctx.line_to(x + 38, y - 30); ctx.move_to(x + 38, y - 150); ctx.line_to(x - 38, y - 30); ctx.stroke()
    elif sc == 'boston':
        stadium(ctx, t, 1.2); finish_tape(ctx, 900, 0)
        person(ctx, lerp(120, 560, ease(lt / 2.4)), 1740, 1.65, 'up', 'happy', t, run=1 if lt < 2.4 else 0, **FRED)
        confetti(ctx, t) if lt > 1.6 else None
        label(ctx, 'BOSTON 1905', 300, 1080, 60, (255, 255, 255), clamp((lt - .9) / .3), -.05, '#2f5da8')
        if lt > 2.6: label(ctx, 'NO CAR', 270, 1215, 70, (255, 255, 255), clamp((lt - 2.6) / .25), .08, ORANGE)
    elif sc == 'follow':
        follow_screen(ctx, lt)


LABELS = {'hook': 'TRUE STORY', 'start': 'AUG 30, 1904', 'road': 'ST. LOUIS', 'cramp': 'MILE 9', 'car': 'MILE 9', 'ride': 'WHAT HAPPENED', 'broke': 'WHAT HAPPENED',
          'crowd': 'WHAT HAPPENED', 'hicks': 'THE WINNER', 'halluc': 'THE WINNER', 'apples': '4TH PLACE', 'fourth': '4TH PLACE', 'stat': '1904 MARATHON', 'boston': '1905'}
NOCAP = ('vote', 'follow', 'choiceA', 'choiceB')
if __name__ == '__main__':
    L = json.load(open('ep16/lines.json'))
    if sys.argv[1] == 'stills':
        ts = []
        for s in scenes_from_lines(L):
            d = s['end'] - s['start']; ts += [s['start'] + d * .3, s['start'] + d * .88]
        st, total, _ = render('ep16', 16, draw, LABELS, None, no_caption=NOCAP, t_only=ts)
        contact(st[:18], 'ep16/s1.png', 6, 300); contact(st[18:], 'ep16/s2.png', 6, 300); print(total)
    else: render('ep16', 16, draw, LABELS, 'ep16/video.mp4', no_caption=NOCAP); print('done')
