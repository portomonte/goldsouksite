#!/usr/bin/env python3
"""Builds vertical shorts from job files in automation/jobs/*.json.
Job: {"out": "public/social/2026-12-07/1300.mp4", "query": "gold bars",
      "hook": "Is your gold really 22 karat?", "lines": ["916 means 91.6% gold", "..."]}
Footage: Pixabay videos (Pixabay Content Licence, no attribution needed).
Music: Kevin MacLeod, incompetech.com, CC BY 4.0 (credit written to <out>.json)."""
import json, os, glob, random, subprocess, re, datetime, urllib.request, urllib.parse, textwrap, tempfile, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, 'automation', 'assets')
FONT = os.path.join(A, 'Marcellus-Regular.ttf')
KEY = os.environ.get('PIXABAY_API_KEY', '')
# Calm, premium-sounding piano and strings only (no lift music, no funk); unknown names are skipped
TRACKS = ['Clean Soul', 'Dreamer', 'Inspired', 'Deliberate Thought', 'Gymnopedie No 1', 'Fireflies and Stardust', 'Night in Venice', 'Healing']
UA = {'User-Agent': 'GoldSouk video builder (info@goldsouk.com)'}

def get(url, path=None):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=90) as r:
        data = r.read()
    if path:
        open(path, 'wb').write(data)
    return data

def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        print(p.stderr[-3000:]); raise SystemExit('ffmpeg failed')

BAD = {'beer','drink','wine','juice','honey','oil','liquid','bitcoin','crypto','cryptocurrency','christmas','cartoon','animation','3d','render'}
def clips(query, n, tmp, anyof=None):
    anyof = [a.lower() for a in (anyof or query.split())]
    hits = []
    for qq, page in [(query, 1), (query, 2), ('gold bullion', 1), ('gold ingot', 1), ('gold jewellery', 1), ('gold bar', 1)]:
        q = urllib.parse.urlencode({'key': KEY, 'q': qq, 'per_page': 100, 'page': page, 'safesearch': 'true', 'order': 'popular', 'video_type': 'film'})
        try: hits += json.loads(get('https://pixabay.com/api/videos/?' + q)).get('hits', [])
        except Exception as e: print('search', e)
    def ok(h):
        tags = {t.strip().lower() for t in h.get('tags', '').split(',')}
        words = set(' '.join(tags).split())
        return h.get('type', 'film') == 'film' and h.get('duration', 0) >= 5 and 'gold' in words and any(a in words for a in anyof) and not (words & BAD)
    seen = set(); hits = [h for h in hits if ok(h) and not (h['id'] in seen or seen.add(h['id']))]
    print(query, 'usable clips', len(hits), [h.get('tags') for h in hits[:8]])
    random.shuffle(hits)
    out = []
    for h in hits:
        v = h['videos'].get('medium') or h['videos'].get('small')
        if not v or not v.get('url'): continue
        f = os.path.join(tmp, f'c{len(out)}.mp4')
        try: get(v['url'], f)
        except Exception as e: print('skip', e); continue
        out.append((f, h.get('duration', 6)))
        if len(out) >= n: break
    return out

def music(tmp):
    for t in random.sample(TRACKS, len(TRACKS)):
        url = 'https://incompetech.com/music/royalty-free/mp3-royaltyfree/' + urllib.parse.quote(t) + '.mp3'
        f = os.path.join(tmp, 'm.mp3')
        try:
            get(url, f)
            if os.path.getsize(f) > 100000:
                return f, f'Music: "{t}" by Kevin MacLeod (incompetech.com), CC BY 4.0'
        except Exception as e:
            print('music skip', t, e)
    return os.path.join(A, 'music.wav'), ''

def textfile(tmp, name, s, width):
    p = os.path.join(tmp, name)
    open(p, 'w').write('\n'.join(textwrap.wrap(s, width)))
    return p

def build(job):
    out = os.path.join(ROOT, job['out'])
    if os.path.exists(out): return
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if job.get('style', 'premium') == 'premium':
        # Brand standard from 7 December 2026: one matched photo, ivory panel, readable type, music (premium_video.py)
        import premium_video
        tmp = tempfile.mkdtemp(); m, credit = music(tmp)
        T, photo = premium_video.build(job, m)
        json.dump({'music_credit': credit, 'photo': photo, 'style': 'premium', 'seconds': T}, open(out[:-4] + '.json', 'w'))
        print('built premium', out, T, photo); return
    tmp = tempfile.mkdtemp()
    lines = job.get('lines', [])
    # Each caption stays on screen long enough to read: about 2.2 words a second plus a beat, never under 3 s
    rd = lambda s: round(max(3.0, 1.4 + len(s.split()) / 2.2), 2)
    END, CUT = 2.6, 2.4
    durs = [rd(job['hook'])] + [rd(l) for l in lines]
    body = sum(durs)
    total = body + END
    n = max(3, int(body / CUT + 0.999))
    lib = json.load(open(os.path.join(ROOT, 'automation', 'clips.json')))
    pool = [c for p in job.get('pools', ['gold']) for c in lib.get(p, [])]
    random.shuffle(pool); seen = set(); cs = []; used_ids = []
    for c in pool:
        if c['id'] in seen: continue
        seen.add(c['id']); f = os.path.join(tmp, f"c{c['id']}.mp4")
        try: get(c['url'], f); cs.append((f, c['dur'])); used_ids.append(c['id'])
        except Exception as e: print('clip', c['id'], e)
        if len(cs) >= n: break
    if not cs: raise SystemExit('no footage')
    while len(cs) < n: cs += cs
    cs = cs[:n]
    inputs, f = [], []
    for i, (c, d) in enumerate(cs):
        start = max(0, min(1.0, d - CUT - 0.2))
        inputs += ['-ss', str(start), '-t', str(CUT), '-i', c]
        f.append(f'[{i}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1,format=yuv420p,trim=duration={CUT},setpts=PTS-STARTPTS[v{i}]')
    f.append(''.join(f'[v{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0,trim=duration={body}[body]')
    e = n
    inputs += ['-loop', '1', '-framerate', '30', '-t', str(END), '-i', os.path.join(A, 'endcard.png')]
    f.append(f'[{e}:v]scale=1080:1920,format=yuv420p,setsar=1[end]')
    m, credit = music(tmp)
    inputs += ['-stream_loop', '-1', '-i', m]
    # captions: hook then each line, on a translucent noir band
    draw, t = [], 0.0
    items = [(job['hook'], durs[0], 78, 18)] + [(l, durs[i + 1], 66, 20) for i, l in enumerate(lines)]
    for k, (s, dur, size, wrap) in enumerate(items):
        # no box: each line centred, white Marcellus with a soft shadow over a noir gradient, fading in and out
        fi = f"if(lt(t-{t:.2f},0.35),(t-{t:.2f})/0.35,if(gt(t,{t+dur-0.35:.2f}),({t+dur:.2f}-t)/0.35,1))"
        ls_ = textwrap.wrap(s, wrap); lh = int(size * 1.28); y0 = int(1920 * 0.72 - lh * len(ls_) / 2)
        for j, ln in enumerate(ls_):
            tf = os.path.join(tmp, f't{k}_{j}.txt'); open(tf, 'w').write(ln)
            draw.append(f"drawtext=fontfile={FONT}:textfile={tf}:expansion=none:fontsize={size}:fontcolor=white:shadowcolor=0x0B0A0A@0.6:shadowx=0:shadowy=3:x=(w-text_w)/2:y={y0 + j * lh}:alpha='{fi}':enable='between(t,{t:.2f},{t+dur:.2f})'")
        t += dur
    from PIL import Image as _I, ImageDraw as _D
    gpath = os.path.join(tmp, 'grad.png'); gi = _I.new('RGBA', (1080, 1920), (0, 0, 0, 0)); gd = _D.Draw(gi)
    for yy in range(820, 1920):
        k = min(1, (yy - 820) / 700); gd.line([(0, yy), (1080, yy)], fill=(11, 10, 10, int(205 * k ** 1.2)))
    gi.save(gpath)
    inputs += ['-loop', '1', '-framerate', '30', '-t', str(body), '-i', gpath]
    gidx = len([a for a in inputs if a == '-i']) - 1
    f.append(f'[{gidx}:v]format=rgba[grad]')
    f.append('[body][grad]overlay=0:0:shortest=1[bodyg]')
    f.append('[bodyg]' + ','.join(draw) + '[txt]')
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import season_overlay
    m_d = re.search(r'(\d{4}-\d{2}-\d{2})', job['out'])
    day = datetime.date.fromisoformat(m_d.group(1)) if m_d else datetime.date.today()
    season = job.get('season', season_overlay.season_for(day))
    sdir = os.path.join(tmp, 'season')
    if season and season_overlay.render(season, total, sdir):
        inputs += ['-framerate', '30', '-i', os.path.join(sdir, '%05d.png')]
        f.append('[txt][end]concat=n=2:v=1:a=0[vb]')
        sidx = len([a for a in inputs if a == '-i']) - 1
        f.append(f'[{sidx}:v]scale=1080:1920,format=rgba[sn]')
        f.append('[vb][sn]overlay=0:0:shortest=1:format=auto,format=yuv420p[v]')
        print('season overlay', season)
    else:
        f.append('[txt][end]concat=n=2:v=1:a=0[v]')
    f.append(f'[{e+1}:a]atrim=duration={total},afade=t=in:d=0.5,afade=t=out:st={total-1.5}:d=1.5,volume=0.65[a]')
    run(['ffmpeg', '-y', '-loglevel', 'error'] + inputs + ['-filter_complex', ';'.join(f), '-map', '[v]', '-map', '[a]',
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-c:a', 'aac', '-b:a', '160k', '-t', str(total), '-movflags', '+faststart', out])
    json.dump({'music_credit': credit, 'footage': 'Pixabay (Pixabay Content Licence)', 'seconds': total, 'clips': used_ids}, open(out[:-4] + '.json', 'w'))
    print('built', job['out'], total, credit)

if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    for j in sorted(glob.glob(os.path.join(ROOT, 'automation', 'jobs', '*.json'))):
        jb = json.load(open(j))
        if jb.get('style') == 'stock' and not KEY: print('skip (no PIXABAY_API_KEY)', j); continue
        build(jb)
    # Cloudflare serves files up to 25 MiB: re-encode anything larger so deploys never fail
    for f in glob.glob(os.path.join(ROOT, 'public', 'social', '**', '*.mp4'), recursive=True):
        if os.path.getsize(f) > 20 * 1024 * 1024:
            t = f + '.tmp.mp4'
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '28', '-maxrate', '4M', '-bufsize', '8M', '-c:a', 'copy', '-movflags', '+faststart', t], check=True)
            os.replace(t, f); print('shrunk', f, os.path.getsize(f))
