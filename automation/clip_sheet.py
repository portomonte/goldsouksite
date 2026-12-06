#!/usr/bin/env python3
"""One frame from every clip in clips.json, labelled pool:id, tiled into public/social/test/clips-sheet.jpg for review."""
import json, os, subprocess, urllib.request
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
lib = json.load(open(os.path.join(ROOT, 'automation', 'clips.json')))
tiles = []
for pool, cs in lib.items():
    for c in cs:
        f = f'/tmp/c{c["id"]}.mp4'
        try:
            open(f, 'wb').write(urllib.request.urlopen(urllib.request.Request(c['url'], headers={'User-Agent': 'GoldSouk'}), timeout=90).read())
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '2', '-i', f, '-frames:v', '1', '-vf', 'scale=320:-1', f'/tmp/c{c["id"]}.jpg'], check=True)
            tiles.append((f'{pool}:{c["id"]}', Image.open(f'/tmp/c{c["id"]}.jpg')))
        except Exception as e:
            print('skip', c['id'], e)
cols = 6; W, H = 320, 200; rows = (len(tiles) + cols - 1) // cols
sheet = Image.new('RGB', (cols * W, rows * (H + 20)), 'white'); d = ImageDraw.Draw(sheet)
for i, (lab, im) in enumerate(tiles):
    x, y = (i % cols) * W, (i // cols) * (H + 20); im.thumbnail((W, H)); sheet.paste(im, (x, y + 20)); d.text((x + 4, y + 4), lab, fill='black')
os.makedirs(os.path.join(ROOT, 'public', 'social', 'test'), exist_ok=True)
sheet.save(os.path.join(ROOT, 'public', 'social', 'test', 'clips-sheet.jpg'), quality=82)
