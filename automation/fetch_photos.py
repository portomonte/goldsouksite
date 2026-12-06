#!/usr/bin/env python3
"""Download picked Pixabay photos (ids in photo_picks.json) to public/images/px-<id>.jpg, max 1800px wide, progressive JPEG."""
import json, os, io, urllib.request
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
idx = json.load(open(os.path.join(ROOT, 'public', 'photos-cat', 'index.json')))
for pid in json.load(open(os.path.join(ROOT, 'automation', 'photo_picks.json'))):
    dst = os.path.join(ROOT, 'public', 'images', f'px-{pid}.jpg')
    if os.path.exists(dst): continue
    data = urllib.request.urlopen(urllib.request.Request(idx[pid]['url'], headers={'User-Agent': 'Mozilla/5.0 GoldSouk'}), timeout=60).read()
    im = Image.open(io.BytesIO(data)).convert('RGB'); im.thumbnail((1800, 1800))
    im.save(dst, 'JPEG', quality=78, optimize=True, progressive=True); print(pid, im.size, os.path.getsize(dst))
