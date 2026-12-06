#!/usr/bin/env python3
"""Download free-licence Wikimedia Commons photos listed in automation/commons_picks.json
to public/images/cm/<city>-<n>.jpg (max 1400px) and write public/images/cm/credits.json."""
import json, os, io, re, urllib.request
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
picks = json.load(open(os.path.join(ROOT, 'automation', 'commons_picks.json')))
out = os.path.join(ROOT, 'public', 'images', 'cm'); os.makedirs(out, exist_ok=True)
credits = {}
UA = {'User-Agent': 'GoldSoukBot/1.0 (https://goldsouk.com; info@goldsouk.com)'}
for city, items in picks.items():
    for n, it in enumerate(items, 1):
        name = f'{city}-{n}'; dst = os.path.join(out, name + '.jpg')
        u = re.sub(r'/\d+px-', '/1280px-', it['thumb'])
        if not os.path.exists(dst):
            try:
                data = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
            except Exception as e:
                print('retry original size', name, e); data = urllib.request.urlopen(urllib.request.Request(it['thumb'], headers=UA), timeout=60).read()
            im = Image.open(io.BytesIO(data)).convert('RGB'); im.thumbnail((1400, 1400))
            im.save(dst, 'JPEG', quality=80, optimize=True, progressive=True)
            im.thumbnail((800, 800)); im.save(os.path.join(out, name + '-800.webp'), 'WEBP', quality=76)
            print(name, im.size)
        credits[name] = {k: it[k] for k in ('title', 'artist', 'lic', 'page', 'desc')}
json.dump(credits, open(os.path.join(out, 'credits.json'), 'w'), ensure_ascii=False, indent=1)
