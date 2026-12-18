"""Nelyvo graphics: logo, hook pills, end card frames, band mask."""
import math, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = os.path.dirname(os.path.abspath(__file__))
FB = f"{S}/fonts/fredoka-latin-700-normal.ttf"
FS = f"{S}/fonts/fredoka-latin-600-normal.ttf"
INK = (34, 34, 40)
BLUE = (140, 203, 240)
YEL = (255, 212, 92)
PINK = (255, 170, 190)
BG_BLUE = (220, 239, 251)


def kitten(d, cx, cy, r, col, tilt=0):
    """Kawaii kitten head centred at cx,cy radius r."""
    dark = tuple(max(0, c - 70) for c in col)
    # ears
    for sx in (-1, 1):
        ex = cx + sx * r * 0.62
        ear = [(ex - r * 0.42, cy - r * 0.45), (ex + sx * r * 0.18, cy - r * 1.25), (ex + r * 0.42, cy - r * 0.45)]
        d.polygon(ear, fill=col, outline=INK, width=max(3, int(r * 0.07)))
        inner = [(ex - r * 0.22, cy - r * 0.55), (ex + sx * r * 0.13, cy - r * 1.0), (ex + r * 0.22, cy - r * 0.55)]
        d.polygon(inner, fill=PINK)
    # head
    d.ellipse([cx - r, cy - r * 0.85, cx + r, cy + r * 0.85], fill=col, outline=INK, width=max(3, int(r * 0.07)))
    # eyes
    for sx in (-1, 1):
        ex, ey = cx + sx * r * 0.42, cy - r * 0.05
        d.ellipse([ex - r * 0.16, ey - r * 0.21, ex + r * 0.16, ey + r * 0.21], fill=INK)
        d.ellipse([ex - r * 0.07, ey - r * 0.15, ex + r * 0.04, ey - r * 0.03], fill="white")
        # blush
        bx = cx + sx * r * 0.68
        d.ellipse([bx - r * 0.15, cy + r * 0.22, bx + r * 0.15, cy + r * 0.36], fill=PINK)
    # nose + mouth
    d.polygon([(cx - r * 0.08, cy + r * 0.17), (cx + r * 0.08, cy + r * 0.17), (cx, cy + r * 0.26)], fill=(240, 120, 150))
    w = max(3, int(r * 0.06))
    d.arc([cx - r * 0.2, cy + r * 0.16, cx, cy + r * 0.38], 0, 180, fill=INK, width=w)
    d.arc([cx, cy + r * 0.16, cx + r * 0.2, cy + r * 0.38], 0, 180, fill=INK, width=w)


def paw(d, cx, cy, r, col):
    d.ellipse([cx - r * 0.6, cy - r * 0.2, cx + r * 0.6, cy + r * 0.65], fill=col)
    for ang, dist, rr in ((-150, 0.78, 0.26), (-110, 0.9, 0.27), (-70, 0.9, 0.27), (-30, 0.78, 0.26)):
        a = math.radians(ang)
        px, py = cx + math.cos(a) * r * dist, cy + math.sin(a) * r * dist
        d.ellipse([px - r * rr, py - r * rr * 1.15, px + r * rr, py + r * rr * 1.15], fill=col)


def logo(scale=1.0):
    """Nelyvo logo on transparent bg. Returns RGBA ~ (900x430)*scale."""
    k = 3  # supersample
    W, H = 900 * k, 430 * k
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FB, 230 * k)
    txt = "nelyvo"
    bb = d.textbbox((0, 0), txt, font=f)
    tw = bb[2] - bb[0]
    tx = (W - tw) // 2 - bb[0] - 30 * k
    ty = 165 * k - bb[1]
    # kittens peeking above the text
    kitten(d, tx + bb[0] + 150 * k, 150 * k, 78 * k, BLUE)
    kitten(d, tx + bb[0] + 470 * k, 168 * k, 64 * k, YEL)
    d.text((tx, ty), txt, font=f, fill=INK)
    paw(d, tx + bb[2] + 75 * k, 300 * k, 46 * k, INK)
    im = im.resize((int(900 * scale), int(430 * scale)), Image.LANCZOS)
    return im


def rounded_pill(w, h, fill, radius=None, shadow=True, border=None):
    pad = 30
    im = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    r = radius or h // 2
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([pad, pad + 8, pad + w, pad + h + 8], r, fill=(0, 0, 0, 70))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([pad, pad, pad + w, pad + h], r, fill=fill, outline=border, width=6 if border else 0)
    return im, pad


def hook_png(lines, out, min_w=0, min_h=0):
    """lines: list of list of (text, color). Draw kawaii pill with two kittens."""
    f = ImageFont.truetype(FB, 50)
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    sizes = []
    for ln in lines:
        w = sum(tmp.textlength(t, font=f) for t, _ in ln)
        sizes.append(w)
    lh = 58
    w = min(max(int(max(sizes)) + 80, min_w), 600)
    h = max(lh * len(lines) + 46, min_h)
    im, pad = rounded_pill(w, h, (255, 250, 236, 255), radius=46, border=BLUE + (255,))
    d = ImageDraw.Draw(im)
    y0 = pad + (h - lh * len(lines)) // 2 - 4
    for i, ln in enumerate(lines):
        x = pad + (w - sizes[i]) / 2
        for t, col in ln:
            d.text((x, y0 + i * lh), t, font=f, fill=col)
            x += tmp.textlength(t, font=f)
    # little kittens on the pill corner
    full = Image.new("RGBA", (im.width + 40, im.height + 60), (0, 0, 0, 0))
    full.paste(im, (20, 50), im)
    dd = ImageDraw.Draw(full)
    kitten(dd, 20 + pad + 60, 50 + pad - 6, 30, BLUE)
    kitten(dd, 20 + pad + 125, 50 + pad - 2, 25, YEL)
    full.save(out)
    return full.size


def band_mask(h, out):
    """Feathered horizontal band mask (white centre) 720 x h."""
    im = Image.new("L", (720, h), 0)
    d = ImageDraw.Draw(im)
    f = 22
    d.rectangle([0, f, 720, h - f], fill=255)
    im = im.filter(ImageFilter.GaussianBlur(10))
    im.save(out)


def ease_back(x):
    c1, c3 = 1.70158, 2.70158
    x = min(max(x, 0), 1)
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def ease_out(x):
    x = min(max(x, 0), 1)
    return 1 - (1 - x) ** 3


def endcard_frames(outdir, fps=24, dur=3.0, tagline="Bâtonnets de matatabi 100 % naturels"):
    os.makedirs(outdir, exist_ok=True)
    W, H = 720, 1280
    base = Image.new("RGBA", (W, H), BG_BLUE + (255,))
    # soft confetti dots + faint paws
    d = ImageDraw.Draw(base)
    import random
    rnd = random.Random(7)
    for _ in range(46):
        x, y, r = rnd.randint(0, W), rnd.randint(0, H), rnd.randint(4, 10)
        col = rnd.choice([(255, 255, 255, 255), (255, 236, 170, 255), (190, 226, 248, 255)])
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    lg = logo(0.8)
    fl = ImageFont.truetype(FB, 64)
    ft = ImageFont.truetype(FS, 34)
    paws = [(rnd.randint(40, 680), rnd.randint(0, 1280), rnd.uniform(14, 26), rnd.choice([YEL, (255, 255, 255), PINK])) for _ in range(12)]
    n = int(round(fps * dur))
    for i in range(n):
        t = i / fps
        fr = base.copy()
        dd = ImageDraw.Draw(fr)
        for (px, py, pr, pc) in paws:
            yy = (py - t * 60) % 1300 - 10
            paw(dd, px, yy, pr, pc + (255,))
        # white glow disc behind logo
        s = ease_back(t / 0.55)
        if s > 0.01:
            lw, lh = int(lg.width * s), int(lg.height * s)
            if lw > 2 and lh > 2:
                l2 = lg.resize((lw, lh), Image.LANCZOS)
                fr.alpha_composite(l2, ((W - lw) // 2, 470 - lh // 2))
        # url pill
        a = ease_out((t - 0.5) / 0.45)
        if a > 0:
            txt = "nelyvo.com"
            tw = dd.textlength(txt, font=fl)
            pill, pad = rounded_pill(int(tw + 90), 104, (255, 255, 255, 255), border=YEL + (255,))
            ImageDraw.Draw(pill).text((pad + 45, pad + 10), txt, font=fl, fill=INK)
            pill.putalpha(pill.getchannel("A").point(lambda v: int(v * a)))
            fr.alpha_composite(pill, ((W - pill.width) // 2, int(700 + (1 - a) * 60)))
        a2 = ease_out((t - 0.85) / 0.45)
        if a2 > 0:
            tw = dd.textlength(tagline, font=ft)
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(layer).text(((W - tw) / 2, 850), tagline, font=ft, fill=INK + (int(255 * a2),))
            fr.alpha_composite(layer)
        fr.convert("RGB").save(f"{outdir}/f{i:03d}.png")


if __name__ == "__main__":
    logo(1.0).save(f"{S}/out_logo.png")
    endcard_frames(f"{S}/endcard")


def caption_bar(out, w=700, h=126):
    """Solid kawaii caption bar (cream, blue border, soft shadow)."""
    im, pad = rounded_pill(w, h, (255, 250, 236, 255), radius=44, border=BLUE + (255,))
    im.save(out)
    return im.size, pad
