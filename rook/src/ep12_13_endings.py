"""Add a 'what really happened' ending to stored Eps 12 + 13 so they clear 61s."""
import sys, json, math, subprocess
sys.path.insert(0, '/home/claude/rook'); sys.path.insert(0, '/home/claude/clips/rook/src')
import numpy as np, soundfile as sf
import rk
from rk import *
import audio
ep = int(sys.argv[1]); d = f'x{ep}'; L = json.load(open(f'/home/claude/rook/{d}/lines.json'))
HAT = 'pilot' if ep == 12 else 'sailor'

def plane(ctx, x, y, s, t):
    ctx.save(); ctx.translate(x, y + 5 * math.sin(t * 2)); ctx.rotate(0.012 * math.sin(t * 1.6)); ctx.scale(s, s)
    ctx.move_to(300, -60); ctx.line_to(420, -210); ctx.line_to(470, -210); ctx.line_to(425, -40); ctx.close_path(); fill_stroke(ctx, '#23407a', 6)
    ctx.move_to(-430, 0); ctx.curve_to(-420, -70, -340, -92, -250, -92); ctx.line_to(330, -92); ctx.curve_to(400, -88, 440, -60, 470, -40)
    ctx.curve_to(400, 40, 300, 60, 100, 62); ctx.line_to(-300, 62); ctx.curve_to(-390, 60, -430, 40, -430, 0); ctx.close_path(); fill_stroke(ctx, '#f4f6fa', 7)
    rrect(ctx, -330, 5, 700, 14, 4); rgb(ctx, '#23407a'); ctx.fill()
    for i in range(15): rrect(ctx, -290 + i * 42, -48, 20, 26, 6); rgb(ctx, '#23314a'); ctx.fill()
    ctx.move_to(-425, -30); ctx.line_to(-370, -62); ctx.line_to(-345, -30); ctx.close_path(); fill_stroke(ctx, '#23314a', 4)
    ctx.restore()

def ferry(ctx, x, y, s, t, flip=1):
    ctx.save(); ctx.translate(x, y + 6 * math.sin(t * 2.3 + x)); ctx.scale(s * flip, s)
    rrect(ctx, -90, -120, 150, 60, 8); fill_stroke(ctx, '#ffffff', 5)
    for i in range(4): rrect(ctx, -78 + i * 34, -106, 22, 24, 4); rgb(ctx, '#23314a'); ctx.fill()
    ctx.move_to(-130, -60); ctx.line_to(150, -60); ctx.line_to(105, 10); ctx.line_to(-110, 10); ctx.close_path(); fill_stroke(ctx, '#e2571e', 6)
    ctx.restore()

def river(ctx, t):
    vgrad(ctx, 0, 1200, '#8ea4bf', '#dfe8f1')
    R = np.random.default_rng(12); x = -20
    while x < W:
        w = int(R.integers(60, 130)); h = int(R.integers(180, 520))
        ctx.rectangle(x, 1130 - h, w, h); rgb(ctx, '#7f90a8'); ctx.fill()
        for yy in range(1130 - h + 20, 1110, 34):
            for xx in range(x + 12, x + w - 14, 24): ctx.rectangle(xx, yy, 9, 14); rgb(ctx, '#a9b7c9'); ctx.fill()
        x += w + 6
    water(ctx, 1130, t, '#54789c', '#1c3550', amp=8)

if ep == 13: import types; sys.argv = ['x', 'none']; src = open('/home/claude/clips/rook/src/ep10.py').read().replace("L = json.load(open('/home/claude/rook/ep10/lines.json'))", ""); B = types.ModuleType('B'); exec(src.split("if __name__")[0], B.__dict__)

def draw(ctx, sc, lt, t, sub, dur, line):
    k = clamp(lt / dur)
    kw = dict(rook=True, hat=HAT, shirt='#e9e2cf' if ep == 13 else '#ffffff')
    rk.RIM[0] = (0.93, 0.85, 0.7, 0.55) if sc == 'real' else None
    if sc == 'real':
        vgrad(ctx, 0, H, '#3b2a20', '#140e0a'); glow(ctx, 540, 1150, 620, '#ff8a3d', .35)
        person(ctx, 540, 1500, 2.4, 'point', 'talk', t, **kw)
    elif sc == 'land':
        river(ctx, t); q = eout(lt / 1.6)
        ctx.save(); ctx.translate(0, 0)
        plane(ctx, lerp(1300, 500, q), lerp(760, 1290, q), .95, t)
        ctx.restore()
        if .75 < q:
            for i in range(16):
                a = -math.pi * (i + .5) / 16; r = 420 * clamp((q - .75) * 4); circle(ctx, 500 + math.cos(a) * r, 1320 + math.sin(a) * r * .5, 14 * (1 - clamp((lt - 1.4) / 1.4)) + .1); ctx.set_source_rgba(1, 1, 1, .8); ctx.fill()
        water(ctx, 1350, t, '#4a6d90', '#16304a', amp=9)
    elif sc in ('safe', 'all'):
        river(ctx, t); q = eout(lt / 1.4) if sc == 'safe' else 1
        ferry(ctx, lerp(-200, 170, q), 1290, 1.0, t); ferry(ctx, lerp(1300, 930, q), 1290, 1.0, t, -1)
        plane(ctx, 540, 1400, .95, t)
        for i in range(7): person(ctx, 270 + i * 88, 1465 + 5 * math.sin(t * 2), .52, 'up' if sc == 'all' else 'stand', 'happy' if sc == 'all' else 'flat', t + i, shirt=('#c94b3b', '#3f7fc4', '#e0b13a')[i % 3])
        water(ctx, 1470, t, '#4a6d90', '#16304a', amp=9)
        if sc == 'all':
            big_text(ctx, '155 / 155', 820, 150, eout(lt / .35), color=(255, 210, 120))
            person(ctx, 540, 1860, 1.05, 'up', 'happy', t, **kw, bob=-abs(math.sin(t * 5)) * 12)
        else: person(ctx, 880, 1860, 1.05, 'wave', 'smile', t, **kw)
    elif sc == 'sail':
        ph = (lt * .55) % 1
        B.sky(ctx, 'day' if int(lt * 1.6) % 2 == 0 else 'night', t); B.sea(ctx, 1200, t, 'day' if int(lt * 1.6) % 2 == 0 else 'night')
        ctx.save(); ctx.translate(540, 1390); ctx.rotate(.06 * math.sin(t * 2.2))
        ctx.set_line_width(12); rgb(ctx, '#4a3322'); ctx.move_to(0, -30); ctx.line_to(0, -520); ctx.stroke()
        ctx.move_to(10, -510); ctx.curve_to(190, -400, 210, -260, 180, -190); ctx.line_to(10, -190); ctx.close_path(); fill_stroke(ctx, '#f3ead2', 6)
        ctx.restore(); B.launch(ctx, 540, 1390, 1.55, t, n=9, low=.4)
        big_text(ctx, f'DAY {max(1, int(47 * eout(k / .85)))}', 760, 150, 1.0, color=(255, 122, 43)); rk._tcache.clear()
    elif sc == 'timor':
        B.map_pac(ctx, t, 1.0)
        circle(ctx, 260, 895, 26 + 40 * ((lt * 1.2) % 1)); ctx.set_line_width(9); ctx.set_source_rgba(1, .48, .17, 1 - (lt * 1.2) % 1); ctx.stroke()
        person(ctx, 270, 880, .9, 'up', 'happy', t, **kw)
    elif sc == 'gone':
        B.sky(ctx, 'dawn', t); B.sea(ctx, 1200, t, 'dawn'); B.ship(ctx, lerp(900, 620, k), 1260, 1.0, t, mode='dawn')
        ctx.save(); ctx.translate(250, 1420); ctx.rotate(-.06); ctx.scale(.62, .62); ctx.translate(-540, 0)
        rrect(ctx, 240, -420, 600, 800, 16); fill_stroke(ctx, '#ead9b0', 8); big_text(ctx, 'WANTED', -310, 120, 1, color=(120, 30, 20)); person(ctx, 540, 230, 1.6, 'stand', 'worried', t, **kw); big_text(ctx, 'MUTINEERS', 305, 78, 1, color=(120, 30, 20)); ctx.restore()

lab = {s: 'WHAT REALLY HAPPENED' for s in ('real', 'land', 'safe', 'all', 'sail', 'timor', 'gone')}
A = '/home/claude/rook/'
if len(sys.argv) > 2 and sys.argv[2] == 'stills':
    pass
mode = 'stills' if 'STILLS' in __import__('os').environ else 'full'
if mode == 'stills':
    S = scenes_from_lines(L, .25); ts = []
    for s in S: ts += [s['start'] + .35 * (s['end'] - s['start']), s['start'] + .85 * (s['end'] - s['start'])]
    st, tot, _ = render(A + d, ep, draw, lab, None, end_pad=.25, t_only=ts); contact(st, A + f'{d}/sheet.png', cols=8, w=220); print(tot)
else:
    import os
    S = scenes_from_lines(L, .25); tot = S[-1]['end']
    if not os.path.exists(A + f'{d}/ext.mp4'): render(A + d, ep, draw, lab, A + f'{d}/ext.mp4', end_pad=.25)
    m = audio.Mix(tot)
    for s in S: m.add(audio.whoosh(), max(0, s['start'] - .15), .5)
    audio.pad(m, [['C3', 'E3', 'G3'], ['G2', 'B2', 'D3'], ['A2', 'C3', 'E3'], ['F2', 'A2', 'C3']], 0, tot, 2.4, .11)
    m.sfx += (.16 * audio.lp(m.noise, 700) * m.env(S[1]['start'], tot)).astype(np.float32)
    if ep == 12: m.add(audio.splash(1.6), S[1]['start'] + 1.0, 1.6); m.add(audio.ding(1318, 1.4), S[3]['start'] + .1, 1.0)
    else: m.add(audio.ding(1318, 1.4), S[2]['start'] + .1, 1.0); m.add(audio.hit(1.2, 45), S[3]['start'], .9)
    audio.finish(m, A + f'{d}/vo.wav', A + f'{d}/mix.wav')
    F = {12: ('rook_ep12_miracle_on_the_hudson', 1510), 13: ('rook_ep13_mutiny_on_the_bounty', 1524)}[ep]
    c = round(F[1] / 30, 4); src = f'/home/claude/clips/rook/{F[0]}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', A + f'{d}/ext.mp4', '-i', A + f'{d}/mix.wav', '-filter_complex',
        f'[0:v]split[v1][v2];[v1]trim=0:{c},setpts=PTS-STARTPTS[a];[v2]trim={c},setpts=PTS-STARTPTS[z];[1:v]setpts=PTS-STARTPTS,format=yuv420p[e];'
        f'[0:a]asplit[s1][s2];[s1]atrim=0:{c},asetpts=PTS-STARTPTS,afade=t=out:st={c-.12:.3f}:d=0.12[aa];[s2]atrim={c},asetpts=PTS-STARTPTS,afade=t=in:d=0.05[az];'
        f'[2:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=mono,atrim=0:{tot},asetpts=PTS-STARTPTS[ae0];[aa]aformat=channel_layouts=mono[ab];[az]aformat=channel_layouts=mono[ac];'
        f'[a][ab][e][ae0][z][ac]concat=n=3:v=1:a=1[v][o]', '-map', '[v]', '-map', '[o]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', A + f'{F[0]}_v2.mp4'], check=True)
    print('done', tot)
