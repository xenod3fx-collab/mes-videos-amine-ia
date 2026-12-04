"""Nelyvo ads builder: shots -> grade -> text -> end card -> audio -> H.264/AAC mp4.

All frames are produced in Python (PIL + numpy) and piped to one ffmpeg encoder per video.
"""
import os, sys, json, math, subprocess, wave, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SP = '/tmp/claude-0/s/807254263493/scratchpad/'
V1 = '/home/user/mes-videos-amine-ia/etape1_visuels/visuels/'
W, H, FPS = 1080, 1920, 30
SR = 48000
FONT = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
NB = ' '

# ---------------------------------------------------------------- sources
STILLS = {
    'G1': SP + 'up/G1_up2.png', 'G2': SP + 'up/G2_up2.png', 'G10': SP + 'up/G10_up2.png', 'G12': SP + 'up/G12_up2.png',
    'G6b': SP + 'final/G6b_clean.png', 'G8': V1 + 'G8_salon_avant.jpg',
}
CLIPS = {
    'G3': SP + 'anim/G3_anim.mp4', 'G4': SP + 'anim/G4_anim.mp4', 'G5': SP + 'anim/G5_anim.mp4',
    'G6': SP + 'anim/G6_anim.mp4', 'G7': SP + 'anim/G7_anim.mp4', 'G9': SP + 'anim/G9_anim.mp4',
    'G11': SP + 'anim/G11_anim.mp4',
    'R1c_b': SP + 'up/r1c_bright_clean.mp4', 'R1c_d': SP + 'up/r1c_dim_clean.mp4',
}
# lamp centre (x, y) normalised, measured on the stills (used for still shots)
LAMP = {'G1': (0.49, 0.54), 'G2': (0.52, 0.53), 'G10': (0.42, 0.56), 'G12': (0.50, 0.61),
        'G6b': (0.49, 0.63), 'G8': (0.50, 0.63)}

# per-source colour gains (r,g,b) to pull every shot to the same amber, plus exposure
GRADE = {
    'default': dict(gain=(1.0, 1.0, 1.0), expo=1.0),
    'G4': dict(gain=(1.0, 1.0, 0.88), expo=1.04),
    'G7': dict(gain=(1.0, 0.97, 0.80), expo=1.0),
    'G6': dict(gain=(1.0, 0.98, 0.85), expo=0.90),
    'G8': dict(gain=(1.0, 1.0, 1.0), expo=0.66),      # cold white ceiling light, kept cold on purpose
    'G6b': dict(gain=(1.0, 1.0, 1.0), expo=0.74),
    'R1c_b': dict(gain=(0.97, 1.20, 1.0), expo=1.0),
    'R1c_d': dict(gain=(0.97, 1.22, 1.0), expo=1.9),
}
COLD = {'G8', 'G6b'}
SCRIM = {'R1c_b': 0.28, 'R1c_d': 0.20, 'G7': 0.22, 'G3': 0.14, 'G5': 0.14, 'G9': 0.14, 'G4': 0.14, 'G6': 0.14}


def seg(src, dur, z=(1.0, 1.0), follow=None, t0=0.0, speed=1.0, expo=1.0, scrim=None, sharp=None, c=None):
    return dict(src=src, dur=dur, z=z, follow=follow, t0=t0, speed=speed, expo=expo, scrim=scrim, sharp=sharp, c=c)


# ---------------------------------------------------------------- text
def nbsp(s):
    for p in ('?', '!', ':', ';', '»'):
        s = s.replace(' ' + p, NB + p)
    s = s.replace('« ', '«' + NB).replace('€', '€').replace(' €', NB + '€').replace(' h', NB + 'h')
    return s


def _greedy(text, font, maxw):
    words = text.split(' ')
    lines, cur = [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if font.getlength(t) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def wrap(text, font, maxw):
    """greedy wrap, then balance: smallest width that keeps the same number of lines."""
    lines = _greedy(text, font, maxw)
    n = len(lines)
    if n == 1:
        return lines
    lo, hi = max(font.getlength(w) for w in text.split(' ')), maxw
    best = lines
    for _ in range(24):
        mid = (lo + hi) / 2
        cand = _greedy(text, font, mid)
        if len(cand) <= n:
            best, hi = cand, mid
        else:
            lo = mid
    return best


class Layer:
    def __init__(self, y0, y1, x0, x1, K, L):
        self.y0, self.y1, self.x0, self.x1, self.K, self.L = y0, y1, x0, x1, K, L


def layer_from_rgba(img):
    """img: full-frame PIL RGBA (straight alpha). Returns the compositing layer for its bounding box."""
    a = np.array(img).astype(np.float32)
    A = a[..., 3] / 255.0
    ys, xs = np.nonzero(A > 0.002)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    A = A[y0:y1, x0:x1, None]
    P = a[y0:y1, x0:x1, :3] * A
    return Layer(y0, y1, x0, x1, 1.0 - A, P)


def shadowed(layer_rgba_text, blur=9, alpha=0.60, dy=5):
    """add soft black shadow under an RGBA text layer."""
    a = layer_rgba_text.getchannel('A')
    sh = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha))
    sh2 = a.filter(ImageFilter.GaussianBlur(2.2)).point(lambda v: int(v * 0.35))
    out = Image.new('RGBA', layer_rgba_text.size, (0, 0, 0, 0))
    for s, o in ((sh, dy), (sh2, 2)):
        black = Image.new('RGBA', layer_rgba_text.size, (0, 0, 0, 255))
        m = Image.new('L', layer_rgba_text.size, 0)
        m.paste(s, (0, o))
        black.putalpha(m)
        out = Image.alpha_composite(out, black)
    return Image.alpha_composite(out, layer_rgba_text)


SAFE = dict(x0=int(W * 0.06), x1=int(W * 0.94), y0=int(H * 0.14), y1=int(H * 0.65))


def text_layer(text, y_top=340, size=68, maxlines=3, align='center', min_size=48, lines_override=None):
    text = nbsp(text)
    maxw = SAFE['x1'] - SAFE['x0'] - 12
    while True:
        font = ImageFont.truetype(FONT, size)
        lines = lines_override or wrap(text, font, maxw)
        if len(lines) <= maxlines or size <= min_size:
            break
        size -= 2
    assert len(lines) <= maxlines, (text, lines)
    lh = int(size * 1.22)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, ln in enumerate(lines):
        w = font.getlength(ln)
        x = (W - w) / 2 if align == 'center' else SAFE['x0']
        d.text((x, y_top + i * lh), ln, font=font, fill=(255, 255, 255, 255))
    img = shadowed(img)
    lay = layer_from_rgba(img)
    # safety check: text pixels (not shadow) must sit inside the safe zone
    tb = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(tb)
    for i, ln in enumerate(lines):
        w = font.getlength(ln)
        d2.text(((W - w) / 2, y_top + i * lh), ln, font=font, fill=(255, 255, 255, 255))
    bb = tb.getchannel('A').getbbox()
    assert bb[0] >= SAFE['x0'] and bb[2] <= SAFE['x1'] and bb[1] >= SAFE['y0'] and bb[3] <= SAFE['y1'], (text, bb)
    return lay, dict(lines=lines, size=size, bbox=bb)


def logo_layer(cx=W // 2, y_top=300, width=600):
    lg = Image.open(SP + 'probe/nelyvo_logo_brun_fonce_transparent_1.png').convert('RGBA')
    a = lg.getchannel('A')
    bb = a.getbbox()
    lg = lg.crop(bb)
    a = lg.getchannel('A')
    h = int(lg.height * width / lg.width)
    a = a.resize((width, h), Image.LANCZOS)
    col = Image.new('RGBA', (width, h), (255, 245, 228, 255))
    col.putalpha(a)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    img.paste(col, (cx - width // 2, y_top), col)
    img = shadowed(img, blur=10, alpha=0.55, dy=4)
    lay = layer_from_rgba(img)
    bb2 = (cx - width // 2, y_top, cx + width // 2, y_top + h)
    assert bb2[0] >= SAFE['x0'] and bb2[2] <= SAFE['x1'] and bb2[1] >= SAFE['y0'] and bb2[3] <= SAFE['y1']
    return lay, h


def apply_layer(frame, lay):
    r = frame[lay.y0:lay.y1, lay.x0:lay.x1]
    frame[lay.y0:lay.y1, lay.x0:lay.x1] = r * lay.K + lay.L


# ---------------------------------------------------------------- audio
def load_wav(p):
    w = wave.open(p)
    n, ch = w.getnframes(), w.getnchannels()
    a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
    a = a.reshape(-1, ch)
    if ch == 1:
        a = np.repeat(a, 2, axis=1)
    return a


def to_wav48(src, dst):
    if not os.path.exists(dst):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_s16le', dst], check=True)
    return load_wav(dst)


def loop_to(x, n, xf=int(0.6 * SR)):
    if len(x) >= n:
        return x[:n].copy()
    out = x.copy()
    fi = np.sin(np.linspace(0, np.pi / 2, xf))[:, None]
    fo = np.cos(np.linspace(0, np.pi / 2, xf))[:, None]
    while len(out) < n:
        nxt = x
        mix = out[-xf:] * fo + nxt[:xf] * fi
        out = np.concatenate([out[:-xf], mix, nxt[xf:]])
    return out[:n].copy()


def rms_db(x):
    return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)


def set_rms(x, db):
    return x * 10 ** ((db - rms_db(x)) / 20)


def fade(x, fi=0.3, fo=0.3):
    n = len(x)
    a, b = int(fi * SR), int(fo * SR)
    if a:
        x[:a] *= np.linspace(0, 1, a)[:, None] ** 1.0
    if b:
        x[n - b:] *= np.linspace(1, 0, b)[:, None]
    return x


AUDIO_CACHE = {}


def src_audio(name):
    if name in AUDIO_CACHE:
        return AUDIO_CACHE[name]
    base = SP + 'audio/'
    paths = {'white': base + 'white.wav', 'pink': base + 'pink.wav', 'brown': base + 'brown.wav',
             'water': base + 'water_clean.wav', 'rain': base + 'rain_clean.wav'}
    if name == 'click':
        a = to_wav48(base + 'click.mp3', base + 'click48.wav')
        env = np.abs(a).max(1)
        on = int(np.argmax(env > 0.2 * env.max()))
        s = max(0, on - int(0.01 * SR))
        c = a[s:s + int(0.35 * SR)].copy()
        c *= np.linspace(1, 0, len(c))[:, None] ** 0.5
        c *= 10 ** (-8 / 20) / (np.abs(c).max() + 1e-9)
        AUDIO_CACHE[name] = c
        return c
    a = load_wav(paths[name])
    AUDIO_CACHE[name] = a
    return a


def build_audio(D, spec, out_path, again=0.0):
    """spec: list of dicts(kind='bed', name, rms_db, start, end) / (kind='click', t, gain_db)."""
    n = int(round(D * SR))
    mix = np.zeros((n, 2), np.float32)
    for it in spec:
        if it['kind'] == 'bed':
            s, e = int(it.get('start', 0) * SR), int(it.get('end', D) * SR)
            seg_ = loop_to(src_audio(it['name']), e - s)
            seg_ = set_rms(seg_, it['rms'] + again)
            seg_ = fade(seg_, 0.3, 0.3)
            mix[s:e] += seg_
        else:
            c = src_audio('click') * 10 ** (it.get('gain', 0) / 20)
            s = int(it['t'] * SR)
            mix[s:s + len(c)] += c[:max(0, n - s)]
    th = 0.6
    ab = np.abs(mix)
    over = ab > th
    mix = np.where(over, np.sign(mix) * (th + (1 - th) * np.tanh((ab - th) / (1 - th))), mix).astype(np.float32)
    mix *= 0.8
    a16 = (mix.clip(-1, 1) * 32767).astype(np.int16)
    w = wave.open(out_path, 'wb')
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(a16.tobytes()); w.close()


# ---------------------------------------------------------------- frames
def ease(u):
    return 0.5 - 0.5 * math.cos(math.pi * min(max(u, 0), 1))


def lamp_from_frame(fr):
    sm = Image.fromarray(fr).convert('L').resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.5))
    a = np.array(sm).astype(np.float32)
    ys, xs = np.nonzero(a >= a.max() * 0.93)
    return xs.mean() / a.shape[1], ys.mean() / a.shape[0]


def window(w0, h0, z, lamp, follow, c):
    bw = min(w0, h0 * 9 / 16.0)
    bh = bw * 16 / 9.0
    ww, wh = bw / z, bh / z
    if follow is not None and lamp is not None:
        cx = lamp[0] * w0 - (follow[0] - 0.5) * ww
        cy = lamp[1] * h0 - (follow[1] - 0.5) * wh
    elif c is not None:
        cx, cy = c[0] * w0, c[1] * h0
    else:
        cx, cy = w0 / 2, h0 / 2
    x0 = min(max(cx - ww / 2, 0), w0 - ww)
    y0 = min(max(cy - wh / 2, 0), h0 - wh)
    return x0, y0, x0 + ww, y0 + wh


def clip_frames(path, t0, dur, speed, n=None):
    n = n or int(round(dur * FPS))
    src_dur = n / FPS * speed
    vf = f"crop=1080:1920,setpts=PTS/{speed:.5f},framerate=fps=30" if abs(speed - 1) > 1e-3 else "crop=1080:1920,framerate=fps=30"
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-t', f'{src_dur + 0.2:.3f}', '-i', path, '-vf', vf, '-frames:v', str(n),
           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    last = None
    for i in range(n):
        buf = p.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            fr = last
        else:
            fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
            last = fr
        yield fr
    p.stdout.close()
    p.kill()
    p.wait()


class Grader:
    def __init__(self):
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H * 0.52) / (H * 0.62)) ** 2)
        self.vig = (1.0 - 0.20 * np.clip(r - 0.35, 0, 1) ** 1.6)[..., None].astype(np.float32)
        prof = np.exp(-((np.arange(H, dtype=np.float32) - 480) / 330.0) ** 4)  # flat-ish bump over the text zone
        self.prof = prof[:, None, None].astype(np.float32)
        self.rng = np.random.default_rng(7)

    def __call__(self, fr, src, expo, scrim):
        g = GRADE.get(src, GRADE['default'])
        f = fr.astype(np.float32) * (1 / 255.0)
        f *= np.array(g['gain'], np.float32) * (g['expo'] * expo)
        np.clip(f, 0, 1, out=f)
        f = f * 0.82 + 0.18 * (3 * f * f - 2 * f * f * f)  # gentle S curve
        f += 0.010
        f *= self.vig
        f *= (1.0 - scrim * self.prof)
        n = self.rng.standard_normal((H // 2, W // 2)).astype(np.float32) * 0.016
        n = np.repeat(np.repeat(n, 2, 0), 2, 1)[..., None]
        f += n
        np.clip(f, 0, 1, out=f)
        return f * 255.0


def shot_frames(s, grader):
    src, dur = s['src'], s['dur']
    n = s.get('n') or int(round(dur * FPS))
    scrim = s['scrim'] if s['scrim'] is not None else (0.42 if src in COLD else SCRIM.get(src, 0.12))
    sharp = s['sharp'] if s['sharp'] is not None else (s['z'][1] > 1.25 or src.startswith('R1c'))
    z0, z1 = s['z']
    if src in STILLS:
        im = Image.open(STILLS[src]).convert('RGB')
        w0, h0 = im.size
        lamp = LAMP.get(src)
        for i in range(n):
            z = z0 + (z1 - z0) * ease(i / max(n - 1, 1))
            box = window(w0, h0, z, lamp, s['follow'], s['c'])
            out = im.resize((W, H), Image.BICUBIC, box=box)
            if sharp:
                out = out.filter(ImageFilter.UnsharpMask(radius=1.0, percent=40, threshold=3))
            yield grader(np.array(out), src, s['expo'] / (1 + s.get('comp', 0) * (z - z0)), scrim)
    else:
        lamp = None
        for i, fr in enumerate(clip_frames(CLIPS[src], s['t0'], dur, s['speed'], n)):
            z = z0 + (z1 - z0) * ease(i / max(n - 1, 1))
            if s['follow'] is not None:
                lp = lamp_from_frame(fr)
                lamp = lp if lamp is None else (lamp[0] * 0.8 + lp[0] * 0.2, lamp[1] * 0.8 + lp[1] * 0.2)
            if z > 1.001 or s['c'] is not None:
                box = window(W, H, z, lamp, s['follow'], s['c'])
                out = Image.fromarray(fr).resize((W, H), Image.BICUBIC, box=box)
                if sharp:
                    out = out.filter(ImageFilter.UnsharpMask(radius=1.0, percent=40, threshold=3))
                fr = np.array(out)
            elif sharp:
                fr = np.array(Image.fromarray(fr).filter(ImageFilter.UnsharpMask(radius=1.0, percent=40, threshold=3)))
            yield grader(fr, src, s['expo'] / (1 + s.get('comp', 0) * (z - z0)), scrim)


# ---------------------------------------------------------------- end card
END_DUR = 1.5


def endcard_layers():
    lays = []
    lg, h = logo_layer(y_top=330, width=600)
    lays.append(lg)
    l1, i1 = text_layer('Lumière aurore + bruit blanc + enceinte', y_top=330 + h + 70, size=54, maxlines=2)
    lays.append(l1)
    y2 = 330 + h + 70 + len(i1['lines']) * int(i1['size'] * 1.22) + 50
    l2, i2 = text_layer('69,90 €, livraison offerte', y_top=y2, size=64, maxlines=1)
    lays.append(l2)
    return lays


# ---------------------------------------------------------------- ad renderer
def render_ad(ad, out_path, work=None, preview=False):
    work = work or SP + 'work/'
    os.makedirs(work, exist_ok=True)
    D = ad['dur']
    end_start = D - END_DUR
    grader = Grader()
    # text layers
    tl = []
    meta = []
    for ent in ad['texts']:
        txt, t_in, t_out = ent[:3]
        lo = ent[3] if len(ent) > 3 else None
        lay, info = text_layer(txt, size=ad.get('size', 72), lines_override=lo)
        tl.append((lay, t_in, t_out))
        meta.append(dict(text=txt, t_in=t_in, t_out=t_out, **info))
    # two-line reveal texts (ad 04): list of (lines, t_in) handled by 'texts' entries with distinct y
    end_lays = endcard_layers()
    audio_path = work + os.path.basename(out_path).replace('.mp4', '.wav')
    build_audio(D, ad['audio'], audio_path, ad.get('again', 0.0))
    shots = ad['shots'] + [seg('G12', END_DUR, z=(1.0, 1.05), scrim=0.0)]
    cum = 0.0
    prev = 0
    shots2 = []
    for s in shots:
        cum += s['dur']
        nf = int(round(cum * FPS + 1e-6)) - prev
        prev += nf
        shots2.append(dict(s, n=nf))
    shots = shots2
    for i, s in enumerate(shots):
        if i == 0:
            s['expo'] *= ad.get('boost', 1.0)
            s['comp'] = 0.9
        elif i == len(shots) - 1:
            s['expo'] *= 0.72
        else:
            s['expo'] *= 0.94
    total = sum(s['n'] for s in shots)
    assert total == int(round(D * FPS)), (ad['id'], total, D * FPS)
    vf = 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p'
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', audio_path, '-vf', vf, '-c:v', 'libx264', '-preset', 'fast' if not preview else 'veryfast',
           '-crf', '22' if not preview else '26', '-maxrate', '10M', '-bufsize', '20M', '-profile:v', 'high', '-r', str(FPS), '-g', '60',
           '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
           '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-t', f'{D:.3f}', '-movflags', '+faststart', out_path]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    fi = 0
    stats = []
    for s in shots:
        for fr in shot_frames(s, grader):
            t = fi / FPS
            if t >= end_start - 1e-6:
                for lay in end_lays:
                    apply_layer(fr, lay)
            else:
                for lay, a, b in tl:
                    if a - 1e-6 <= t < b - 1e-6:
                        apply_layer(fr, lay)
            out = np.clip(fr, 0, 255).astype(np.uint8)
            if fi % 3 == 0:
                stats.append(float(out[::8, ::8].mean()))
            enc.stdin.write(out.tobytes())
            fi += 1
    enc.stdin.close()
    rc = enc.wait()
    assert rc == 0, rc
    info = dict(id=ad['id'], file=out_path, dur=D, frames=fi, text=meta,
                shots=[dict(src=s['src'], dur=s['dur'], t0=s['t0'], z=s['z']) for s in shots],
                lum_every3=[round(v, 1) for v in stats])
    json.dump(info, open(out_path.replace('.mp4', '.json'), 'w'), ensure_ascii=False)
    return info
