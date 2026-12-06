#!/usr/bin/env python3
"""Daily price record: appends today's (Dubai date) spot prices to public/data/prices.json. Safe to re-run: one row per date."""
import json, os, urllib.request, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'public', 'data', 'prices.json')
get = lambda u: json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'GoldSouk'}), timeout=30).read())
rows = json.load(open(P)) if os.path.exists(P) else []
today = (datetime.datetime.utcnow() + datetime.timedelta(hours=4)).date().isoformat()
m = {s: get(f'https://api.gold-api.com/price/{s}') for s in ('XAU', 'XAG', 'XPT', 'XPD')}
fx = get('https://api.frankfurter.app/latest?from=USD&to=EUR,GBP,INR,PHP')
row = {'date': today, 'taken_utc': datetime.datetime.utcnow().isoformat(timespec='minutes'), 'xau': m['XAU']['price'], 'xag': m['XAG']['price'], 'xpt': m['XPT']['price'], 'xpd': m['XPD']['price'],
       'eur': fx['rates']['EUR'], 'gbp': fx['rates']['GBP'], 'inr': fx['rates']['INR'], 'php': fx['rates']['PHP'], 'fx_date': fx['date'], 'source': 'gold-api.com; ECB via Frankfurter'}
rows = [r for r in rows if r['date'] != today] + [row]
rows.sort(key=lambda r: r['date'])
os.makedirs(os.path.dirname(P), exist_ok=True); json.dump(rows, open(P, 'w'), indent=0)
print(row)
