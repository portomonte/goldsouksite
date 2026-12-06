#!/usr/bin/env python3
"""Photo curation: brightness of current site photos + contact sheets of light-background Pixabay photos.
Writes public/photos-cat/*.jpg and index.json."""
import json, os, re, io, urllib.request, urllib.parse
from PIL import Image, ImageDraw, ImageFont, ImageStat
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY = os.environ['PIXABAY_API_KEY']
out = os.path.join(ROOT, 'public', 'photos-cat'); os.makedirs(out, exist_ok=True)
font = ImageFont.load_default()
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 GoldSouk'}), timeout=60).read()
def lum(im): return round(ImageStat.Stat(im.convert('L')).mean[0])
def sheet(items, name, W=300, H=200, cols=5):
    rows = (len(items) + cols - 1) // cols or 1
    s = Image.new('RGB', (W * cols, (H + 16) * rows), 'white'); d = ImageDraw.Draw(s)
    for i, (label, im) in enumerate(items):
        im = im.copy(); im.thumbnail((W, H)); s.paste(im, ((i % cols) * W, (i // cols) * (H + 16)))
        d.text(((i % cols) * W + 3, (i // cols) * (H + 16) + H + 2), label, fill='black', font=font)
    s.save(os.path.join(out, name + '.jpg'), quality=80)
index = json.load(open(os.path.join(out, 'index.json'))) if os.path.exists(os.path.join(out, 'index.json')) else {}
html = open(os.path.join(ROOT, 'public', 'index.html')).read()
cur = []
for u in sorted(set(re.findall(r"https://images\.pexels\.com/photos/\d+/[^\"' )`]+", html))):
    try:
        im = Image.open(io.BytesIO(get(u))).convert('RGB'); cur.append((f"{re.search(r'photos/(\d+)', u).group(1)} L{lum(im)}", im))
    except Exception as e: print('cur', u, e)
for f in sorted(os.listdir(os.path.join(ROOT, 'public', 'images'))):
    im = Image.open(os.path.join(ROOT, 'public', 'images', f)).convert('RGB'); cur.append((f"{f} L{lum(im)}", im))
sheet(cur, 'current')
for q in json.load(open(os.path.join(ROOT, 'automation', 'photo_queries.json'))):
    hits = json.loads(get('https://pixabay.com/api/?' + urllib.parse.urlencode({'key': KEY, 'q': q, 'per_page': 40, 'image_type': 'photo', 'safesearch': 'true', 'min_width': 1600})))['hits']
    items = []
    for h in hits:
        try:
            im = Image.open(io.BytesIO(get(h['webformatURL']))).convert('RGB'); L = lum(im)
            index[str(h['id'])] = {'url': h['largeImageURL'], 'w': h['imageWidth'], 'h': h['imageHeight'], 'page': h['pageURL'], 'L': L, 'tags': h['tags']}
            items.append((f"{h['id']} L{L}", im))
        except Exception as e: print('hit', e)
    sheet(items, q.replace(' ', '-')); print(q, len(items))
json.dump(index, open(os.path.join(out, 'index.json'), 'w'), indent=0)
