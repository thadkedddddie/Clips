"""Rook Retells shared renderer: cairo scenes + PIL captions -> ffmpeg."""
import math, json, random, subprocess, re
import numpy as np, cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
F800 = '/home/claude/rook/fonts/baloo800.ttf'
F700 = '/home/claude/rook/fonts/baloo700.ttf'
ORANGE = (1.0, 0.48, 0.17)
INK = (0.1, 0.1, 0.1)
SKIN = (0.98, 0.91, 0.78)
_fonts = {}


def font(sz, w=800):
    k = (sz, w)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(F800 if w == 800 else F700, sz)
    return _fonts[k]


# ---------- easing / math ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, t): return a + (b - a) * t
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def eout(t): t = clamp(t); return 1 - (1 - t) ** 3
def back(t):
    t = clamp(t); c = 1.9
    return max(0.001, 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2)
def hexc(h):
    h = h.lstrip('#')
    if len(h) == 3: h = ''.join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


# ---------- PIL -> cairo ----------
def pil_to_surface(im):
    im = im.convert('RGBA')
    a = np.asarray(im).astype(np.uint16)
    al = a[..., 3:4]
    pre = (a[..., :3] * al // 255).astype(np.uint8)
    bgra = np.dstack([pre[..., 2], pre[..., 1], pre[..., 0], a[..., 3].astype(np.uint8)])
    bgra = np.ascontiguousarray(bgra)
    h, w = bgra.shape[:2]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    stride = surf.get_stride()
    buf = surf.get_data()
    arr = np.frombuffer(buf, np.uint8).reshape(h, stride)
    arr[:, :w * 4] = bgra.reshape(h, w * 4)
    surf.mark_dirty()
    return surf


# ---------- text ----------
def parse_marked(text):
    """'a *b c* d' -> [(word, hl)]"""
    out, hl = [], False
    for tok in text.split(' '):
        if not tok:
            continue
        w = tok
        start = w.startswith('*') or w.startswith('"*')
        if w.startswith('*'):
            hl = True; w = w[1:]
        if w.startswith('"*'):
            hl = True; w = '"' + w[2:]
        end = False
        m = re.search(r'\*([^\w]*)$', w)
        if m:
            end = True; w = w[:m.start()] + m.group(1)
        w = w.replace('*', '')
        out.append((w, hl))
        if end:
            hl = False
    return out


def text_image(text, size=80, maxw=950, color=(255, 255, 255), hl=(255, 122, 43), stroke=9, w=800, lh=1.08, align='center'):
    words = parse_marked(text)
    f = font(size, w)
    sp = f.getlength(' ')
    lines, cur, cw = [], [], 0
    for wd, h in words:
        ww = f.getlength(wd)
        if cur and cw + sp + ww > maxw:
            lines.append((cur, cw)); cur, cw = [], 0
        cw = cw + (sp if cur else 0) + ww
        cur.append((wd, h, ww))
    if cur:
        lines.append((cur, cw))
    lhp = int(size * lh)
    Wd = int(max(c for _, c in lines) + stroke * 2 + 10)
    Hd = int(lhp * len(lines) + size * 0.45 + stroke * 2)
    im = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, (ln, lw) in enumerate(lines):
        x = (Wd - lw) / 2 if align == 'center' else stroke + 4
        y = stroke + i * lhp
        for wd, h, ww in ln:
            d.text((x, y), wd, font=f, fill=hl if h else color, stroke_width=stroke, stroke_fill=(26, 22, 20))
            x += ww + sp
    return im


class Captions:
    def __init__(self, lines, y=330, size=78):
        self.cache = {}
        self.lines = lines; self.y = y; self.size = size

    def surf(self, i):
        if i not in self.cache:
            self.cache[i] = pil_to_surface(text_image(self.lines[i]['cap'], self.size))
        return self.cache[i]

    def draw(self, ctx, t, skip=()):
        for i, L in enumerate(self.lines):
            if L['scene'] in skip:
                continue
            nxt = self.lines[i + 1]['start'] if i + 1 < len(self.lines) else L['end'] + 1
            if L['start'] - 0.05 <= t < nxt - 0.02:
                s = self.surf(i)
                k = t - L['start'] + 0.05
                sc = lerp(0.78, 1.0, back(k / 0.22))
                al = clamp(k / 0.08)
                ctx.save()
                ctx.translate(W / 2, self.y + s.get_height() / 2)
                ctx.scale(sc, sc)
                ctx.translate(-s.get_width() / 2, -s.get_height() / 2)
                ctx.set_source_surface(s, 0, 0)
                ctx.paint_with_alpha(al)
                ctx.restore()


def header_surface(ep, label):
    im = Image.new('RGBA', (W, 170), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = font(40); fs = font(38)
    # EP badge
    tw = f.getlength(f'EP {ep}')
    d.rounded_rectangle((44, 60, 44 + tw + 52, 124), 32, fill=(255, 122, 43), outline=(26, 22, 20), width=5)
    d.text((70, 62), f'EP {ep}', font=f, fill='white')
    x = 44 + tw + 52 + 22
    d.text((x, 64), 'ROOK RETELLS', font=fs, fill='white', stroke_width=6, stroke_fill=(26, 22, 20))
    if label:
        lw = fs.getlength(label)
        d.rounded_rectangle((W - 44 - lw - 50, 60, W - 44, 124), 32, fill='white', outline=(26, 22, 20), width=5)
        d.text((W - 44 - lw - 25, 64), label, font=fs, fill=(26, 22, 20))
    return pil_to_surface(im)


# ---------- cairo primitives ----------
def rgb(ctx, c, a=1.0):
    if isinstance(c, str): c = hexc(c)
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def fill_stroke(ctx, fill, lw=5, stroke=INK, a=1.0):
    rgb(ctx, fill, a); ctx.fill_preserve()
    ctx.set_line_width(lw); rgb(ctx, stroke, a); ctx.stroke()


def vgrad(ctx, y0, y1, c0, c1, x0=0, x1=W):
    g = cairo.LinearGradient(0, y0, 0, y1)
    c0 = hexc(c0) if isinstance(c0, str) else c0; c1 = hexc(c1) if isinstance(c1, str) else c1
    g.add_color_stop_rgb(0, *c0); g.add_color_stop_rgb(1, *c1)
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.set_source(g); ctx.fill()


def circle(ctx, x, y, r):
    ctx.new_sub_path(); ctx.arc(x, y, r, 0, 2 * math.pi)


def cloud(ctx, x, y, s=1.0, c=(1, 1, 1), a=1.0):
    rgb(ctx, c, a)
    for dx, dy, r in ((0, 0, 52), (55, -25, 62), (115, 0, 50), (55, 18, 55)):
        circle(ctx, x + dx * s, y + dy * s, r * s)
    ctx.fill()


def glow(ctx, x, y, r, c, a=0.6):
    c = hexc(c) if isinstance(c, str) else c
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, c[0], c[1], c[2], a)
    g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
    ctx.set_source(g); circle(ctx, x, y, r); ctx.fill()


def vignette(ctx, a=0.55, c=(0, 0, 0), r0=0.35):
    g = cairo.RadialGradient(W / 2, H / 2, H * r0, W / 2, H / 2, H * 0.75)
    g.add_color_stop_rgba(0, c[0], c[1], c[2], 0)
    g.add_color_stop_rgba(1, c[0], c[1], c[2], a)
    ctx.set_source(g); ctx.paint()


def beam(ctx, x, y, ang, length=600, spread=0.28, a=0.35, c=(1, 0.95, 0.7)):
    g = cairo.RadialGradient(x, y, 0, x, y, length)
    g.add_color_stop_rgba(0, c[0], c[1], c[2], a)
    g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
    ctx.move_to(x, y)
    ctx.arc(x, y, length, ang - spread, ang + spread)
    ctx.close_path(); ctx.set_source(g); ctx.fill()


def water(ctx, ylevel, t, c0='#2f5d62', c1='#16302f', amp=10, x0=-50, x1=W + 50, foam=True, a=1.0):
    ctx.move_to(x0, H + 700)
    for x in range(int(x0), int(x1) + 20, 20):
        y = ylevel + amp * math.sin(x * 0.012 + t * 2.4) + amp * 0.5 * math.sin(x * 0.03 - t * 3.1)
        ctx.line_to(x, y)
    ctx.line_to(x1, H + 700); ctx.close_path()
    g = cairo.LinearGradient(0, ylevel, 0, H)
    cc0, cc1 = hexc(c0), hexc(c1)
    g.add_color_stop_rgba(0, *cc0, a); g.add_color_stop_rgba(1, *cc1, a)
    ctx.set_source(g); ctx.fill()
    if foam:
        ctx.set_line_width(5)
        for x in range(int(x0), int(x1), 20):
            y = ylevel + amp * math.sin(x * 0.012 + t * 2.4) + amp * 0.5 * math.sin(x * 0.03 - t * 3.1)
            if x == int(x0): ctx.move_to(x, y)
            else: ctx.line_to(x, y)
        ctx.set_source_rgba(1, 1, 1, 0.35 * a); ctx.stroke()


# ---------- characters ----------
RIM = [None]


def _limb(ctx, pts, lw):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if RIM[0]:
        ctx.move_to(*pts[0])
        for p in pts[1:]: ctx.line_to(*p)
        ctx.set_line_width(lw + 7); ctx.set_source_rgba(*RIM[0]); ctx.stroke()
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.set_line_width(lw); rgb(ctx, INK); ctx.stroke()


def face(ctx, hx, hy, r, expr, t=0, look=0):
    ex = r * 0.36; ey = -r * 0.08
    blink = (t % 3.7) < 0.12
    rgb(ctx, INK)
    for sx in (-1, 1):
        if blink or expr == 'happy':
            ctx.set_line_width(r * 0.1)
            if expr == 'happy':
                ctx.arc(hx + sx * ex + look, hy + ey + r * 0.05, r * 0.13, math.pi * 1.1, math.pi * 1.9)
            else:
                ctx.move_to(hx + sx * ex - r * 0.1 + look, hy + ey); ctx.line_to(hx + sx * ex + r * 0.1 + look, hy + ey)
            ctx.stroke()
        else:
            er = r * (0.13 if expr in ('scared', 'shock') else 0.1)
            circle(ctx, hx + sx * ex + look, hy + ey, er); ctx.fill()
    if expr in ('sad', 'worried', 'scared'):
        ctx.set_line_width(r * 0.08)
        for sx in (-1, 1):
            ctx.move_to(hx + sx * ex - r * 0.16 + look, hy + ey - r * (0.28 if sx < 0 else 0.36))
            ctx.line_to(hx + sx * ex + r * 0.16 + look, hy + ey - r * (0.36 if sx < 0 else 0.28))
            ctx.stroke()
    my = hy + r * 0.38
    ctx.set_line_width(r * 0.1)
    if expr in ('smile', 'happy'):
        ctx.arc(hx + look, hy + r * 0.12, r * 0.38, math.pi * 0.2, math.pi * 0.8); ctx.stroke()
    elif expr in ('shock', 'scared'):
        circle(ctx, hx + look, my, r * 0.15); ctx.fill()
    elif expr in ('sad', 'worried'):
        ctx.arc(hx + look, my + r * 0.2, r * 0.25, math.pi * 1.2, math.pi * 1.8); ctx.stroke()
    elif expr == 'talk':
        o = 0.05 + 0.12 * abs(math.sin(t * 14))
        ctx.save(); ctx.translate(hx + look, my); ctx.scale(1, o / 0.15 if o > 0.01 else 0.1)
        circle(ctx, 0, 0, r * 0.15); ctx.restore(); ctx.fill()
    else:
        ctx.move_to(hx - r * 0.2 + look, my); ctx.line_to(hx + r * 0.2 + look, my); ctx.stroke()


POSES = {
    #        l_arm(elbow,hand)               r_arm                       l_leg(knee,foot)       r_leg
    'stand': ((-38, -150, -52, -95), (38, -150, 52, -95), (-18, -48, -30, 0), (18, -48, 30, 0)),
    'wave': ((-38, -150, -52, -95), (55, -215, 80, -265), (-18, -48, -30, 0), (18, -48, 30, 0)),
    'up': ((-55, -215, -75, -275), (55, -215, 75, -275), (-18, -48, -30, 0), (18, -48, 30, 0)),
    'scared': ((-60, -170, -40, -225), (60, -170, 40, -225), (-22, -48, -40, 0), (22, -48, 40, 0)),
    'point': ((-38, -150, -52, -95), (70, -175, 125, -185), (-18, -48, -30, 0), (18, -48, 30, 0)),
    'sit': ((-40, -140, -55, -100), (40, -140, 55, -100), (-55, -88, -60, -20), (55, -88, 60, -20)),
    'hug': ((-35, -140, -10, -120), (35, -140, 10, -120), (-40, -80, -10, -20), (40, -80, 10, -20)),
    'shrug': ((-60, -140, -75, -175), (60, -140, 75, -175), (-18, -48, -30, 0), (18, -48, 30, 0)),
    'hands_hips': ((-45, -130, -22, -100), (45, -130, 22, -100), (-22, -48, -36, 0), (22, -48, 36, 0)),
    'wall': ((40, -170, 85, -200), (45, -150, 90, -165), (-18, -48, -30, 0), (18, -48, 30, 0)),
}


def person(ctx, x, y, s=1.0, pose='stand', expr='smile', t=0, rook=False, hat=None, lamp=False,
           shirt=None, run=0.0, look=0, head_c=SKIN, alpha=1.0, flip=False, bob=0.0):
    ctx.save()
    ctx.translate(x, y + bob)
    ctx.scale(-s if flip else s, s)
    lw = 7
    hip = (0, -95); neck = (0, -200)
    la, ra, ll, rl = POSES.get(pose, POSES['stand'])
    if run:
        ph = t * 9
        k = math.sin(ph)
        ll = (-15 + 25 * k, -50, -25 + 45 * k, 0 - max(0, 18 * k))
        rl = (15 - 25 * k, -50, 25 - 45 * k, 0 - max(0, -18 * k))
        la = (-35 - 20 * k, -150, -45 - 30 * k, -110)
        ra = (35 + 20 * k, -150, 45 + 30 * k, -110)
    if shirt:
        # simple tunic
        ctx.move_to(-26, -195); ctx.line_to(26, -195); ctx.line_to(30, -98); ctx.line_to(-30, -98); ctx.close_path()
        fill_stroke(ctx, shirt, 5)
    _limb(ctx, [hip, neck], lw)
    for (ex, ey, hx, hy) in (la, ra):
        _limb(ctx, [(0, -175), (ex, ey), (hx, hy)], lw)
    for (kx, ky, fx, fy) in (ll, rl):
        _limb(ctx, [hip, (kx, ky), (fx, fy)], lw)
    hx, hy, r = 0, -250, 48
    if rook:
        # bandana
        ctx.move_to(-34, -214); ctx.line_to(34, -214); ctx.line_to(0, -170); ctx.close_path()
        fill_stroke(ctx, ORANGE, 5)
    circle(ctx, hx, hy, r); fill_stroke(ctx, head_c, 6)
    face(ctx, hx, hy, r, expr, t, look)
    if hat:
        draw_hat(ctx, hat, hx, hy, r)
    if lamp:
        rrect(ctx, -16, hy - r - 2, 32, 16, 5); fill_stroke(ctx, '#f6c945', 4)
        ctx.set_line_width(6); rgb(ctx, '#333'); ctx.arc(hx, hy, r + 1, math.pi * 1.15, math.pi * 1.85); ctx.stroke()
    ctx.restore()


def draw_hat(ctx, hat, hx, hy, r):
    if hat == 'helmet':
        ctx.arc(hx, hy - 4, r + 6, math.pi, 2 * math.pi); ctx.close_path(); fill_stroke(ctx, '#e8b23a', 5)
        rrect(ctx, -14, hy - r - 14, 28, 16, 5); fill_stroke(ctx, '#fff6c8', 4)
    elif hat == 'pilot':
        ctx.move_to(hx - r - 8, hy - r * 0.45); ctx.line_to(hx + r + 12, hy - r * 0.45)
        ctx.line_to(hx + r + 4, hy - r * 0.7); ctx.line_to(hx - r, hy - r * 0.7); ctx.close_path(); fill_stroke(ctx, '#1d2b4a', 5)
        ctx.move_to(hx - r * 0.95, hy - r * 0.7); ctx.line_to(hx - r * 1.05, hy - r * 1.35); ctx.line_to(hx + r * 1.05, hy - r * 1.35)
        ctx.line_to(hx + r * 0.95, hy - r * 0.7); ctx.close_path(); fill_stroke(ctx, '#2b3d66', 5)
        circle(ctx, hx, hy - r * 1.0, r * 0.16); fill_stroke(ctx, '#f2c14e', 3)
        rrect(ctx, hx + r * 0.2, hy - r * 0.62, r * 1.05, r * 0.18, 4); fill_stroke(ctx, '#111', 2)
    elif hat == 'tricorn':
        ctx.move_to(hx - r * 1.35, hy - r * 0.55)
        ctx.curve_to(hx - r * 0.6, hy - r * 1.5, hx + r * 0.6, hy - r * 1.5, hx + r * 1.35, hy - r * 0.55)
        ctx.curve_to(hx + r * 0.5, hy - r * 0.85, hx - r * 0.5, hy - r * 0.85, hx - r * 1.35, hy - r * 0.55)
        fill_stroke(ctx, '#1f1f2b', 5)
    elif hat == 'sailor':
        ctx.save(); ctx.translate(hx, hy - r * 0.75); ctx.scale(1, 0.35)
        circle(ctx, 0, 0, r * 1.1); ctx.restore(); fill_stroke(ctx, '#e9e2cf', 5)
        ctx.arc(hx, hy - r * 0.8, r * 0.75, math.pi, 2 * math.pi); ctx.close_path(); fill_stroke(ctx, '#e9e2cf', 5)
        rrect(ctx, hx - r * 0.75, hy - r * 0.95, r * 1.5, r * 0.2, 3); fill_stroke(ctx, '#20325a', 2)
    elif hat == 'cap':
        ctx.arc(hx, hy - 6, r + 2, math.pi * 1.02, math.pi * 1.98); ctx.close_path(); fill_stroke(ctx, '#c8312f', 5)
        ctx.move_to(hx + r * 0.2, hy - 10); ctx.line_to(hx + r * 1.55, hy - 4); ctx.line_to(hx + r * 1.45, hy - 18); ctx.line_to(hx + r * 0.6, hy - 22)
        ctx.close_path(); fill_stroke(ctx, '#c8312f', 5)
    elif hat == 'mask':  # diver mask
        rrect(ctx, hx - r * 0.75, hy - r * 0.38, r * 1.5, r * 0.62, 12); fill_stroke(ctx, (0.6, 0.85, 0.95), 6)
        ctx.set_line_width(7); rgb(ctx, '#222'); ctx.arc(hx, hy, r + 2, math.pi * 1.05, math.pi * 1.95); ctx.stroke()
        rrect(ctx, -14, hy - r - 14, 28, 18, 5); fill_stroke(ctx, '#fff6c8', 4)


# ---------- choice / follow screens ----------
def choice_buttons(ctx, la, lb, active=None, t=0, y=1180, appear=1.0, imgcache={}):
    for i, (letter, lbl, col) in enumerate((('A', la, '#ff7a2b'), ('B', lb, '#36a852'))):
        k = clamp(appear * 2 - i * 0.6)
        if k <= 0: continue
        bx, by, bw, bh = 120, y + i * 210, 840, 170
        sc = 1.0 + (0.06 * (0.5 + 0.5 * math.sin(t * 8)) if active == letter else 0)
        dim = 0.45 if (active and active != letter) else 1.0
        ctx.save(); ctx.translate(W / 2, by + bh / 2); ctx.scale(sc * back(k), sc * back(k)); ctx.translate(-W / 2, -(by + bh / 2))
        rrect(ctx, bx + 6, by + 10, bw, bh, 26); ctx.set_source_rgba(0, 0, 0, 0.35 * dim); ctx.fill()
        rrect(ctx, bx, by, bw, bh, 26); fill_stroke(ctx, col, 6, a=dim)
        circle(ctx, bx + 85, by + bh / 2, 52); fill_stroke(ctx, (1, 1, 1), 5, a=dim)
        key = (letter, lbl)
        if key not in imgcache:
            imgcache[key] = (pil_to_surface(text_image(letter, 70, color=(int(hexc(col)[0] * 255), int(hexc(col)[1] * 255), int(hexc(col)[2] * 255)), stroke=0)),
                             pil_to_surface(text_image(lbl.upper(), 50, maxw=600, stroke=6, lh=1.0, align='left')))
        ls, ts = imgcache[key]
        ctx.set_source_surface(ls, bx + 85 - ls.get_width() / 2, by + bh / 2 - ls.get_height() / 2 + 4); ctx.paint_with_alpha(dim)
        ctx.set_source_surface(ts, bx + 160, by + bh / 2 - ts.get_height() / 2 + 6); ctx.paint_with_alpha(dim)
        ctx.restore()


_tcache = {}


def big_text(ctx, txt, y, size=96, t=1.0, color=(255, 255, 255), maxw=980):
    k = (txt, size, color)
    if k not in _tcache:
        _tcache[k] = pil_to_surface(text_image(txt, size, color=color, maxw=maxw))
    s = _tcache[k]
    if t <= 0: return
    sc = back(t)
    ctx.save(); ctx.translate(W / 2, y); ctx.scale(sc, sc)
    ctx.set_source_surface(s, -s.get_width() / 2, -s.get_height() / 2); ctx.paint_with_alpha(clamp(t * 3))
    ctx.restore()


def follow_screen(ctx, lt, hat=None):
    vgrad(ctx, 0, H, '#ff8a3d', '#f0631f')
    ctx.save(); ctx.translate(W / 2, 900); ctx.rotate(lt * 0.25)
    for i in range(16):
        ctx.move_to(0, 0); ctx.arc(0, 0, 2000, i * math.pi / 8, i * math.pi / 8 + math.pi / 16); ctx.close_path()
        ctx.set_source_rgba(1, 1, 1, 0.12); ctx.fill()
    ctx.restore()
    person(ctx, W / 2, 1060 + 12 * math.sin(lt * 3), 1.55, 'wave', 'smile', lt, rook=True, hat=hat)
    big_text(ctx, 'FOLLOW', 1240, 150, eout(lt / 0.4))
    big_text(ctx, 'for daily history stories', 1365, 60, eout((lt - 0.15) / 0.4))
    k = eout((lt - 0.3) / 0.4)
    if k > 0:
        ctx.save(); ctx.translate(W / 2, 1500); ctx.scale(back(k), back(k))
        rrect(ctx, -200, -48, 400, 96, 48); fill_stroke(ctx, (1, 1, 1), 6)
        s = _tcache.setdefault('@h', pil_to_surface(text_image('@rookretells', 54, color=(255, 122, 43), stroke=0)))
        ctx.set_source_surface(s, -s.get_width() / 2, -s.get_height() / 2 + 6); ctx.paint(); ctx.restore()


# ---------- timeline + render loop ----------
def scenes_from_lines(lines, end_pad=2.2):
    sc = []
    for i, L in enumerate(lines):
        if not sc or sc[-1]['scene'] != L['scene']:
            sc.append(dict(scene=L['scene'], start=L['start'], idx=[i]))
        else:
            sc[-1]['idx'].append(i)
    for i, s in enumerate(sc):
        s['end'] = sc[i + 1]['start'] if i + 1 < len(sc) else lines[-1]['end'] + end_pad
    return sc


def render(epdir, ep, draw_scene, labels, out, no_caption=('vote', 'follow'), end_pad=2.2, t_only=None, cam=None):
    lines = json.load(open(f'{epdir}/lines.json'))
    scenes = scenes_from_lines(lines, end_pad)
    total = scenes[-1]['end']
    caps = Captions(lines)
    hdrs = {}
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    times = t_only if t_only is not None else [f / FPS for f in range(int(total * FPS))]
    proc = None
    if t_only is None:
        proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS),
                                 '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    stills = []
    for t in times:
        si = max(i for i, s in enumerate(scenes) if s['start'] <= t + 1e-6) if t >= scenes[0]['start'] else 0
        S = scenes[si]
        lt = t - S['start']
        li = max([i for i in S['idx'] if lines[i]['start'] <= t + 0.02] or [S['idx'][0]])
        sub = S['idx'].index(li)
        ctx.save()
        ctx.set_source_rgb(0, 0, 0); ctx.paint()
        # scene-change punch
        punch = 1 + 0.05 * (1 - eout(lt / 0.35))
        ctx.translate(W / 2, H / 2); ctx.scale(punch, punch); ctx.translate(-W / 2, -H / 2)
        draw_scene(ctx, S['scene'], lt, t, sub, S['end'] - S['start'], lines[li])
        ctx.restore()
        if S['scene'] not in no_caption:
            lab = labels.get(S['scene'], '')
            if callable(lab): lab = lab(lt, sub)
            if lab not in hdrs: hdrs[lab] = header_surface(ep, lab)
            ctx.set_source_surface(hdrs[lab], 0, 0); ctx.paint()
            caps.draw(ctx, t, skip=no_caption)
        # flash on cut
        if lt < 0.12 and si > 0:
            ctx.set_source_rgba(1, 1, 1, 0.22 * (1 - lt / 0.12)); ctx.paint()
        surf.flush()
        if proc:
            proc.stdin.write(bytes(surf.get_data()))
        else:
            a = np.frombuffer(surf.get_data(), np.uint8).reshape(H, W, 4)
            stills.append(Image.fromarray(a[..., [2, 1, 0]].copy()))
    if proc:
        proc.stdin.close(); proc.wait()
    return stills, total, scenes


def contact(stills, path, cols=5, w=216):
    h = int(w * H / W)
    rows = (len(stills) + cols - 1) // cols
    s = Image.new('RGB', (cols * w, rows * h), 'black')
    for i, im in enumerate(stills):
        s.paste(im.resize((w, h)), ((i % cols) * w, (i // cols) * h))
    s.save(path)
