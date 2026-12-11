"""Site-wide rules applied to every generated page after the build (6 December 2026, owner's instructions).

1. One currency: US dollars by default, first in every list; a visitor's choice (localStorage gs-cur) follows
   them to every page. Dollars show as a plain "$", never "US$".
2. No assumption about where the visitor is: no UAE VAT tick boxes in the tools.
3. Price times are shown in the visitor's own time zone, not Dubai time.
4. Every guide opens on a photo that matches it.

Idempotent: running it twice changes nothing the second time. Called at the end of build_pages.main().
"""
import glob
import os
import re

PUB = os.path.join(os.path.dirname(__file__), '..', '..', 'public')

GUIDE_PHOTOS = {
    'karats': 'pexels-7314466', 'hallmarks': 'px-2048277', 'making-charges': 'px-3748395',
    'bars-and-coins': 'px-8218390', 'visitors': 'dubai-souk', 'silver': 'pexels-8442431',
    'platinum': 'px-3813522', 'diamonds': 'px-6768987', 'watches': 'px-1166518',
}
HERO_CSS = (".hero.ph{position:relative;background:#0b0a0a center/cover no-repeat;color:#fff;padding-block:clamp(72px,11vw,150px)}"
            ".hero.ph::before{content:'';position:absolute;inset:0;background:linear-gradient(rgba(11,10,10,.55),rgba(11,10,10,.72))}"
            ".hero.ph>*{position:relative}.hero.ph .lead{color:rgba(255,255,255,.88)}.hero.ph .k{color:#d8c49a}")
SYM = "currencyDisplay:['USD','EUR','GBP','JPY'].includes(c)?'symbol':'code',"
STRIP = ".replace(/^US\\$/,'$')"
REMEMBER = ("{let sc='USD';try{sc=localStorage.getItem('gs-cur')||'USD'}catch(e){}if(CUR.includes(sc))$('c').value=sc;"
            "$('c').addEventListener('change',()=>{try{localStorage.setItem('gs-cur',$('c').value)}catch(e){}})}")
POP = "$('c').innerHTML=CUR.map(c=>`<option>${c}</option>`).join('');"


def rules(path, s):
    rel = os.path.relpath(path, PUB).replace(os.sep, '/')
    # 1. currency order and memory
    s = s.replace("const CUR=['AED','USD',", "const CUR=['USD','AED',")
    if POP in s and REMEMBER not in s:
        s = s.replace(POP, POP + REMEMBER)
    # plain $ sign
    s = s.replace("currencyDisplay:'code',maximumFractionDigits:2}).format(v);", SYM + "maximumFractionDigits:2}).format(v)" + STRIP + ";")
    s = s.replace(SYM + "maximumFractionDigits:d}).format(v);", SYM + "maximumFractionDigits:d}).format(v)" + STRIP + ";")
    s = s.replace("?'symbol':'code'}).format(v);", "?'symbol':'code'}).format(v)" + STRIP + ";")
    s = s.replace(".replace(/^US\\$/,'US$')", STRIP)
    s = s.replace('US$', '$')
    # 2. no UAE VAT tick boxes
    if rel == 'fair-price-check.html':
        for o, n in [
            ('<label class="fine" style="display:flex;gap:8px;align-items:center"><input id="v" type="checkbox" checked value="1"> The quote includes 5% UAE VAT</label>',
             '<p class="fine">Enter the price before any sales tax (VAT or GST), as tax is charged on top and varies by country.</p>'),
            ("['w','k','c','p','v'].forEach(id=>{if(q.get(id))$(id).value=q.get(id)});", "['w','k','c','p'].forEach(id=>{if(q.get(id))$(id).value=q.get(id)});"),
            ("vat=$('v').checked,", ""), ("pre=vat?p/1.05:p,", "pre=p,"),
            ("${vat?row('Quote before 5% VAT',fmt(pre,c)):''}", ""), ("u.searchParams.set('v',vat?'1':'');", ""),
            ("['w','k','c','p','v'].forEach(id=>$(id).addEventListener('input',run));", "['w','k','c','p'].forEach(id=>$(id).addEventListener('input',run));"),
            ("making charge and VAT as separate lines", "making charge and any tax as separate lines"),
            ('placeholder="e.g. 7200"', 'placeholder="e.g. 2400"')]:
            s = s.replace(o, n)
    if rel == 'wedding-gold-budget.html':
        for o, n in [
            ('<label class="fine" style="display:flex;gap:8px;align-items:center"><input id="v" type="checkbox" checked> Add 5% UAE VAT</label>',
             '<p class="fine">Before any sales tax (VAT or GST), which varies by country.</p>'),
            ("vat=$('v').checked?(g+mk)*.05:0,", ""), ("fmt(g+mk+vat,c)", "fmt(g+mk,c)"),
            ("${vat?row('VAT at 5%',fmt(vat,c)):''}", ""), ("with making charge and UAE VAT.", "with making charge."),
            ("add the making charge and VAT, so", "add the making charge, so")]:
            s = s.replace(o, n)
    # 3. visitor's own time
    s = s.replace("timeZone:'Asia/Dubai'})} Dubai time", "timeZoneName:'short'})} your time")
    s = s.replace("timeZone:'Asia/Dubai'})} بتوقيت دبي", "timeZoneName:'short'})} بتوقيتك")
    s = s.replace("timeZone:'Asia/Dubai'})+' Dubai time.", "timeZoneName:'short'})+' your time.")
    # widget: dollars by default, ?cur= for another currency
    if rel == 'widget.html':
        s = s.replace('<div class="h">Dubai gold rate · AED a gram</div>', '<div class="h">Dubai gold rate · <span id="cc">$</span> a gram</div>')
        old = "const g=d.price/31.1035*3.6725;"
        if old in s:
            s = s.replace(old, "const P={USD:1,AED:3.6725,SAR:3.75,QAR:3.64,BHD:.376,OMR:.3845};let c=(new URLSearchParams(location.search).get('cur')||'USD').toUpperCase(),r=P[c];if(!r){try{const fx=await fetch('/api/fx?from=USD&to='+c).then(x=>x.json());r=fx.rates&&fx.rates[c]}catch(e){}}if(!r){c='USD';r=1}document.getElementById('cc').textContent=c==='USD'?'$':c;const g=d.price/31.1035*r;")
    # 4. guides: photo backdrop, currency-aware figures
    if rel.startswith(('guides/', 'ar/guides/')):
        key = rel.rsplit('/', 1)[1][:-5]
        img = GUIDE_PHOTOS.get(key)
        if img and 'hero g ph' not in s:
            s = s.replace('</style>', HERO_CSS + '</style>', 1)
            s = s.replace('<div class="hero g">', f'<div class="hero g ph" style="background-image:url(/images/{img}-1600.webp)">', 1)
            s = s.replace('images/dubai-souk-1600.webp" ', f'images/{img}-1600.webp" ', 1) if 'og:image' in s else s
        s = s.replace('<span class="fig">AED/g</span>', '<span class="fig"><span data-cur>$</span>/g</span>')
        if key == 'visitors' and 'data-aed' not in s:
            main = s.find('<main')
            head, body = s[:main], s[main:]
            body = body.replace('AED 250', 'AED 250<span data-aed="250"></span>').replace('AED 60,000', 'AED 60,000<span data-aed="60000"></span>')
            s = head.replace('less a fee of AED 3.60 per tax-free tag.</p>', 'less a fee of AED 3.60<span data-aed="3.60"></span> per tax-free tag.</p>') + body
        if ('data-cur' in s or 'data-aed' in s) and '/cur.js' not in s:
            s = s.replace('<script src="/season.js" defer></script>', '<script src="/cur.js" defer></script><script src="/season.js" defer></script>')
    # one currency: no separate dirham line on the Dubai rate page
    if rel in ('gold-rate-dubai.html', 'ar/gold-rate-dubai.html'):
        s = re.sub(r"\$\('conv'\)\.innerHTML=`<div class=\"row\"><span>[^`]*?3\.6725,'AED'\)[^`]*`", "$('conv').innerHTML=''", s)
    # 5. sources and outside links live in the footer, never in the page body
    if rel not in ('credits.html', 'dubai-gold-souk-map.html', 'embed.html', 'widget.html') and '<footer' in s:
        end = s.find('<footer')
        top, rest = s[:end], s[end:]
        found = []
        old = re.search(r'<div class="srcs".*?</div>', rest)
        if old:
            found += [(t, u) for u, t in re.findall(r'<a href="([^"]+)"[^>]*>([^<]*)</a>', old.group(0))]
            rest = rest.replace(old.group(0), '', 1)
        def unlink(m):
            url, text = m.group(1), m.group(2)
            if (text, url) not in found:
                found.append((text, url))
            return text
        top = re.sub(r'<a href="(https?://(?!goldsouk\.com)[^"]+)"[^>]*>([^<]*)</a>', unlink, top)
        top = re.sub(r'(<p class="fine src">)Sources: [^<]*?\. ', r'\1', top)
        art = '<a href="${a[5]}">Source: ${a[4]}</a>'
        if art in s:
            for t, u in re.findall(r"'([^'\]]+)','(https?://[^']+)'\]", s):
                if (t, u) not in found:
                    found.append((t, u))
            top, rest = top.replace(art, '<span class="fine">Source: ${a[4]}</span>'), rest.replace(art, '<span class="fine">Source: ${a[4]}</span>')
        # one quiet line in the footer; the full list lives on /credits
        if '<div class="srcs"' not in rest:
            lab = 'المصادر والصور' if rel.startswith('ar/') else 'Sources and photo credits'
            rest = rest.replace('</footer>', f'<div class="srcs" style="margin-top:14px;font-size:12px;opacity:.8"><a href="/credits" style="display:inline">{lab}</a></div></footer>', 1)
        s = top + rest
    # 6. daily reports: any dirham figure is shown in dollars at the fixed peg (exact), "Dubai time" becomes UTC+4
    if rel.startswith('report/') and rel != 'report/index.html':
        s = re.sub(r'AED ([\d,]+(?:\.\d+)?)', lambda m: '$' + format(float(m.group(1).replace(',', '')) / 3.6725, ',.2f'), s)
    # 7. the logo reads as a logo: a little larger in the header
    s = re.sub(r'(src="/wordmark.svg" alt="GOLD SOUK" width="300" height="44" style="height:)clamp\([^)]*\)', r'\1clamp(34px,4.4vw,58px)', s)
    # 8. one currency everywhere, also in comparisons and the Arabic visitors guide
    s = s.replace('in your currency, with the dirham figure alongside.', 'in your currency.')
    if rel == 'is-gold-cheaper-in-dubai.html':
        s = s.replace('<th class="num">Local</th><th class="num">$</th>', '<th class="num">Price</th>')
        s = s.replace("{const r=rates[c];return `<tr><td>${n}<br><span class=\"fine\" style=\"font-family:Jost,sans-serif\">${x}</span></td><td class=\"num\">${r?fmt(g*t*r,c):'–'}</td><td class=\"num\">${(g*t).toFixed(2)}</td></tr>`}",
                      "{let vc='USD';try{vc=localStorage.getItem('gs-cur')||'USD'}catch(e){}const vr=rates[vc];if(!vr)vc='USD';return `<tr><td>${n}<br><span class=\"fine\" style=\"font-family:Jost,sans-serif\">${x}</span></td><td class=\"num\">${fmt(g*t*(vr||1),vc)}</td></tr>`}")
        s = s.replace("'<tr><td colspan=\"3\">Live prices", "'<tr><td colspan=\"2\">Live prices")
    if rel == 'ar/guides/visitors.html' and 'data-aed' not in s:
        b = s.find('<body')
        body = s[b:].replace('3.60 درهم', '3.60 درهم<span data-aed="3.60"></span>').replace('250 درهمًا', '250 درهمًا<span data-aed="250"></span>').replace('60,000 درهم', '60,000 درهم<span data-aed="60000"></span>')
        s = s[:b] + body
        if '/cur.js' not in s:
            s = s.replace('<script src="/season.js" defer></script>', '<script src="/cur.js" defer></script><script src="/season.js" defer></script>')
    # 9. every value on the site is an indicative valuation, never a quote or an offer (owner's decision, 6 December 2026)
    if '<footer' in s and 'class="valnote"' not in s:
        if rel.startswith('ar/'):
            vn = 'جميع الأسعار والقيم على Gold Souk تقديرية، محسوبة من سعر السوق العالمي. ليست عرضًا للشراء أو البيع، وليست ملزمة، وليست نصيحة مالية، ولا يتحمل Gold Souk أي مسؤولية عن القرارات المبنية عليها. Gold Souk لا يبيع الذهب ولا يشتريه.'
        else:
            vn = 'All prices and values on Gold Souk are indicative valuations worked out from the international spot price. They are not binding, not a quote, and not an offer by Gold Souk to buy or sell. Gold prices are live and change all the time. Information only, not financial advice, and Gold Souk accepts no liability for decisions made on it. Gold Souk does not buy or sell gold.'
        s = s.replace('</footer>', f'<p class="valnote" style="margin-top:14px;font-size:12px;opacity:.75;max-width:760px;margin-left:auto;margin-right:auto;line-height:1.5">{vn}</p></footer>', 1)
    # 10. the hallmarks guide explains what an XRF test is (owner's request, 6 December 2026)
    if rel == 'guides/hallmarks.html' and 'id="xrf"' not in s:
        k = 'ask for an XRF test before paying.</li></ol></div>'
        s = s.replace(k, k + '<h2 id="xrf">What is an XRF test?</h2><p>XRF stands for X-ray fluorescence. A handheld or bench analyser aims a small X-ray beam at the metal, and each element in it gives back light at its own signature energy. In a few seconds the screen shows the make-up: for example 91.6% gold, with the rest silver and copper, which is 22 karat. Nothing is scratched, melted or marked.</p><p>Many souk jewellers and every assay office have one. Ask to watch the reading and compare it with the stamp and the invoice. Its limit: it reads only the surface, so heavy plating over another metal, or a hollow or filled piece, can give a misleading result. For a bar or a large purchase with doubts, an assay office can do a full test.</p>', 1)
    # 11. self-hosted brand fonts (faster, no third-party connection, less layout shift); Arabic pages keep their own fonts
    if 'family=Marcellus&family=Jost' in s:
        import re as _r
        s = _r.sub(r'<link[^>]*fonts\.googleapis\.com/css2\?family=Marcellus&family=Jost[^>]*>\s*', '', s)
        s = _r.sub(r'<link rel="preconnect" href="https://fonts\.(gstatic|googleapis)\.com"[^>]*>\s*', '', s)
        ff = ('<link rel="preload" href="/fonts/marcellus-400.woff2" as="font" type="font/woff2" crossorigin>'
              '<link rel="preload" href="/fonts/jost-300.woff2" as="font" type="font/woff2" crossorigin>'
              '<style>@font-face{font-family:Marcellus;src:url(/fonts/marcellus-400.woff2) format("woff2");font-weight:400;font-display:swap}'
              '@font-face{font-family:Jost;src:url(/fonts/jost-300.woff2) format("woff2");font-weight:300;font-display:swap}'
              '@font-face{font-family:Jost;src:url(/fonts/jost-400.woff2) format("woff2");font-weight:400;font-display:swap}'
              '@font-face{font-family:Jost;src:url(/fonts/jost-500.woff2) format("woff2");font-weight:500;font-display:swap}</style>')
        s = s.replace('</title>', '</title>' + ff, 1)
    # 12. every indexable page carries structured data naming Gold Souk as publisher (search and AI answers)
    if 'application/ld+json' not in s and 'noindex' not in s and '<link rel="canonical"' in s:
        import re as _r, json as _j
        cu = _r.search(r'<link rel="canonical" href="([^"]+)"', s).group(1)
        ti = _r.search(r'<title>(.*?)</title>', s, _r.S).group(1).split(' · ')[0]
        de = (_r.search(r'<meta name="description" content="([^"]*)"', s) or [None, ''])[1]
        typ = {'about': 'AboutPage', 'ar/about': 'AboutPage', 'privacy': 'WebPage', 'terms': 'WebPage', 'credits': 'WebPage'}.get(rel[:-5], 'WebPage')
        ld = {'@context': 'https://schema.org', '@type': typ, 'url': cu, 'name': ti, 'description': de, 'inLanguage': 'ar' if rel.startswith('ar/') else 'en-GB',
              'isPartOf': {'@type': 'WebSite', 'name': 'Gold Souk', 'url': 'https://goldsouk.com/'},
              'publisher': {'@type': 'Organization', 'name': 'Gold Souk', 'url': 'https://goldsouk.com/', 'logo': 'https://goldsouk.com/logo-ring.svg', 'email': 'info@goldsouk.com'}}
        s = s.replace('</head>', '<script type="application/ld+json">' + _j.dumps(ld, ensure_ascii=False) + '</script></head>', 1)
    # 13. search snippets (review of 11 December 2026): titles aim under 65 characters, descriptions 70 to 165.
    #     Only the <head> changes; the words on the page stay as written.
    h = s.find('</head>')
    if h > 0:
        head, body = s[:h], s[h:]
        dm = re.search(r'<meta name="description" content="([^"]*)"', head)
        if dm:
            d = dm.group(1)
            new = DESC.get(rel)
            if not new and len(d) > 165:
                cut = d[:165]
                i = max(cut.rfind('. '), cut.rfind('? '))
                if i >= 90:
                    new = d[:i + 1]
                elif cut.rfind(', ') >= 70:
                    new = d[:cut.rfind(', ')] + '.'
            if new and new != d:
                head = head.replace(d, new)
        tm = re.search(r'<title>(.*?)</title>', head, re.S)
        if tm and len(tm.group(1)) > 65:
            for suf in (' · Gold Souk', ' · Gold Report'):
                if tm.group(1).endswith(suf):
                    head = head.replace(tm.group(0), '<title>' + tm.group(1)[:-len(suf)] + '</title>', 1)
                    break
        s = head + body
    return s


DESC = {
    'gold-rate-dubai.html': 'Today’s gold rate in Dubai per gram for 24, 22, 21 and 18 karat, in dirhams, dollars or your own currency, with tola prices. Live, independent and sourced.',
    'gold-resale-value.html': 'What a gold piece is worth if you sell it today: the live value of the metal by weight and karat, the buyer’s deduction, and the making charge you will not get back.',
    'fair-price-check.html': 'Enter a gold piece’s weight, karat and price. The free check takes out the live value of the gold and shows the making charge per gram and as a percentage.',
    'guides/bars-and-coins.html': 'Bars and coins are bought to keep, not to wear. You pay a premium over spot, lowest on larger bars; in the UAE, investment gold of 99% or more carries 0% VAT.',
    'guides/watches.html': 'A fine watch is identified by its reference number, which names the model, and its serial number, which names the watch. Matching box and papers protect value.',
    'guides/karats.html': 'Karat is purity in 24ths: 22 karat is 22 parts gold in 24, about 91.6%. The lower the karat, the less gold in each gram, and the harder and paler the metal.',
    'ar/guides/karats.html': 'العيار هو النقاء بأجزاء من 24. عيار 22 يعني 22 جزءًا من الذهب من أصل 24، أي نحو 91.6%. كلما انخفض العيار قلّ الذهب الذي تدفع ثمنه في كل غرام.',
    'ar/guides/visitors.html': 'يمكن لزوار الإمارات استرداد معظم ضريبة القيمة المضافة على المجوهرات عند المغادرة: 87% من الضريبة المدفوعة، ناقص رسم قدره 3.60 درهم لكل بطاقة استرداد.',
}


def apply():
    n = 0
    for path in glob.glob(os.path.join(PUB, '**', '*.html'), recursive=True):
        s = open(path, encoding='utf-8').read()
        t = rules(path, s)
        if t != s:
            open(path, 'w', encoding='utf-8').write(t)
            n += 1
    return n


if __name__ == '__main__':
    print(apply(), 'pages updated')
