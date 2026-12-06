#!/usr/bin/env python3
"""Seasonal overlay for the shorts, matching the website (same date windows).
season_for(date) -> name or None; render(name, seconds, folder) writes RGBA PNG frames (540x960, 30 fps)
that build_videos.py lays over the video, scaled to 1080x1920.
Winter (1 Dec - 15 Jan): falling snow with depth and wind, a snow drift along the bottom,
small noir fir trees with a twinkling gold star, a snowman and a gift. Brand colours only."""
import math, os, random, datetime
from PIL import Image, ImageDraw, ImageFilter

SEASONS = [{'name': 'winter', 'from': '12-01', 'to': '01-15'}]
W, H, FPS = 540, 960, 30
NOIR, GOLD, WHITE = (11, 10, 10), (184, 154, 98), (255, 255, 255)


def season_for(d):
    md = d.strftime('%m-%d')
    for s in SEASONS:
        f, t = s['from'], s['to']
        if (f <= md <= t) if f <= t else (md >= f or md <= t):
            return s['name']
    return None


def _bank(x):
    return 34 + 9 * math.sin(x * .021) + 6 * math.sin(x * .0077 + 1) + 3 * math.sin(x * .05 + 2)


def _static_layer():
    """Drift, trees, snowman and gift: drawn once."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    pts = [(0, H)] + [(x, H - _bank(x)) for x in range(0, W + 1, 3)] + [(W, H)]
    ds.polygon([(x, y - 3) for x, y in pts], fill=(11, 10, 10, 70))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(5)))
    d = ImageDraw.Draw(im)
    d.polygon(pts, fill=(250, 251, 252, 255))
    d.polygon([(0, H)] + [(x, H - _bank(x) * .5) for x in range(0, W + 1, 3)] + [(W, H)], fill=(232, 236, 240, 255))

    def tree(cx, h):
        base = H - _bank(cx) * .7
        w = h * .62
        d.rectangle([cx - h * .04, base - h * .12, cx + h * .04, base], fill=NOIR + (230,))
        for i in range(3):
            y0 = base - h * .12 - i * h * .26
            ww = w * (1 - i * .24)
            d.polygon([(cx - ww / 2, y0), (cx, y0 - h * .42), (cx + ww / 2, y0)], fill=NOIR + (235,))
            d.chord([cx - ww / 2, y0 - h * .07, cx + ww / 2, y0 + h * .03], 180, 360, fill=WHITE + (245,))
        return (cx, base - h * .12 - 2 * h * .26 - h * .42, h)

    def snowman(cx, h):
        base = H - _bank(cx) * .7
        r1, r2, r3 = h * .27, h * .2, h * .15
        sm = Image.new('RGBA', (W, H), (0, 0, 0, 0)); s2 = ImageDraw.Draw(sm)
        for (cy, r) in [(base - r1, r1), (base - 2 * r1 - r2 + 3, r2), (base - 2 * r1 - 2 * r2 - r3 + 6, r3)]:
            s2.ellipse([cx - r, cy - r + 2, cx + r, cy + r + 2], fill=(11, 10, 10, 90))
        im.alpha_composite(sm.filter(ImageFilter.GaussianBlur(3)))
        for (cy, r) in [(base - r1, r1), (base - 2 * r1 - r2 + 3, r2), (base - 2 * r1 - 2 * r2 - r3 + 6, r3)]:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE)
        hy = base - 2 * r1 - 2 * r2 - r3 + 6
        d.rectangle([cx - r3 * .95, hy - r3 - 1.5, cx + r3 * .95, hy - r3 + .5], fill=NOIR)
        d.rectangle([cx - r3 * .6, hy - r3 - r3 * 1.1, cx + r3 * .6, hy - r3], fill=NOIR)
        for ex in (-.35, .35):
            d.ellipse([cx + ex * r3 - 1.2, hy - r3 * .15 - 1.2, cx + ex * r3 + 1.2, hy - r3 * .15 + 1.2], fill=NOIR)
        sy = base - 2 * r1 - r2 * .7 + 3
        d.rectangle([cx - r2 * .85, sy, cx + r2 * .85, sy + h * .05], fill=GOLD)
        d.rectangle([cx + r2 * .25, sy, cx + r2 * .25 + h * .05, sy + h * .14], fill=GOLD)
        ay = base - 2 * r1 - r2 + 3
        d.line([(cx - r2 * .9, ay), (cx - r2 * 1.9, ay - r2 * .6)], fill=NOIR, width=2)
        d.line([(cx + r2 * .9, ay), (cx + r2 * 1.9, ay - r2 * .5)], fill=NOIR, width=2)

    def gift(cx, h):
        base = H - _bank(cx) * .7
        d.rectangle([cx - h * .55, base - h, cx + h * .55, base], fill=WHITE, outline=(220, 222, 225))
        d.rectangle([cx - 1, base - h, cx + 1, base], fill=GOLD)
        d.rectangle([cx - h * .55, base - h * .55, cx + h * .55, base - h * .55 + 2], fill=GOLD)
        d.ellipse([cx - h * .45, base - h - h * .3, cx - 1, base - h + 1], outline=GOLD, width=2)
        d.ellipse([cx + 1, base - h - h * .3, cx + h * .45, base - h + 1], outline=GOLD, width=2)

    stars = [tree(34, 92), tree(78, 64)]
    snowman(124, 50); gift(162, 20)
    stars += [tree(W - 40, 84), tree(W - 120, 58)]
    snowman(W - 82, 44)
    return im, stars


def render(name, seconds, folder, seed=7):
    if name != 'winter':
        return 0
    random.seed(seed)
    os.makedirs(folder, exist_ok=True)
    base, stars = _static_layer()
    layers = [(.45, (.8, 1.4), (.5, .9), (130, 190)), (.37, (1.5, 2.5), (.9, 1.5), (190, 240)), (.18, (2.8, 4.2), (1.6, 2.4), (200, 245))]
    flakes = []
    for _ in range(190):
        u = random.random(); acc = 0
        for li, (p, r, v, a) in enumerate(layers):
            acc += p
            if u <= acc: break
        flakes.append([random.uniform(0, W), random.uniform(0, H), random.uniform(*r), random.uniform(*v), random.randint(*a), random.uniform(0, 6.28), li])
    n = int(seconds * FPS) + 1
    for k in range(n):
        t = k / FPS
        wind = math.sin(t / 7) * .5 + math.sin(t / 2.3) * .2
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im); ds = ImageDraw.Draw(sh)
        for f in flakes:
            f[1] += f[3]; f[0] += wind * (.5 + f[6] * .5) + math.sin(t * 1.4 + f[5]) * .35
            if f[0] < -4: f[0] += W + 8
            if f[0] > W + 4: f[0] -= W + 8
            if f[1] > H - _bank(f[0]) * .6:
                f[1] = -4; f[0] = random.uniform(0, W)
            x, y, r = f[0], f[1], f[2]
            ds.ellipse([x - r - .5, y - r + .5, x + r + .5, y + r + 1.5], fill=(11, 10, 10, 60))
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, f[4]))
        frame = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(1.2)), im)
        frame = Image.alpha_composite(frame, base)
        d2 = ImageDraw.Draw(frame)
        for i, (sx, sy, h) in enumerate(stars):
            tw = .55 + .45 * max(0, math.sin(t * 1.4 + i * 1.7)) ** 2
            r = h * .07
            pts = [(sx + math.cos(-math.pi / 2 + j * math.pi / 5) * (r if j % 2 == 0 else r * .42), sy - r * .4 + math.sin(-math.pi / 2 + j * math.pi / 5) * (r if j % 2 == 0 else r * .42)) for j in range(10)]
            d2.polygon(pts, fill=(232, 212, 160, int(255 * tw)))
        frame.save(os.path.join(folder, f'{k:05d}.png'), compress_level=1)
    return n


if __name__ == '__main__':
    import sys
    print(season_for(datetime.date.today()))
    render('winter', float(sys.argv[1]) if len(sys.argv) > 1 else 2, sys.argv[2] if len(sys.argv) > 2 else '/tmp/snowtest')
