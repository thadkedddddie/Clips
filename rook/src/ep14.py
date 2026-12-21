"""Rook Retells Ep 14: The Kentucky Meat Shower. 1876 engraving style + Rook paper-cutout sticker."""
import sys, math, json, subprocess
import numpy as np, cv2
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
import rk
from rk import W, H, FPS, clamp, lerp, ease, eout, back

E = '/home/claude/rook/ep14'
L = json.load(open(f'{E}/lines.json'))
SC = rk.scenes_from_lines(L, 2.6)
TOTAL = SC[-1]['end']
RED = (214, 38, 30)
RYE = '/home/claude/rook/fonts/rye.ttf'
ULTRA = '/home/claude/rook/fonts/ultra.ttf'

ART = {n: cv2.imread(f'{E}/art/{n}.jpg') for n in ('fall', 'soap', 'cat', 'taste', 'lab', 'vulture', 'jar', 'crowd', 'news', 'flock', 'dog')}


# ---------- text baked into the art ----------
def bake(img, lines, font_path, size, center, angle, color, box=None, gap=1.12):
    """Multiply-print rotated text onto art so it looks inked."""
    f = [ImageFont.truetype(font_path, s) for s in size]
    layer = Image.new('L', (900, 900), 0)
    d = ImageDraw.Draw(layer)
    tot = sum(s * gap for s in size)
    y = 450 - tot / 2
    for ln, ft, s in zip(lines, f, size):
        d.text((450 - ft.getlength(ln) / 2, y), ln, font=ft, fill=255)
        y += s * gap
    layer = layer.rotate(angle, resample=Image.BICUBIC)
    m = np.zeros(img.shape[:2], np.float32)
    x0, y0 = int(center[0] - 450), int(center[1] - 450)
    a = np.asarray(layer, np.float32) / 255
    ya, xa = max(0, y0), max(0, x0)
    yb, xb = min(img.shape[0], y0 + 900), min(img.shape[1], x0 + 900)
    m[ya:yb, xa:xb] = a[ya - y0:yb - y0, xa - x0:xb - x0]
    m = m[..., None] * 0.92
    c = np.array(color[::-1], np.float32)
    return (img * (1 - m) + c * m).astype(np.uint8)


ART['news'] = bake(ART['news'], ['FLESH', 'DESCENDING', 'IN A SHOWER'], ULTRA, [66, 42, 42], (276, 610), -31.5, (28, 22, 18))
ART['jar'] = bake(ART['jar'], ['OLYMPIA', 'SPRINGS', '1876'], RYE, [31, 31, 44], (872, 1125), 17, (40, 28, 20))


# ---------- clips ----------
def load_clip(p):
    cap = cv2.VideoCapture(p); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        s = max(W / f.shape[1], H / f.shape[0])
        f = cv2.resize(f, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
        y = (f.shape[0] - H) // 2; x = (f.shape[1] - W) // 2
        fr.append(f[y:y + H, x:x + W].copy())
    return fr


CLIP = {'fall': load_clip(f'{E}/clip_fall.mp4'), 'vulture': load_clip(f'{E}/clip_vulture.mp4')}


def shot(name, a, b, k, dx=0, dy=0):
    """a/b = (cx, cy, zoom) in art pixels; zoom 1 = art width fills frame."""
    im = ART[name]
    k = ease(k) * 0.35 + k * 0.65
    cx, cy, z = (lerp(a[i], b[i], k) for i in range(3))
    s = W / im.shape[1] * z
    hw, hh = W / 2 / s, H / 2 / s
    cx = clamp(cx, hw, im.shape[1] - hw); cy = clamp(cy, hh, im.shape[0] - hh)
    M = np.float32([[s, 0, W / 2 - cx * s + dx], [0, s, H / 2 - cy * s + dy]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


# ---------- meat chunk cutouts from our own art ----------
def cut(x, y, w, h):
    p = ART['fall'][y:y + h, x:x + w].copy()
    mask = np.full(p.shape[:2], cv2.GC_PR_BGD, np.uint8)
    hsv = cv2.cvtColor(p, cv2.COLOR_BGR2HSV)
    red = ((hsv[..., 0] < 10) | (hsv[..., 0] > 170)) & (hsv[..., 1] > 120)
    mask[red] = cv2.GC_PR_FGD
    mask[:4] = mask[-4:] = 0; mask[:, :4] = mask[:, -4:] = 0
    cv2.grabCut(p, mask, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
    a = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(a)
    if n > 1:
        a = np.where(lab == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8)
    a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    a = cv2.GaussianBlur(a, (3, 3), 0)
    return np.dstack([p, a])


CHUNKS = [cut(620, 510, 532, 500), cut(0, 615, 470, 370), cut(655, 1195, 345, 295), cut(20, 290, 250, 305)]


def paste(fr, rgba, cx, cy, s, ang=0, alpha=1.0, blur=0):
    h, w = rgba.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, s)
    r = math.hypot(w, h) * s / 2 + 2
    x0, y0 = int(max(0, cx - r)), int(max(0, cy - r)); x1, y1 = int(min(W, cx + r)), int(min(H, cy + r))
    if x1 <= x0 or y1 <= y0: return
    M[0, 2] += cx - w / 2 - x0; M[1, 2] += cy - h / 2 - y0
    p = cv2.warpAffine(rgba, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR if s > .6 else cv2.INTER_AREA)
    if blur: p = cv2.blur(p, (1, blur))
    a = p[..., 3:4].astype(np.float32) / 255 * alpha
    reg = fr[y0:y1, x0:x1]
    reg[:] = (reg * (1 - a) + p[..., :3] * a).astype(np.uint8)


# ---------- Rook sticker ----------
def sticker(pose, expr, t, s=1.6, hat=None, extra=None, flip=False):
    sw, sh = int(260 * s), int(400 * s)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh); c = cairo.Context(surf)
    rk.RIM[0] = None
    rk.person(c, sw / 2, sh - 30 * s, s, pose, expr, t, rook=True, hat=hat, flip=flip)
    if extra: extra(c, sw / 2, sh - 30 * s, s)
    surf.flush()
    a = np.frombuffer(surf.get_data(), np.uint8).reshape(sh, surf.get_stride() // 4, 4)[:, :sw].copy()
    al = a[..., 3]
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(17 * s) | 1,) * 2)
    out = cv2.GaussianBlur(cv2.dilate(al, ker), (3, 3), 0)
    f = al[..., None].astype(np.float32) / 255
    rgb = (a[..., :3] + np.array([226, 243, 250], np.float32) * (1 - f)).clip(0, 255).astype(np.uint8)
    return np.dstack([rgb, out])


def rook(fr, x, y, t, pose, expr, s=1.6, k=1.0, hat=None, extra=None, flip=False, tilt=2.5):
    """x,y = feet position; k = pop-in 0..1; wobbles on twos like stop motion"""
    if k <= 0: return
    st = sticker(pose, expr, t, s, hat, extra, flip)
    h = st.shape[0]
    wob = tilt * (1 if int(t * 5) % 2 else -1)
    sc = back(k)
    yy = y - h / 2 + 30 * s + (1 - eout(k)) * 500
    sh = st.copy(); sh[..., :3] = 10
    paste(fr, sh, x + 9, yy + 12, sc, wob, 0.38)
    paste(fr, st, x, yy, sc, wob)


def fork(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    hx, hy = 78, -272
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(7); c.set_source_rgb(.35, .35, .38)
    c.move_to(hx, hy + 45); c.line_to(hx, hy - 20); c.stroke()
    for d in (-10, 0, 10): c.move_to(hx + d, hy - 20); c.line_to(hx + d, hy - 48)
    c.stroke()
    c.move_to(hx - 32, hy - 45); c.curve_to(hx - 30, hy - 85, hx + 25, hy - 90, hx + 32, hy - 52)
    c.curve_to(hx + 20, hy - 34, hx - 20, hy - 30, hx - 32, hy - 45); c.close_path()
    rk.fill_stroke(c, '#d6261e', 5); c.restore()


def umbrella(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_line_width(7); c.set_source_rgb(.1, .1, .1); c.move_to(76, -262); c.line_to(76, -345); c.stroke()
    c.restore()


# ---------- overlay (HUD, captions) via cairo ----------
rk.ORANGE = (1.0, 0.48, 0.17)
CAPC = {}
HDR = {}
LABEL = {'hook': 'MARCH 3, 1876', 'hook2': 'TRUE STORY', 'soap': 'BATH CO., KY', 'splat': '11-SOMETHING AM', 'fall': 'BATH CO., KY', 'cat': 'THE CROUCH FARM',
         'crowd': 'THE CROUCH FARM', 'taste': 'TASTE TEST', 'news': 'MARCH 10, 1876', 'lab': 'THE THEORIES', 'vulture': 'THE BEST THEORY', 'flock': 'THE BEST THEORY',
         'jar': 'STILL A MYSTERY'}
LABEL['splat'] = 'BATH CO., KY'


def surf_np(s):
    s.flush()
    return np.frombuffer(s.get_data(), np.uint8).reshape(s.get_height(), s.get_stride() // 4, 4)[:, :s.get_width()].copy()


def blend_pm(fr, p, x, y, al=1.0):
    """premultiplied BGRA onto frame"""
    x, y = int(x), int(y)
    xa, ya = max(0, x), max(0, y); xb, yb = min(W, x + p.shape[1]), min(H, y + p.shape[0])
    if xb <= xa or yb <= ya: return
    q = p[ya - y:yb - y, xa - x:xb - x].astype(np.float32) * al
    reg = fr[ya:yb, xa:xb]
    reg[:] = (reg * (1 - q[..., 3:4] / 255) + q[..., :3]).clip(0, 255).astype(np.uint8)


def caption(fr, li, t):
    if li not in CAPC:
        CAPC[li] = surf_np(rk.pil_to_surface(rk.text_image(L[li]['cap'], 84, maxw=940, hl=(255, 64, 48), stroke=11)))
    p = CAPC[li]; k = t - L[li]['start'] + 0.05
    s = lerp(0.78, 1.0, back(k / 0.2))
    q = p if abs(s - 1) < .004 else cv2.resize(p, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    blend_pm(fr, q, W / 2 - q.shape[1] / 2, 215 + p.shape[0] / 2 - q.shape[0] / 2, clamp(k / 0.07))


def cairo_layer(fn):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s); fn(c); return surf_np(s)


_src = open(rk.__file__).read()
_a = _src.index('def choice_buttons'); _b = _src.index('_tcache = {}')
exec(_src[_a:_b].replace("'#ff7a2b'", "'#c8281e'").replace("'#36a852'", "'#3a2c22'"), rk.__dict__)

DARK = (ART['crowd'].astype(np.float32) * 0.42).astype(np.uint8)
ART['dark'] = cv2.GaussianBlur(DARK, (0, 0), 3)


def flash(fr, a, c=(255, 255, 255)):
    if a <= 0: return fr
    return cv2.addWeighted(fr, 1 - a, np.full_like(fr, c[::-1]), a, 0)


def frame(t):
    si = max(i for i, s in enumerate(SC) if s['start'] <= t + 1e-6)
    S = SC[si]; sc = S['scene']; dur = S['end'] - S['start']; lt = t - S['start']; k = lt / dur
    li = max([i for i in S['idx'] if L[i]['start'] <= t + .02] or [S['idx'][0]]); sub = S['idx'].index(li)
    lst = L[li]['start']; lend = L[li + 1]['start'] if li + 1 < len(L) else TOTAL
    ls = max(0, t - lst); lk = clamp(ls / (lend - lst))
    pop = lambda d=0.0: clamp((lt - d) / 0.35)
    cut_t = lt
    if sc == 'hook':
        c = CLIP['fall']; fr = c[min(len(c) - 1, int(lt * 24))].copy()
        if lt > 1.6:
            q = lt - 1.6; paste(fr, CHUNKS[0], 330 + 40 * q, -300 + 1500 * q, 1.5, 60 * q, blur=25)
        if lt > 2.7:
            q = lt - 2.7; paste(fr, CHUNKS[1], 800 - 60 * q, -300 + 1700 * q, 1.3, -70 * q, blur=25)
    elif sc == 'hook2':
        fr = shot('taste', (330, 850, 1.75), (330, 830, 2.05), k)
    elif sc == 'soap':
        fr = shot('soap', (576, 1100, 1.05), (520, 980, 1.22), k)
        rook(fr, 905, 1590, t, 'wave' if sub == 0 else 'point', 'smile' if sub == 0 else 'happy', 1.75, pop(0.5), flip=sub == 1)
    elif sc == 'splat':
        hit = 0.42
        q = lt - hit
        sh = 22 * math.exp(-max(0, q) * 6) if q > 0 else 0
        fr = shot('soap', (520, 980, 1.22), (520, 980, 1.3), k, sh * math.sin(t * 70), sh * math.cos(t * 61))
        rook(fr, 905, 1590, t, 'scared', 'shock', 1.75)
        y = lerp(-500, 1230, clamp(lt / hit) ** 2)
        if q > 0:
            rng = np.random.default_rng(3)
            for i in range(26):
                a = rng.uniform(0, 2 * math.pi); d = rng.uniform(260, 620) * eout(q / .3); r = int(rng.uniform(6, 30))
                cv2.circle(fr, (int(470 + d * math.cos(a)), int(1230 + d * .75 * math.sin(a))), r, RED[::-1], -1, cv2.LINE_AA)
        paste(fr, CHUNKS[0], 470, y, 1.45 + (0.25 * math.exp(-q * 9) if q > 0 else 0), 20 * clamp(lt / hit), blur=0 if q > 0 else 45)
        if 0 <= q < .1: fr = flash(fr, .6)
    elif sc == 'fall':
        c = CLIP['fall']; fr = c[min(len(c) - 1, 40 + int(lt * 26))].copy()
        for i, (x, d, sz, sp) in enumerate(((180, .0, 1.0, 1500), (860, .5, 1.2, 1700), (420, 1.1, .9, 1500), (930, 1.6, 1.0, 1600))):
            if lt > d: paste(fr, CHUNKS[i % 4], x, -260 + sp * (lt - d), sz, 80 * (lt - d) * (1 if i % 2 else -1), blur=21)
        rook(fr, 560, 1640, t, 'scared', 'scared', 2.1, pop())
    elif sc == 'cat':
        if sub == 0: fr = shot('cat', (900, 850, 1.55), (900, 800, 1.85), lk)
        else: fr = shot('cat', (560, 1330, 1.35), (620, 1400, 1.75), lk)
        cut_t = ls
    elif sc == 'crowd':
        fr = shot('crowd', (640, 760, 1.5), (600, 1150, 1.1), k)
        rook(fr, 230, 1650, t, 'shrug', 'worried', 1.85, clamp((lt - 1.5) / .35))
    elif sc == 'taste':
        cut_t = ls
        if sub == 0: fr = shot('taste', (600, 950, 1.1), (600, 930, 1.3), lk)
        elif sub == 1: fr = shot('taste', (300, 830, 1.7), (320, 820, 1.95), lk)
        elif sub == 2: fr = shot('taste', (900, 790, 1.75), (890, 780, 2.0), lk)
        else:
            fr = shot('dog', (400, 880, 1.85), (370, 900, 2.1), lk)
            rook(fr, 870, 1660, t, 'stand', 'sad', 1.6, clamp((ls - 1.0) / .35))
    elif sc == 'news':
        fr = shot('news', (400, 720, 1.9), (576, 1000, 1.08), eout(k * 1.15))
    elif sc == 'lab':
        cut_t = ls
        if sub == 0: fr = shot('lab', (300, 1500, 1.7), (900, 1200, 1.6), lk)
        else: fr = shot('lab', (560, 1000, 1.2), (560, 960, 1.75), lk)
    elif sc == 'vulture':
        c = CLIP['vulture']; fr = c[min(len(c) - 1, int(k * (len(c) - 1)))].copy()
        z = 1.0 + .35 * (1 - eout(lt / .35)) + .06 * k
        fr = cv2.warpAffine(fr, cv2.getRotationMatrix2D((640, 640), 0, z), (W, H), flags=cv2.INTER_LINEAR)
    elif sc == 'flock':
        fr = shot('flock', (576, 600, 1.35), (576, 1500, 1.25), k)
        rng = np.random.default_rng(5)
        for i in range(9):
            x = rng.uniform(60, 1020); d = rng.uniform(0, 2.2); v = rng.uniform(900, 1300)
            if lt > d: paste(fr, CHUNKS[i % 4], x, -120 + v * (lt - d), rng.uniform(.25, .5), 120 * lt * (1 if i % 2 else -1), blur=11)
    elif sc == 'jar':
        cut_t = ls
        if sub == 0: fr = shot('jar', (700, 1050, 1.12), (720, 1080, 1.5), lk)
        else: fr = shot('jar', (590, 1330, 2.3), (590, 1330, 1.9), lk)
    elif sc in ('choiceA', 'choiceB', 'vote'):
        fr = shot('dark', (576, 1024, 1.05), (576, 1024, 1.12), k)
        cut_t = 1 if sc != 'choiceA' else lt
        ye = 1080
        if sc == 'choiceA':
            drop = 0.7
            rook(fr, 540, ye, t, 'wave' if lt > drop else 'stand', 'shock' if lt < 1.4 else 'smile', 2.0, 1.0, extra=fork if lt > 1.4 else None)
            if lt < 1.4: paste(fr, CHUNKS[2], 820, lerp(-300, 1040, clamp(lt / drop) ** 2), 1.0, 40 * clamp(lt / drop))
        elif sc == 'choiceB':
            rook(fr, 540 + 60 * math.sin(lt * 9), ye, t, 'scared', 'scared', 2.0)
        else:
            rook(fr, 540, ye, t, 'shrug', 'talk', 2.0)
        ap = 1.0 if sc != 'choiceA' else clamp((lt - 1.45) / .4) * .55
        if ap > 0:
            act = {'choiceA': 'A', 'choiceB': 'B'}.get(sc)
            if sc == 'choiceB': ap = .55 + .45 * clamp(lt / .3)
            blend_pm(fr, cairo_layer(lambda c: rk.choice_buttons(c, 'Take a bite', 'Run inside', active=act, t=t, y=1170, appear=ap)), 0, 0)
    else:
        l = cairo_layer(lambda c: rk.follow_screen(c, lt)); fr = l[..., :3].copy()
        return fr if lt > .1 else flash(fr, .4 * (1 - lt / .1))
    # punchy cut
    if cut_t < .3 and t > .3:
        z = 1 + .06 * (1 - eout(cut_t / .3))
        fr = cv2.warpAffine(fr, cv2.getRotationMatrix2D((W / 2, H / 2), 0, z), (W, H), flags=cv2.INTER_LINEAR)
        fr = flash(fr, .25 * max(0, 1 - cut_t / .1), (250, 240, 220))
    # HUD
    if sc in LABEL:
        if sc not in HDR: HDR[sc] = surf_np(rk.header_surface(14, LABEL[sc]))
        blend_pm(fr, HDR[sc], 0, 0)
    elif sc != 'follow':
        if 'v' not in HDR: HDR['v'] = surf_np(rk.header_surface(14, 'YOUR CALL'))
        blend_pm(fr, HDR['v'], 0, 0)
    if t >= L[li]['start'] - .05: caption(fr, li, t)
    return fr


if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        ts = []
        for i, l in enumerate(L):
            ts.append(l['start'] + (l['end'] - l['start']) * .62)
        ts += [float(x) for x in sys.argv[2:]]
        ims = [cv2.resize(frame(t), (270, 480), interpolation=cv2.INTER_AREA) for t in ts]
        while len(ims) % 7: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(f'{E}/sheet.jpg', np.vstack([np.hstack(ims[i:i + 7]) for i in range(0, len(ims), 7)]), [1, 88])
        print(TOTAL)
    else:
        a, b, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        n = int(TOTAL * FPS); b = min(b, n)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'fast', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for f in range(a, b): p.stdin.write(frame(f / FPS).tobytes())
        p.stdin.close(); p.wait(); print('done', a, b, n)
