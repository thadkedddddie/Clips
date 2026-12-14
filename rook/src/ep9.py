import sys, math, random
import rk
from rk import *

R = random.Random(9)
BLD = []
x = -300
while x < W + 300:
    w = R.uniform(60, 140); h = R.uniform(180, 560)
    BLD.append((x, w, h, R.choice(['#5b6b82', '#6b7a90', '#4e5c72', '#7a879b']))); x += w + R.uniform(-10, 8)
SNOW = [(R.uniform(0, W), R.uniform(0, H), R.uniform(2, 6)) for _ in range(110)]
GEESE = [(R.uniform(-1, 1), R.uniform(-1, 1)) for _ in range(14)]
PILOT = dict(rook=True, hat='pilot', shirt='#ffffff')


def cam(ctx, z, cx, cy, sx=0, sy=0):
    ctx.translate(W / 2 + sx, H / 2 + sy); ctx.scale(z, z); ctx.translate(-cx, -cy)


def shake(t, a): return a * math.sin(t * 53) * math.sin(t * 7.3), a * math.cos(t * 47) * math.sin(t * 5.1)


def winter_sky(ctx, top='#9fb3c8', bot='#dfe7ee'):
    vgrad(ctx, -400, H + 400, top, bot, -400, W + 400)


def skyline(ctx, base, t, s=1.0, haze=0.0):
    for x, w, h, c in BLD:
        ctx.rectangle(x, base - h * s, w, h * s); fill_stroke(ctx, c, 4)
        for wy in range(int(base - h * s) + 18, int(base) - 10, 34):
            for wx in range(int(x) + 12, int(x + w) - 12, 26):
                ctx.rectangle(wx, wy, 12, 16); ctx.set_source_rgba(1, 0.95, 0.7, 0.35); ctx.fill()
    if haze:
        ctx.rectangle(-400, base - 700, W + 800, 700); ctx.set_source_rgba(0.85, 0.9, 0.95, haze); ctx.fill()


def snow(ctx, t, a=0.8):
    for x, y, r in SNOW:
        ctx.set_source_rgba(1, 1, 1, a); circle(ctx, (x + 30 * math.sin(t + y)) % W, (y + t * 90 * r / 3) % H, r); ctx.fill()


def plane(ctx, x, y, s, ang, t, smoke=0.0, fire=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    if smoke:
        for i in range(14):
            a = i / 14
            ctx.set_source_rgba(0.35, 0.35, 0.38, 0.5 * (1 - a) * smoke)
            circle(ctx, -40 - i * 55 - (t * 120 % 55), 70 + 18 * math.sin(i + t * 3), 22 + i * 4); ctx.fill()
    # tail fin
    ctx.move_to(-300, -30); ctx.line_to(-370, -170); ctx.line_to(-310, -170); ctx.line_to(-220, -30); ctx.close_path(); fill_stroke(ctx, '#1f3b73', 6)
    # body
    ctx.move_to(-340, -40); ctx.line_to(260, -45); ctx.curve_to(340, -45, 370, 0, 370, 10); ctx.curve_to(360, 40, 320, 45, 260, 45)
    ctx.line_to(-300, 40); ctx.curve_to(-340, 30, -350, -20, -340, -40); ctx.close_path(); fill_stroke(ctx, '#f4f6f8', 6)
    ctx.rectangle(-320, 8, 620, 14); rgb(ctx, '#1f3b73'); ctx.fill()
    for wx in range(-250, 240, 40):
        rrect(ctx, wx, -22, 18, 20, 6); rgb(ctx, '#2b3f5c'); ctx.fill()
    rrect(ctx, 300, -28, 40, 22, 8); rgb(ctx, '#2b3f5c'); ctx.fill()
    # wing + engine
    ctx.move_to(-40, 20); ctx.line_to(80, 20); ctx.line_to(-80, 120); ctx.line_to(-150, 120); ctx.close_path(); fill_stroke(ctx, '#c9d1da', 5)
    rrect(ctx, -30, 50, 120, 52, 24); fill_stroke(ctx, '#d6dce3', 5)
    circle(ctx, 90, 76, 22); fill_stroke(ctx, '#333', 4)
    if fire:
        for i in range(6):
            ctx.set_source_rgba(1, 0.45 + 0.1 * i, 0.1, 0.8 * fire)
            circle(ctx, -40 - i * 18 + 6 * math.sin(t * 30 + i), 76 + 8 * math.sin(t * 25 + i), 22 - i * 3); ctx.fill()
    ctx.restore()


def cockpit_frame(ctx):
    # dark frame with two windshield panes
    ctx.rectangle(-400, -400, W + 800, H + 800)
    for (x0, x1) in ((60, 520), (560, 1020)):
        ctx.move_to(x0 + 40, 560); ctx.line_to(x1 - 40, 560); ctx.line_to(x1, 1050); ctx.line_to(x0, 1050); ctx.close_path()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); rgb(ctx, '#2a2f38'); ctx.fill(); ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    for (x0, x1) in ((60, 520), (560, 1020)):
        ctx.move_to(x0 + 40, 560); ctx.line_to(x1 - 40, 560); ctx.line_to(x1, 1050); ctx.line_to(x0, 1050); ctx.close_path()
        ctx.set_line_width(10); rgb(ctx, INK); ctx.stroke()
    # dashboard
    rrect(ctx, -40, 1080, W + 80, 900, 40); fill_stroke(ctx, '#3a414d', 6)
    for i, x in enumerate((180, 400, 680, 900)):
        rrect(ctx, x - 80, 1140, 160, 120, 12); fill_stroke(ctx, '#0e1a24', 4)
        ctx.set_line_width(4); rgb(ctx, '#3fe08a'); ctx.move_to(x - 60, 1200); ctx.line_to(x + 60, 1200 + 20 * math.sin(i)); ctx.stroke()


def map_scene(ctx, t, k):
    rgb(ctx, '#cfd9c3'); ctx.paint()
    # rivers
    ctx.set_line_width(170); rgb(ctx, '#7fb0d6'); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(330, 300); ctx.curve_to(310, 900, 360, 1300, 300, 1900); ctx.stroke()   # Hudson
    ctx.set_line_width(110); ctx.move_to(640, 1900); ctx.curve_to(700, 1400, 820, 1100, 1200, 900); ctx.stroke()  # East River
    # Manhattan
    ctx.move_to(420, 300); ctx.curve_to(470, 700, 560, 1100, 560, 1700); ctx.line_to(470, 1750); ctx.curve_to(430, 1200, 400, 800, 420, 300)
    ctx.close_path(); fill_stroke(ctx, '#b9b2a6', 5)
    big_text(ctx, 'MANHATTAN', 1000, 40, 1.0, color=(60, 60, 60))
    ctx.save(); ctx.translate(-300, 0); big_text(ctx, 'HUDSON', 1300, 44, 1.0, color=(30, 80, 140)); ctx.restore()
    # LaGuardia
    ctx.save(); ctx.translate(880, 700); ctx.rotate(-0.4)
    rrect(ctx, -110, -16, 220, 32, 10); fill_stroke(ctx, '#555', 4); rrect(ctx, -16, -110, 32, 220, 10); fill_stroke(ctx, '#555', 4)
    ctx.restore()
    ctx.save(); ctx.translate(340, 0); big_text(ctx, 'LAGUARDIA', 560, 44, 1.0, color=(255, 122, 43)); ctx.restore()
    # plane icon + dashed path back
    px, py = 640, 900
    ctx.set_dash([18, 14]); ctx.set_line_width(8); rgb(ctx, '#e03b2f')
    ctx.move_to(px, py); ctx.curve_to(760, 980, 900, 880, lerp(px, 820, ease(k / 0.6)), lerp(py, 760, ease(k / 0.6))); ctx.stroke(); ctx.set_dash([])
    plane_icon(ctx, px, py, 0.5 + 0.1 * math.sin(t * 3))
    if k > 0.55:
        kk = back((k - 0.55) / 0.2)
        ctx.save(); ctx.translate(770, 820); ctx.scale(kk, kk)
        ctx.set_line_width(22); rgb(ctx, '#e03b2f'); ctx.move_to(-50, -50); ctx.line_to(50, 50); ctx.move_to(50, -50); ctx.line_to(-50, 50); ctx.stroke()
        ctx.restore()


def plane_icon(ctx, x, y, s):
    ctx.save(); ctx.translate(x, y); ctx.rotate(-2.2); ctx.scale(s, s)
    ctx.move_to(0, -90); ctx.curve_to(15, -80, 15, 60, 0, 80); ctx.curve_to(-15, 60, -15, -80, 0, -90); fill_stroke(ctx, (1, 1, 1), 5)
    ctx.move_to(-90, 10); ctx.line_to(90, 10); ctx.line_to(0, -20); ctx.close_path(); fill_stroke(ctx, (1, 1, 1), 5)
    ctx.restore()


def choice_bg(ctx, t):
    vgrad(ctx, 0, H, '#3b2a20', '#140e0a'); vignette(ctx, 0.5)


DARKS = {'choice', 'choiceA', 'choiceB', 'vote', 'cockpit', 'geese', 'thud', 'atc', 'clock'}


def draw(ctx, sc, lt, t, sub, dur, line):
    k = lt / dur
    rk.RIM[0] = (0.93, 0.85, 0.7, 0.55) if sc in DARKS else None
    if sc == 'hook':
        winter_sky(ctx, '#7f93aa', '#cfd9e3')
        ctx.save(); cam(ctx, lerp(1.0, 1.1, k), 540, 1100)
        skyline(ctx, 1650, t, 1.2, 0.15)
        water(ctx, 1640, t, '#6e8aa3', '#40566b', amp=4, x0=-400, x1=W + 400)
        plane(ctx, lerp(700, 420, k), lerp(900, 1030, k), 1.1, 0.12, t, smoke=1.0)
        ctx.restore(); vignette(ctx, 0.5, (0.45, 0, 0)); snow(ctx, t, 0.5)
    elif sc == 'cockpit':
        winter_sky(ctx); skyline(ctx, 1150, t, 0.6, 0.3)
        cockpit_frame(ctx)
        person(ctx, 330, 1700, 1.3, 'stand', 'smile', t, **PILOT)
        person(ctx, 800, 1700, 1.2, 'stand', 'smile', t + 1, hat='pilot', shirt='#ffffff')
        kk = back(clamp((t - L[1]['start'] - 1.2) / 0.4)) if False else back(clamp((lt - 1.4) / 0.4))
        ctx.save(); ctx.translate(560, 1450); ctx.rotate(-0.08); ctx.scale(kk, kk)
        rrect(ctx, -170, -70, 340, 140, 30); fill_stroke(ctx, ORANGE, 7)
        big_text(ctx, '155 ON BOARD', 8, 52, 1.0); ctx.restore()
    elif sc == 'takeoff':
        winter_sky(ctx); skyline(ctx, 1500, t, 0.7, 0.35)
        vgrad(ctx, 1500, H, '#e9eef2', '#b8c4cf')
        ctx.rectangle(-50, 1560, W + 100, 90); rgb(ctx, '#4a4f57'); ctx.fill()
        for i in range(8): ctx.rectangle(i * 160 - (t * 300 % 160), 1600, 80, 10); rgb(ctx, (1, 1, 1)); ctx.fill()
        plane(ctx, lerp(200, 760, ease(k)), lerp(1520, 1150, ease(k)), 0.85, -0.18 * ease(k / 0.3), t)
        snow(ctx, t)
        rrect(ctx, 80, 760, 210, 120, 26); fill_stroke(ctx, (1, 1, 1), 6)
        big_text(ctx, '20°F', 826, 66, 1.0, color=(40, 110, 200)) if False else None
        ctx.save(); ctx.translate(-355, 0); big_text(ctx, '20°F', 826, 66, 1.0, color=(40, 110, 200)); ctx.restore()
    elif sc in ('geese', 'thud'):
        sx, sy = shake(t, 0 if sc == 'geese' else 14)
        ctx.save(); cam(ctx, 1.0, 540, 960, sx, sy)
        winter_sky(ctx); skyline(ctx, 1150, t, 0.5, 0.4)
        grow = ease(k) if sc == 'geese' else 1.3
        for i, (gx, gy) in enumerate(GEESE):
            s = 0.25 + grow * 1.3
            x = 540 + gx * 380 * s; y = 800 + gy * 160 * s
            fl = math.sin(t * 14 + i) * 0.6
            ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
            ctx.move_to(-60, -20 * fl); ctx.curve_to(-30, 0, -10, 0, 0, 0); ctx.curve_to(10, 0, 30, 0, 60, -20 * fl)
            ctx.set_line_width(10); rgb(ctx, '#3a3530'); ctx.stroke()
            circle(ctx, 0, 0, 12); rgb(ctx, '#3a3530'); ctx.fill(); ctx.restore()
        if sc == 'thud':
            for i in range(min(3, int(lt / 0.45) + 1)):
                cx = [300, 760, 480][i]; cy = [760, 820, 950][i]
                ctx.set_line_width(5); ctx.set_source_rgba(1, 1, 1, 0.9)
                for a in range(8):
                    ctx.move_to(cx, cy); ctx.line_to(cx + math.cos(a * 0.8) * 90, cy + math.sin(a * 0.8) * 90)
                ctx.stroke()
                rgb(ctx, '#7a4a3a', 0.8); circle(ctx, cx, cy, 26); ctx.fill()
        cockpit_frame(ctx)
        person(ctx, 330, 1700, 1.3, 'scared' if sc == 'thud' else 'point', 'scared' if sc == 'thud' else 'shock', t, **PILOT)
        ctx.restore()
        if sc == 'thud' and (lt % 0.45) < 0.08:
            ctx.set_source_rgba(1, 0.2, 0.1, 0.35); ctx.paint()
    elif sc == 'engines':
        winter_sky(ctx, '#8fa3b8', '#d5dee7')
        ctx.save(); cam(ctx, lerp(2.4, 2.0, k), 600, 1010)
        plane(ctx, 600, 960, 1.3, 0.0, t, smoke=1.0, fire=max(0, 1 - k * 1.6))
        ctx.restore()
        # fan blades slowing
        ang = 40 * (1 - math.exp(-lt * 1.2)) / 1.2
        ctx.save(); ctx.translate(540, 1500); ctx.rotate(ang)
        circle(ctx, 0, 0, 170); fill_stroke(ctx, '#d6dce3', 8)
        for i in range(10):
            ctx.save(); ctx.rotate(i * math.pi / 5); ctx.move_to(0, 0); ctx.curve_to(60, -40, 120, -40, 150, -10); ctx.line_to(20, 10); ctx.close_path()
            fill_stroke(ctx, '#7c8693', 3); ctx.restore()
        circle(ctx, 0, 0, 35); fill_stroke(ctx, '#333', 4); ctx.restore()
        vignette(ctx, 0.5)
    elif sc == 'glide':
        winter_sky(ctx, '#7f93aa', '#cfd9e3')
        ctx.save(); cam(ctx, 1.0, 540, 960)
        skyline(ctx, 1700, t, 1.35, 0.1)
        plane(ctx, lerp(820, 300, k), lerp(820, 960, k), 0.75, 0.1, t, smoke=0.8)
        ctx.restore()
        alt = int(lerp(2900, 1900, k) / 50) * 50
        rrect(ctx, 290, 1380, 500, 130, 30); fill_stroke(ctx, '#111', 6)
        big_text(ctx, f'{alt:,} FT', 1452, 80, 1.0, color=(255, 90, 70))
        snow(ctx, t, 0.5)
    elif sc == 'atc':
        vgrad(ctx, 0, H, '#24303d', '#0f151c')
        for i in range(4):
            rr = (t * 260 + i * 130) % 520
            ctx.set_line_width(8); ctx.set_source_rgba(0.5, 0.9, 1, 0.6 * (1 - rr / 520)); ctx.arc(540, 1020, rr + 40, math.pi * 1.15, math.pi * 1.85); ctx.stroke()
        person(ctx, 540, 1650, 1.5, 'point', 'talk', t)
        ctx.set_line_width(8); rgb(ctx, '#222'); ctx.arc(540, 1650 - 375, 80, math.pi, 2 * math.pi); ctx.stroke()
        circle(ctx, 540 + 70, 1650 - 340, 18); fill_stroke(ctx, '#333', 4)
        rrect(ctx, 120, 1660, 840, 160, 30); fill_stroke(ctx, '#3a414d', 6)
        for i in range(6):
            rgb(ctx, '#3fe08a' if (int(t * 4) + i) % 3 else '#e03b2f'); circle(ctx, 220 + i * 130, 1740, 18); ctx.fill()
    elif sc == 'map':
        rgb(ctx, '#cfd9c3'); ctx.paint(); ctx.save(); ctx.translate(0, 260); map_scene(ctx, t, k); ctx.restore()
    elif sc == 'river':
        winter_sky(ctx, '#8fa3b8', '#d5dee7')
        ctx.save(); cam(ctx, lerp(1.0, 1.15, k), 540, 1200)
        # NJ left low, Manhattan right tall
        for x, w, h, c in BLD:
            if x > 620:
                ctx.rectangle(x, 1280 - h * 1.3, w, h * 1.3); fill_stroke(ctx, c, 4)
            elif x < 300:
                ctx.rectangle(x, 1280 - h * 0.4, w, h * 0.4); fill_stroke(ctx, c, 4)
        ctx.move_to(-400, 1280); ctx.line_to(W + 400, 1280); ctx.line_to(W + 400, H + 400); ctx.line_to(-400, H + 400); ctx.close_path()
        rgb(ctx, '#55708a'); ctx.fill()
        ctx.move_to(250, 1280); ctx.line_to(700, 1280); ctx.line_to(1300, H + 400); ctx.line_to(-400, H + 400); ctx.close_path()
        g = cairo.LinearGradient(0, 1280, 0, H); g.add_color_stop_rgb(0, 0.55, 0.68, 0.78); g.add_color_stop_rgb(1, 0.2, 0.3, 0.4)
        ctx.set_source(g); ctx.fill()
        for i in range(10):
            yy = 1300 + i * 60 + (t * 40 % 60); ctx.set_line_width(4); ctx.set_source_rgba(1, 1, 1, 0.3)
            ctx.move_to(540 - 40 - i * 40, yy); ctx.line_to(540 + 40 + i * 40, yy); ctx.stroke()
        ctx.restore()
        rrect(ctx, 650, 1500, 330, 130, 30); fill_stroke(ctx, (1, 1, 1), 6)
        ctx.save(); ctx.translate(275, 0); big_text(ctx, 'WATER 36°F', 1568, 50, 1.0, color=(40, 110, 200)); ctx.restore()
        snow(ctx, t, 0.6)
    elif sc == 'clock':
        vgrad(ctx, 0, H, '#3a1d1a', '#120807')
        rem = max(0, 180 - lt * 9)
        circle(ctx, 540, 1000, 300); fill_stroke(ctx, '#1d1d22', 12)
        ctx.set_line_width(40); rgb(ctx, '#e03b2f'); ctx.arc(540, 1000, 250, -math.pi / 2, -math.pi / 2 + 2 * math.pi * rem / 180); ctx.stroke()
        big_text(ctx, f'{int(rem // 60)}:{int(rem % 60):02d}', 1010, 150, 1.0)
        person(ctx, 540, 1800, 1.2, 'scared', 'worried', t, **PILOT)
        vignette(ctx, 0.5, (0.5, 0, 0))
    elif sc == 'choice':
        choice_bg(ctx, t)
    elif sc in ('choiceA', 'choiceB'):
        choice_bg(ctx, t)
        ctx.save(); rrect(ctx, 90, 220, 900, 860, 34); ctx.clip()
        if sc == 'choiceA':
            ctx.save(); ctx.translate(0, -200); map_scene(ctx, t, 0.3); ctx.restore()
        else:
            ctx.save(); ctx.translate(0, -560); ctx.scale(1, 1)
            winter_sky(ctx, '#8fa3b8', '#d5dee7'); skyline(ctx, 1180, t, 0.9, 0.2)
            water(ctx, 1180, t, '#6e8aa3', '#40566b', amp=6, x0=-200, x1=W + 200)
            plane(ctx, lerp(900, 520, ease(lt / dur)), lerp(1000, 1165, ease(lt / dur)), 0.7, 0.05, t)
            ctx.restore()
        ctx.restore()
        rrect(ctx, 90, 220, 900, 860, 34); ctx.set_line_width(8); rgb(ctx, (1, 1, 1)); ctx.stroke()
        choice_buttons(ctx, 'Turn back for the runway', 'Land in the Hudson', active='A' if sc == 'choiceA' else 'B', t=t, y=1170)
    elif sc == 'vote':
        choice_bg(ctx, t)
        big_text(ctx, 'WHAT DO YOU DO?', 420, 96, eout(lt / 0.35))
        person(ctx, 540, 1080, 1.5, 'shrug', 'worried', t, **PILOT)
        choice_buttons(ctx, 'Turn back for the runway', 'Land in the Hudson', t=t, y=1170, appear=eout(lt / 0.6))
        big_text(ctx, 'COMMENT A OR B', 1660, 62, eout((lt - 0.6) / 0.4), color=(255, 210, 120))
    elif sc == 'follow':
        follow_screen(ctx, lt, hat='pilot')


import json
L = json.load(open('/home/claude/rook/ep9/lines.json'))
LABELS = {'hook': 'JAN 15, 2009', 'cockpit': 'FLIGHT 1549', 'takeoff': 'LAGUARDIA', 'geese': '3:27 PM', 'thud': '3:27 PM',
          'engines': 'BOTH ENGINES', 'glide': 'NO POWER', 'atc': 'AIR TRAFFIC', 'map': 'NEW YORK', 'river': 'HUDSON RIVER', 'clock': '3 MINUTES'}
NOCAP = ('vote', 'follow', 'choiceA', 'choiceB')

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        sc = scenes_from_lines(L)
        ts = [s['start'] + min(1.2, (s['end'] - s['start']) * 0.6) for s in sc]
        st, total, _ = render('ep9', 12, draw, LABELS, None, no_caption=NOCAP, t_only=ts)
        contact(st, 'ep9/sheet.png', cols=6, w=180); print(total)
    else:
        render('ep9', 12, draw, LABELS, 'ep9/video.mp4', no_caption=NOCAP); print('done')
