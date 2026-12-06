#!/usr/bin/env python3
"""Search Wikimedia Commons for each query in automation/commons_queries.json and save up to 8
free-licence candidates per key as a contact sheet (automation/cands/<key>.jpg) plus metadata
(automation/cands/<key>.json), so an editor can pick photos that match the words."""
import json, os, io, urllib.request, urllib.parse
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = json.load(open(os.path.join(ROOT, 'automation', 'commons_queries.json')))
out = os.path.join(ROOT, 'automation', 'cands'); os.makedirs(out, exist_ok=True)
UA = {'User-Agent': 'GoldSoukBot/1.0 (https://goldsouk.com; info@goldsouk.com)'}
OK = ('CC BY', 'CC0', 'Public domain', 'PD')
for key, q in Q.items():
    url = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode({'action': 'query', 'generator': 'search', 'gsrsearch': q + ' filetype:bitmap', 'gsrnamespace': 6, 'gsrlimit': 20, 'prop': 'imageinfo', 'iiprop': 'url|extmetadata|size', 'iiurlwidth': 960, 'iiextmetadatafilter': 'LicenseShortName|Artist|ImageDescription', 'format': 'json'})
    try:
        d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))
    except Exception as e:
        print('fail', key, e); continue
    pages = sorted(d.get('query', {}).get('pages', {}).values(), key=lambda p: p.get('index', 99))
    keep = []
    for p in pages:
        ii = p['imageinfo'][0]; m = ii.get('extmetadata', {})
        lic = m.get('LicenseShortName', {}).get('value', '')
        if not lic.startswith(OK) or ii['width'] < 900: continue
        keep.append({'title': p['title'], 'thumb': ii['thumburl'], 'lic': lic, 'artist': urllib.parse.unquote(__import__('re').sub('<[^>]+>', '', m.get('Artist', {}).get('value', ''))).strip(), 'desc': __import__('re').sub('<[^>]+>', '', m.get('ImageDescription', {}).get('value', ''))[:200].strip(), 'page': ii['descriptionurl'], 'w': ii['width'], 'h': ii['height']})
        if len(keep) == 8: break
    sheet = Image.new('RGB', (4 * 330, 2 * 250), 'white'); dr = ImageDraw.Draw(sheet)
    for i, k in enumerate(keep):
        try:
            im = Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(k['thumb'], headers=UA), timeout=60).read())).convert('RGB')
            im.thumbnail((320, 220)); sheet.paste(im, ((i % 4) * 330, (i // 4) * 250))
            dr.rectangle([(i % 4) * 330, (i // 4) * 250 + 222, (i % 4) * 330 + 30, (i // 4) * 250 + 246], fill='black'); dr.text(((i % 4) * 330 + 8, (i // 4) * 250 + 226), str(i), fill='white')
        except Exception as e:
            print('thumb fail', key, i, e)
    sheet.save(os.path.join(out, key + '.jpg'), quality=80)
    json.dump(keep, open(os.path.join(out, key + '.json'), 'w'), ensure_ascii=False, indent=0)
    print(key, len(keep))
