#!/usr/bin/env python3
"""Contact sheets of Pixabay film clips for curation: public/social/catalogue/<query>.jpg (id under each thumb)."""
import json, os, urllib.request, urllib.parse, io
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY = os.environ['PIXABAY_API_KEY']
Q = json.load(open(os.path.join(ROOT, 'automation', 'catalogue_queries.json')))
out = os.path.join(ROOT, 'public', 'social', 'catalogue'); os.makedirs(out, exist_ok=True)
font = ImageFont.load_default()
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'GoldSouk'}), timeout=60).read()
index = {}
for q in Q:
    hits = json.loads(get('https://pixabay.com/api/videos/?' + urllib.parse.urlencode({'key': KEY, 'q': q, 'per_page': 60, 'video_type': 'film', 'safesearch': 'true'}))).get('hits', [])
    W, H, cols = 240, 135, 6
    rows = (len(hits) + cols - 1) // cols or 1
    sheet = Image.new('RGB', (W * cols, (H + 18) * rows), 'white'); d = ImageDraw.Draw(sheet)
    for i, h in enumerate(hits):
        v = h['videos'].get('medium') or h['videos'].get('small')
        index[str(h['id'])] = {'url': v['url'], 'w': v['width'], 'h': v['height'], 'dur': h['duration'], 'tags': h['tags'], 'page': h['pageURL']}
        try:
            im = Image.open(io.BytesIO(get(v['thumbnail']))).convert('RGB'); im.thumbnail((W, H))
            sheet.paste(im, ((i % cols) * W, (i // cols) * (H + 18)))
        except Exception as e: print('thumb', e)
        d.text(((i % cols) * W + 4, (i // cols) * (H + 18) + H + 2), f"{h['id']} {h['duration']}s", fill='black', font=font)
    sheet.save(os.path.join(out, q.replace(' ', '-') + '.jpg'), quality=80)
    print(q, len(hits))
json.dump(index, open(os.path.join(out, 'index.json'), 'w'))
