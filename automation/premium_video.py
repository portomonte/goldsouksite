#!/usr/bin/env python3
"""Gold Souk premium shorts (owner's standard from 7 December 2026).
One matched, sharp photo per video with a slow push-in on the top 60% of the frame, and an ivory panel below
with Marcellus headlines and Jost notes in the brand colours. Every line stays up long enough to read.
Calm music under every video. No stock clips, no seasonal overlays, no dark caption boxes.

Job fields used: out, hook, lines, and optionally photo (a file in public/images), kicker, end, note."""
import os, re, json, subprocess, tempfile, textwrap
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, 'automation', 'assets')
IMG = os.path.join(ROOT, 'public', 'images')
W, H, PANEL = 1080, 1920, 1150
NOIR, IVORY, GOLD, GOLD_T, MUTE = '#0B0A0A', '#FFFFFF', '#B89A62', '#86693A', '#67625C'
MAR = os.path.join(A, 'Marcellus-Regular.ttf')
JOST = os.path.join(A, 'Jost-300.ttf')
JOST4 = os.path.join(A, 'Jost-400.ttf')

# Photos that are sharp at 1080 px wide, matched to the subject of the words (never a random clip)
PHOTOS = [
    (r'worth|price|\brate\b|cost|a gram|an ounce|spot', 'kilo-bars-1600.webp'),
    (r'hallmark|stamp|916|999|875|750|purity|karat|carat|assay|xrf', 'px-2048277-1600.webp'),
    (r'bangle|bridal|wedding|necklace|jewel|ring|chain|making charge', 'px-1808235-1600.webp'),
    (r'coin|sovereign|krugerrand|maple|britannia', 'px-8218390-1600.webp'),
    (r'silver', 'pexels-8442431-1600.webp'),
    (r'platinum', 'pexels-265906-1600.webp'),
    (r'diamond', 'px-4073751-1600.webp'),
    (r'mine|mining|ore', 'cm/mine-1-1400.webp'),
    (r'ancient|varna|bc\b|pharaoh|tutankhamun', 'cm/hist-1-1400.webp'),
    (r'souk|deira|dubai|bazaar|market|shop', 'dubai-souk-1600.webp'),
    (r'bar|kilo|kg|ounce|price|rate|gram|aed|\$|spot|£|€', 'kilo-bars-1600.webp'),
]
DEFAULT_PHOTO = 'kilo-bars-1600.webp'

def pick_photo(job):
    if job.get('photo'): return job['photo']
    # the hook decides first (it says what the post is about); then the whole text
    for text in (job.get('hook', '').lower(), ' '.join([job.get('hook', '')] + job.get('lines', [])).lower()):
        for rx, f in PHOTOS:
            if re.search(rx, text) and os.path.exists(os.path.join(IMG, f)): return f
    return DEFAULT_PHOTO

def font(path, size): return ImageFont.truetype(path, size)

def wrap(draw, text, f, width):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=f) <= width: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

NUM = re.compile(r'^((?:AED|US\$|\$|£|€|SAR|INR|₹)?\s?[\d][\d,.]*\s?(?:kg|g|oz|%|karat|K|tonnes|times)?)\s*[:,]?\s+(.+)$')

CUR = re.compile(r'((?:AED|US\$|\$|£|€|SAR|INR|₹)\s?[\d][\d,.]*)')

def split_big(line):
    c = CUR.search(line)
    if c: return c.group(1).strip(), line  # a money figure is the headline; the full sentence sits under it
    m = NUM.match(line)
    if m and len(m.group(1)) <= 12: return m.group(1).strip(), m.group(2).strip()
    return None, line

def wordmark(height):
    wm = Image.open(os.path.join(A, 'wordmark-black.png')).convert('RGBA')
    return wm.resize((round(wm.width * height / wm.height), height), Image.LANCZOS)

def panel(scene, note=None):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, PANEL, W, H], fill=IVORY)
    blocks = []  # (kind, lines, font, colour, gap)
    if scene.get('k'): blocks.append(('k', [scene['k'].upper()], font(JOST4, 26), GOLD_T, 22))
    if scene.get('big'):
        size = 150
        while size > 70 and d.textlength(scene['big'], font=font(MAR, size)) > W - 160: size -= 6
        blocks.append(('big', [scene['big']], font(MAR, size), NOIR, 24))
    if scene.get('t'):
        size = 52 if scene.get('big') else 62
        f = font(MAR, size); ls = wrap(d, scene['t'], f, W - 180)
        while len(ls) > 3 and size > 40: size -= 4; f = font(MAR, size); ls = wrap(d, scene['t'], f, W - 180)
        blocks.append(('t', ls, f, NOIR, 22))
    if scene.get('s'):
        f = font(JOST, 34); blocks.append(('s', wrap(d, scene['s'], f, W - 200)[:3], f, MUTE, 0))
    def lh(f): a, b = f.getmetrics(); return a + b
    total = 2 + 34 + sum(len(ls) * lh(f) * (1.08 if k != 'k' else 1) + g for k, ls, f, c, g in blocks)
    y = PANEL + (H - PANEL - 110 - total) / 2
    d.rectangle([W / 2 - 45, y, W / 2 + 45, y + 2], fill=GOLD); y += 36
    for k, ls, f, c, g in blocks:
        for ln in ls:
            if k == 'k':  # letter-spaced label
                sp = 8; tw = sum(d.textlength(ch, font=f) for ch in ln) + sp * (len(ln) - 1); x = (W - tw) / 2
                for ch in ln: d.text((x, y), ch, font=f, fill=c); x += d.textlength(ch, font=f) + sp
            else:
                d.text(((W - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=c)
            y += lh(f) * (1.08 if k != 'k' else 1)
        y += g
    wm = wordmark(40); im.alpha_composite(wm, ((W - wm.width) // 2, H - 56 - wm.height))
    if note:
        f = font(JOST4, 22); tw = d.textlength(note, font=f)
        d.text((W - 30 - tw + 1, PANEL - 44 + 1), note, font=f, fill=(0, 0, 0, 160)); d.text((W - 30 - tw, PANEL - 44), note, font=f, fill=IVORY)
    return im

def endcard(t, s):
    im = Image.new('RGBA', (W, H), IVORY); d = ImageDraw.Draw(im)
    wm = wordmark(78); y = 760; im.alpha_composite(wm, ((W - wm.width) // 2, y)); y += wm.height + 50
    d.rectangle([W / 2 - 45, y, W / 2 + 45, y + 2], fill=GOLD); y += 60
    f = font(MAR, 54)
    for ln in wrap(d, t, f, W - 200): d.text(((W - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=NOIR); y += 66
    f = font(JOST, 34); y += 16
    d.text(((W - d.textlength(s, font=f)) / 2, y), s, font=f, fill=MUTE)
    return im

def scenes_for(job):
    ph = pick_photo(job)
    kick = job.get('kicker') or {'kilo-bars-1600.webp': 'Gold price today', 'px-2048277-1600.webp': 'Buy smart'}.get(ph, 'Gold Souk guide')
    sc = [{'k': kick, 't': job['hook']}]
    for ln in job.get('lines', []):
        big, rest = split_big(ln)
        sc.append({'big': big, 't': rest} if big else {'t': ln})
    return sc

def secs(sc):
    words = len(' '.join(str(v) for v in sc.values()).split())
    return round(max(3.4, 1.4 + words / 2.4), 2)

def build(job, music_path):
    out = os.path.join(ROOT, job['out']); os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = tempfile.mkdtemp(); photo = pick_photo(job)
    sc = scenes_for(job); durs = [secs(s) for s in sc]; END = 3.2
    for i, s in enumerate(sc): panel(s, job.get('note')).save(os.path.join(tmp, f'o{i}.png'))
    endcard(job.get('end', 'Check the price before you pay'), 'goldsouk.com').save(os.path.join(tmp, f'o{len(sc)}.png'))
    durs.append(END); T = round(sum(durs), 2)
    bg = os.path.join(tmp, 'bg.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', os.path.join(IMG, photo), '-t', str(T), '-vf',
        f"scale=2160:2300:force_original_aspect_ratio=increase:flags=lanczos,crop=2160:2300,zoompan=z='1+0.06*on/({T}*30)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1150:fps=30,pad=1080:1920:0:0:white,format=yuv420p", bg], check=True)
    args = ['-i', bg]; fc = '[0:v]null[v0]'; t0 = 0
    for i, dur in enumerate(durs):
        st, en = t0, t0 + dur; t0 = en; last = i == len(durs) - 1
        args += ['-loop', '1', '-t', str(T), '-i', os.path.join(tmp, f'o{i}.png')]
        fade = f'fade=t=in:st={st}:d=0.5:alpha=1' + ('' if last else f',fade=t=out:st={en - 0.4}:d=0.4:alpha=1')
        fc += f";[{i + 1}:v]format=rgba,{fade}[f{i}];[v{i}][f{i}]overlay=0:0:enable='between(t,{st},{T if last else en})'[v{i + 1}]"
    n = len(durs)
    args += ['-stream_loop', '-1', '-i', music_path]
    fc += f";[{n + 1}:a]volume=0.6,afade=t=in:d=1,afade=t=out:st={T - 1.5}:d=1.5[a]"
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + args + ['-filter_complex', fc, '-map', f'[v{n}]', '-map', '[a]', '-t', str(T),
        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out], check=True)
    return T, photo
