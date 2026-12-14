import sys, math, random, json
import rk
from rk import *

R = random.Random(10)
STARS = [(R.uniform(0, W), R.uniform(0, 1100), R.uniform(1.5, 4)) for _ in range(90)]
SAILOR = dict(rook=True, hat='sailor', shirt='#e9e2cf')
L = json.load(open('/home/claude/rook/ep10/lines.json'))


def cam(ctx, z, cx, cy, sx=0, sy=0):
    ctx.translate(W / 2 + sx, H / 2 + sy); ctx.scale(z, z); ctx.translate(-cx, -cy)


def shake(t, a): return a * math.sin(t * 53) * math.sin(t * 7.3), a * math.cos(t * 47) * math.sin(t * 5.1)


def sky(ctx, mode, t):
    if mode == 'day': vgrad(ctx, -400, 1400, '#6cc2ef', '#d4f1ff', -400, W + 400)
    elif mode == 'dawn': vgrad(ctx, -400, 1400, '#4b3d78', '#f6a15a', -400, W + 400)
    elif mode == 'night':
        vgrad(ctx, -400, 1400, '#0b1230', '#26305a', -400, W + 400)
        for x, y, r in STARS:
            ctx.set_source_rgba(1, 1, 0.9, 0.5 + 0.5 * math.sin(t * 2 + x)); circle(ctx, x, y, r); ctx.fill()


def sea(ctx, y, t, mode='day'):
    c0, c1 = {'day': ('#2f86c4', '#164d7a'), 'dawn': ('#5e5a8a', '#22234a'), 'night': ('#1a2a55', '#070b1c')}[mode]
    water(ctx, y, t, c0, c1, amp=10, x0=-400, x1=W + 400)


def ship(ctx, x, y, s, t, roll=0.04, mode='day'):
    ctx.save(); ctx.translate(x, y); ctx.rotate(roll * math.sin(t * 1.3)); ctx.scale(s, s)
    # masts + sails
    for mx, mh in ((-220, 520), (0, 600), (200, 480)):
        ctx.set_line_width(12); rgb(ctx, '#4a3322'); ctx.move_to(mx, -60); ctx.line_to(mx, -60 - mh); ctx.stroke()
        for j, (w, top) in enumerate(((210, 0.25), (170, 0.55), (120, 0.8))):
            yy = -60 - mh * (1 - top) - 60
            ctx.move_to(mx - w / 2, yy - 110); ctx.curve_to(mx - w / 2 - 15, yy - 40, mx - w / 2 - 15, yy - 20, mx - w / 2 + 5, yy)
            ctx.line_to(mx + w / 2 - 5, yy); ctx.curve_to(mx + w / 2 + 15, yy - 20, mx + w / 2 + 15, yy - 40, mx + w / 2, yy - 110); ctx.close_path()
            fill_stroke(ctx, '#f3ead2' if mode != 'night' else '#8c8aa0', 5)
    # hull
    ctx.move_to(-420, -80); ctx.line_to(400, -80); ctx.line_to(460, -140); ctx.line_to(470, -70)
    ctx.curve_to(420, 40, 300, 70, 0, 70); ctx.curve_to(-300, 70, -380, 40, -420, -80); ctx.close_path()
    fill_stroke(ctx, '#7a4b2a', 7)
    ctx.rectangle(-400, -60, 820, 22); rgb(ctx, '#e0b94a'); ctx.fill()
    for px in range(-330, 360, 80):
        rrect(ctx, px, -25, 30, 26, 6); rgb(ctx, '#2a1a10'); ctx.fill()
    ctx.restore()


def launch(ctx, x, y, s, t, n=8, low=0.0):
    ctx.save(); ctx.translate(x, y + 6 * math.sin(t * 2) + low * 25); ctx.rotate(0.03 * math.sin(t * 1.7)); ctx.scale(s, s)
    for i in range(n):
        person(ctx, -190 + i * 380 / max(1, n - 1), -20, 0.55, 'stand', R.choice(['worried', 'flat', 'sad']) if False else ['worried', 'flat', 'sad'][i % 3], t + i, shirt='#cbbf9f')
    ctx.move_to(-260, -40); ctx.line_to(260, -40); ctx.curve_to(240, 30, 150, 55, 0, 55); ctx.curve_to(-150, 55, -240, 30, -260, -40)
    ctx.close_path(); fill_stroke(ctx, '#8b5a33', 6)
    ctx.restore()


def palm(ctx, x, y, s, t):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(0, 0); ctx.curve_to(10, -150, 40, -300, 70, -420); ctx.set_line_width(26); rgb(ctx, '#8a6236'); ctx.stroke()
    for i in range(6):
        a = -math.pi / 2 + (i - 2.5) * 0.55 + 0.05 * math.sin(t * 2 + i)
        ctx.move_to(70, -420); ctx.curve_to(70 + math.cos(a) * 120, -420 + math.sin(a) * 120 - 40, 70 + math.cos(a) * 220, -420 + math.sin(a) * 220,
                                             70 + math.cos(a) * 240, -400 + math.sin(a) * 240)
        ctx.set_line_width(30); rgb(ctx, '#2f9a4a'); ctx.stroke()
    ctx.restore()


def beach(ctx, t):
    sky(ctx, 'day', t)
    glow(ctx, 820, 620, 220, '#fff4b0', 0.8); circle(ctx, 820, 620, 90); rgb(ctx, '#ffe066'); ctx.fill()
    sea(ctx, 1150, t)
    ctx.move_to(-100, 1350); ctx.curve_to(300, 1250, 700, 1300, W + 100, 1240); ctx.line_to(W + 100, H + 100); ctx.line_to(-100, H + 100); ctx.close_path()
    fill_stroke(ctx, '#f2d79b', 6)
    palm(ctx, 160, 1420, 1.3, t); palm(ctx, 960, 1360, 1.0, t + 1)


def wanted(ctx, k, t):
    ctx.save(); ctx.translate(540, 1120); ctx.rotate(-0.05); ctx.scale(back(k), back(k)); ctx.translate(-W / 2, 0)
    rrect(ctx, W / 2 - 300, -420, 600, 800, 16); fill_stroke(ctx, '#ead9b0', 8)
    big_text(ctx, 'WANTED', -310, 120, 1.0, color=(120, 30, 20))
    ctx.save(); ctx.translate(W / 2, 230); person(ctx, 0, 0, 1.1, 'stand', 'worried', t, **SAILOR); ctx.restore()
    big_text(ctx, 'FOR MUTINY', 300, 70, 1.0, color=(120, 30, 20))
    ctx.restore()


def map_pac(ctx, t, k):
    rgb(ctx, '#2f86c4'); ctx.paint()
    for i in range(30):
        ctx.set_source_rgba(1, 1, 1, 0.08); ctx.set_line_width(3)
        y = 300 + i * 55 + 10 * math.sin(t + i); ctx.move_to(0, y); ctx.curve_to(300, y - 15, 700, y + 15, W, y); ctx.stroke()
    # Australia blob + Timor + islands
    ctx.move_to(40, 1200); ctx.curve_to(120, 1050, 380, 1060, 430, 1150); ctx.curve_to(520, 1300, 480, 1560, 330, 1620)
    ctx.curve_to(180, 1650, 40, 1500, 40, 1200); fill_stroke(ctx, '#d8b66a', 6)
    ctx.save(); ctx.translate(0, 0); ctx.move_to(90, 880); ctx.curve_to(150, 860, 230, 860, 260, 890); ctx.curve_to(200, 910, 120, 910, 90, 880)
    fill_stroke(ctx, '#d8b66a', 5); ctx.restore()
    ctx.save(); ctx.translate(-370, 0); big_text(ctx, 'TIMOR', 820, 46, 1.0); ctx.restore()
    for (ix, iy, r) in ((900, 1180, 14), (930, 1210, 10), (960, 1160, 9), (990, 1100, 16)):
        circle(ctx, ix, iy, r); fill_stroke(ctx, '#3fae5a', 4)
    ctx.save(); ctx.translate(380, 0); big_text(ctx, 'TOFUA', 1270, 46, 1.0); ctx.restore()
    pts = [(920, 1185), (760, 1150), (560, 1030), (420, 980), (260, 895)]
    p = ease(k / 0.8) * (len(pts) - 1)
    ctx.set_dash([20, 14]); ctx.set_line_width(10); rgb(ctx, (1, 1, 1)); ctx.move_to(*pts[0])
    for i in range(1, len(pts)):
        if i <= p: ctx.line_to(*pts[i])
        else:
            f = p - (i - 1); ctx.line_to(lerp(pts[i - 1][0], pts[i][0], f), lerp(pts[i - 1][1], pts[i][1], f)); break
    ctx.stroke(); ctx.set_dash([])
    big_text(ctx, '3,500+ MILES', 1420, 84, eout((k - 0.2) / 0.3), color=(255, 122, 43))


def choice_bg(ctx, t):
    vgrad(ctx, 0, H, '#3b2a20', '#140e0a'); vignette(ctx, 0.5)


DARKS = {'night', 'choiceA', 'choiceB', 'vote', 'noose', 'mutiny2'}


def draw(ctx, sc, lt, t, sub, dur, line):
    k = lt / dur
    rk.RIM[0] = (0.93, 0.85, 0.7, 0.55) if sc in DARKS else None
    if sc == 'hook':
        sky(ctx, 'dawn', t); glow(ctx, 540, 1150, 500, '#ffb26b', 0.6)
        ctx.save(); cam(ctx, lerp(1.0, 1.12, k), 540, 1150)
        sea(ctx, 1180, t, 'dawn'); ship(ctx, 720, 1210, 0.8, t, mode='dawn')
        launch(ctx, 360, 1420, 1.0, t, low=0.6)
        ctx.restore()
        vignette(ctx, 0.5)
    elif sc == 'ship':
        sky(ctx, 'day', t)
        for i in range(3): cloud(ctx, (i * 400 + t * 30) % (W + 400) - 200, 500 + i * 70, 1.1)
        ctx.save(); cam(ctx, lerp(1.0, 1.05, k), 540, 1100)
        sea(ctx, 1300, t); ship(ctx, 540, 1330, 1.05, t)
        person(ctx, 420, 1255, 0.55, 'wave', 'happy', t, **SAILOR)
        ctx.restore()
    elif sc in ('tahiti', 'paradise'):
        beach(ctx, t)
        person(ctx, 520, 1520, 1.4, 'up' if sc == 'paradise' else 'stand', 'happy', t, **SAILOR, bob=-abs(math.sin(t * 3)) * 15)
        if sc == 'paradise':
            for i in range(5):
                hy = 900 - ((t * 120 + i * 90) % 400); hx = 300 + i * 120
                ctx.save(); ctx.translate(hx, hy); ctx.scale(1.4, 1.4)
                ctx.move_to(0, 10); ctx.curve_to(-30, -15, -15, -35, 0, -18); ctx.curve_to(15, -35, 30, -15, 0, 10)
                rgb(ctx, '#ff5a7a', 0.85); ctx.fill(); ctx.restore()
    elif sc == 'bligh':
        sky(ctx, 'day', t)
        ctx.rectangle(-100, 1350, W + 200, H); rgb(ctx, '#a0703f'); ctx.fill()
        for i in range(14): ctx.rectangle(-100, 1350 + i * 46, W + 200, 4); rgb(ctx, '#6e4826'); ctx.fill()
        sx, sy = shake(t, 4)
        person(ctx, 360 + sx, 1560, 1.5, 'point', 'talk', t, hat='tricorn', shirt='#1f3360')
        for i in range(3):
            ctx.set_line_width(9); rgb(ctx, '#e03b2f')
            a = -0.5 + i * 0.4; ctx.move_to(430 + math.cos(a) * 80, 1170 + math.sin(a) * 80); ctx.line_to(430 + math.cos(a) * (130 + 20 * math.sin(t * 20)), 1170 + math.sin(a) * (130 + 20 * math.sin(t * 20))); ctx.stroke()
        person(ctx, 800, 1580, 1.2, 'scared', 'scared', t, **SAILOR, flip=True)
    elif sc == 'night':
        vgrad(ctx, 0, H, '#1d1610', '#070504')
        sw = 0.4 * math.sin(t * 2)
        ctx.save(); ctx.translate(540, 520); ctx.rotate(sw)
        ctx.set_line_width(5); rgb(ctx, '#888'); ctx.move_to(0, 0); ctx.line_to(0, 160); ctx.stroke()
        rrect(ctx, -40, 160, 80, 100, 12); fill_stroke(ctx, '#3a2a18', 5)
        glow(ctx, 0, 210, 360, '#ffbe5c', 0.55); circle(ctx, 0, 210, 22); rgb(ctx, '#ffd27a'); ctx.fill()
        ctx.restore()
        for i, hx in enumerate((200, 540, 880)):
            ctx.move_to(hx - 170, 1250); ctx.curve_to(hx - 90, 1380, hx + 90, 1380, hx + 170, 1250); ctx.set_line_width(14); rgb(ctx, '#cdbb8f'); ctx.stroke()
        person(ctx, 540, 1470, 1.2, 'scared', 'shock', t, **SAILOR)
        big_text(ctx, '!!!', 1000, 120, eout(lt / 0.3), color=(255, 122, 43))
    elif sc == 'mutiny':
        sky(ctx, 'dawn', t)
        ctx.rectangle(-100, 1350, W + 200, H); rgb(ctx, '#8a5e36'); ctx.fill()
        for i in range(14): ctx.rectangle(-100, 1350 + i * 46, W + 200, 4); rgb(ctx, '#5e3e20'); ctx.fill()
        ctx.save(); cam(ctx, lerp(1.0, 1.1, k), 540, 1300)
        person(ctx, 540, 1640, 1.3, 'hug', 'scared', t, shirt='#f4f4f4', head_c=SKIN)
        ctx.set_line_width(8); rgb(ctx, '#c9a66b'); ctx.move_to(500, 1460); ctx.line_to(580, 1490); ctx.stroke()
        for i, x in enumerate((180, 300, 800, 920)):
            person(ctx, x, 1600, 1.0, 'point', 'flat', t + i, shirt='#6b5a44', flip=x > 540)
            ctx.set_line_width(10); rgb(ctx, '#3a2616')
            dx = 1 if x < 540 else -1
            ctx.move_to(x + dx * 70, 1420); ctx.line_to(x + dx * 230, 1400); ctx.stroke()
        ctx.restore()
        person(ctx, 960, 1820, 0.9, 'scared', 'shock', t, **SAILOR, flip=True)
        vignette(ctx, 0.45)
    elif sc == 'mutiny2':
        sx, sy = shake(t, 10)
        vgrad(ctx, 0, H, '#5a1410', '#1a0504')
        ctx.save(); ctx.translate(540 + sx, 1000 + sy); ctx.rotate(-0.1)
        kk = clamp(lt / 0.25); sc_ = lerp(2.2, 1.0, eout(kk))
        ctx.scale(sc_, sc_); ctx.translate(-W / 2, 0)
        rrect(ctx, W / 2 - 390, -130, 780, 260, 20); ctx.set_line_width(18); rgb(ctx, '#ff4a3a', min(1, kk * 2)); ctx.stroke()
        big_text(ctx, 'MUTINY', 0, 190, 1.0, color=(255, 74, 58))
        ctx.restore()
    elif sc == 'launch':
        sky(ctx, 'dawn', t)
        ctx.save(); cam(ctx, lerp(1.0, 1.15, k), 540, 1250)
        sea(ctx, 1180, t, 'dawn'); ship(ctx, 780, 1220, 0.95, t, mode='dawn')
        launch(ctx, 330, 1420, 1.05, t, n=4 + int(k * 6), low=k * 0.7)
        if sub == 1:
            big_text(ctx, '23 FT', 1620, 80, 1.0, color=(255, 122, 43))
        ctx.restore()
        if sub == 0:
            big_text(ctx, '23 FT', 1620, 90, eout((lt - 1.0) / 0.4), color=(255, 122, 43))
    elif sc == 'map':
        map_pac(ctx, t, k)
    elif sc == 'noose':
        vgrad(ctx, 0, H, '#3a1d12', '#120806')
        wanted(ctx, eout(lt / 0.4), t)
    elif sc == 'decide':
        sky(ctx, 'dawn', t)
        ctx.save(); cam(ctx, lerp(1.25, 1.4, k), 420, 1330)
        sea(ctx, 1180, t, 'dawn'); ship(ctx, 800, 1220, 0.95, t, mode='dawn')
        launch(ctx, 330, 1420, 1.05, t, n=10, low=1.0)
        person(ctx, 120, 1380, 0.6, 'wave', 'talk', t, hat='tricorn', shirt='#f4f4f4')
        ctx.restore()
        vignette(ctx, 0.4 + 0.2 * math.sin(t * 6), (0.4, 0, 0))
    elif sc in ('choiceA', 'choiceB'):
        choice_bg(ctx, t)
        ctx.save(); rrect(ctx, 90, 220, 900, 860, 34); ctx.clip()
        ctx.save(); ctx.translate(0, -560)
        if sc == 'choiceA':
            sky(ctx, 'dawn', t); sea(ctx, 1180, t, 'dawn'); launch(ctx, 540, 1400, 1.4, t, n=10, low=1)
        else:
            beach(ctx, t); person(ctx, 520, 1500, 1.1, 'up', 'happy', t, **SAILOR)
        ctx.restore(); ctx.restore()
        rrect(ctx, 90, 220, 900, 860, 34); ctx.set_line_width(8); rgb(ctx, (1, 1, 1)); ctx.stroke()
        choice_buttons(ctx, 'Get in the boat with Bligh', 'Stay on the Bounty', active='A' if sc == 'choiceA' else 'B', t=t, y=1170)
    elif sc == 'vote':
        choice_bg(ctx, t)
        big_text(ctx, 'WHAT DO YOU DO?', 420, 96, eout(lt / 0.35))
        person(ctx, 540, 1080, 1.5, 'shrug', 'worried', t, **SAILOR)
        choice_buttons(ctx, 'Get in the boat with Bligh', 'Stay on the Bounty', t=t, y=1170, appear=eout(lt / 0.6))
        big_text(ctx, 'COMMENT A OR B', 1660, 62, eout((lt - 0.6) / 0.4), color=(255, 210, 120))
    elif sc == 'follow':
        follow_screen(ctx, lt, hat='sailor')


LABELS = {'hook': 'APRIL 28, 1789', 'ship': 'HMS BOUNTY', 'tahiti': 'TAHITI', 'bligh': 'CAPT. BLIGH', 'night': 'BEFORE DAWN',
          'mutiny': 'APRIL 28, 1789', 'mutiny2': 'APRIL 28, 1789', 'launch': 'THE LAUNCH', 'map': 'SOUTH PACIFIC', 'paradise': 'TAHITI',
          'noose': 'ROYAL NAVY', 'decide': 'NOW'}
NOCAP = ('vote', 'follow', 'choiceA', 'choiceB', 'mutiny2')

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        sc = scenes_from_lines(L)
        ts = [s['start'] + min(1.2, (s['end'] - s['start']) * 0.6) for s in sc]
        st, total, _ = render('ep10', 13, draw, LABELS, None, no_caption=NOCAP, t_only=ts)
        contact(st, 'ep10/sheet.png', cols=6, w=180); print(total)
    else:
        render('ep10', 13, draw, LABELS, 'ep10/video.mp4', no_caption=NOCAP); print('done')
