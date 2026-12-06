#!/usr/bin/env python3
"""Mobile Lighthouse runs (3 each, median) -> public/speed/results.json"""
import json, os, subprocess, statistics, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.join(ROOT, 'public', 'speed'); os.makedirs(out, exist_ok=True)
res = {'taken_utc': datetime.datetime.utcnow().isoformat(timespec='minutes'), 'tool': 'Lighthouse (mobile emulation, simulated slow 4G), GitHub Actions runner, median of 3', 'sites': {}}
ONLY = os.environ.get('ONLY', '')
prev = os.path.join(out, 'results.json')
if ONLY and os.path.exists(prev):
    old = json.load(open(prev)); res['sites'] = old.get('sites', {})
for url in [u for u in json.load(open(os.path.join(ROOT, 'automation', 'speed_sites.json'))) if ONLY in u]:
    runs = []
    for i in range(3):
        try:
            subprocess.run(['npx', '-y', 'lighthouse@12', url, '--quiet', '--output=json', '--output-path=/tmp/lh.json', '--only-categories=performance,seo,accessibility,best-practices', '--chrome-flags=--headless=new --no-sandbox'], timeout=180, check=True)
            j = json.load(open('/tmp/lh.json')); a = j['audits']; c = j['categories']
            runs.append({'perf': round(c['performance']['score'] * 100), 'seo': round(c['seo']['score'] * 100), 'a11y': round(c['accessibility']['score'] * 100), 'bp': round(c['best-practices']['score'] * 100),
                         'fcp': a['first-contentful-paint']['numericValue'] / 1000, 'lcp': a['largest-contentful-paint']['numericValue'] / 1000,
                         'tbt': a['total-blocking-time']['numericValue'], 'cls': a['cumulative-layout-shift']['numericValue'], 'si': a['speed-index']['numericValue'] / 1000,
                         'bytes': a['total-byte-weight']['numericValue']})
        except Exception as e: print(url, e)
    if runs:
        res['sites'][url] = {k: round(statistics.median(r[k] for r in runs), 3) for k in runs[0]}
        if url.startswith('https://goldsouk'):
            res['goldsouk_audits'] = [(k, v['title'], v.get('displayValue')) for k, v in a.items() if v.get('score') is not None and v['score'] < 0.9 and v.get('scoreDisplayMode') in ('numeric', 'binary', 'metricSavings')]
            det = lambda k: [{kk: (str(vv)[:300]) for kk, vv in it.items()} for it in (a.get(k, {}).get('details', {}) or {}).get('items', [])[:8]]
            res['goldsouk_details'] = {k: det(k) for k in ('layout-shifts', 'errors-in-console', 'largest-contentful-paint-element', 'render-blocking-insight', 'render-blocking-resources', 'network-dependency-tree-insight')}
    print(url, res['sites'].get(url))
json.dump(res, open(os.path.join(out, 'results.json'), 'w'), indent=1)
