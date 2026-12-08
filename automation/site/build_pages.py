#!/usr/bin/env python3
"""Builds the stand-alone pages of goldsouk.com into public/:
guides/<slug>.html, gold-rate-dubai.html, gold-price-history.html, about.html,
report/<date>.html + report/index.html (from automation/reports/*.json), sitemap.xml, robots.txt.
Run after any content change; GitHub Actions runs it on push and after the daily price update."""
import json, os, glob, html, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PUB = os.path.join(ROOT, 'public')
SITE = 'https://goldsouk.com'
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pages import GUIDES

FONTS = 'https://fonts.googleapis.com/css2?family=Marcellus&family=Jost:wght@300;400;500&display=swap'
CSS = """:root{color-scheme:light;--bg:#fff;--ink:#0b0a0a;--mute:#67625c;--line:#e6e2dd;--studio:#f4f2ef;--gold:#86693a;--ring:#b89a62;--noir:#0b0a0a}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:300 17px/1.7 Jost,system-ui,sans-serif}
h1,h2,h3{font-family:Marcellus,Georgia,serif;font-weight:400;line-height:1.1;margin:0}a{color:inherit}
.g{padding-left:max(4vw,16px);padding-right:max(4vw,16px)}.cap{font-size:12px;letter-spacing:.16em;text-transform:uppercase;font-weight:400}
header{border-bottom:1px solid var(--line);text-align:center;padding-block:20px 0}.gs-ring{position:absolute;top:clamp(10px,1.4vw,18px);right:max(16px,2.5vw);display:block;line-height:0}.gs-ring img{height:clamp(38px,4.2vw,58px);width:auto}
.mark{font-family:Marcellus,serif;font-size:clamp(24px,2.8vw,32px);letter-spacing:.3em;padding-left:.3em;text-decoration:none}
nav.top{display:flex;justify-content:center;flex-wrap:wrap;gap:4px 28px;padding-block:12px 14px}nav.top a{text-decoration:none;color:var(--mute)}nav.top a:hover,nav.top a[aria-current]{color:var(--ink)}
@media(max-width:720px){nav.top{flex-wrap:nowrap;overflow-x:auto;justify-content:flex-start;scrollbar-width:none;gap:4px 22px}nav.top::-webkit-scrollbar{display:none}nav.top a{white-space:nowrap;flex:none}}
.hero{background:var(--studio);text-align:center;padding-block:clamp(48px,7vw,96px)}
.fig{font-family:Marcellus,serif;font-size:clamp(56px,8vw,104px);line-height:1;display:block;margin-bottom:18px}
.hero h1{font-size:clamp(36px,4.6vw,58px)}.k{color:var(--gold);display:block;margin-bottom:12px}
.lead{max-width:36em;margin:20px auto 0;font-size:19px}
main{max-width:760px;margin:0 auto;padding-block:clamp(40px,6vw,80px)}main.wide{max-width:1040px}
section{border-top:1px solid var(--ink);padding-top:16px;margin-bottom:44px}h2{font-size:clamp(26px,2.8vw,32px);margin-bottom:12px}
p{margin:0 0 14px}.t{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;margin:8px 0 14px}
.t th{text-align:left;font:400 12px Jost,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--mute);padding:8px 12px 8px 0;border-bottom:1px solid var(--ink)}
.t td{padding:12px 12px 12px 0;border-bottom:1px solid var(--line)}.t td:first-child{font-family:Marcellus,serif;font-size:19px}
.num{text-align:right!important}
div.t .row{display:flex;justify-content:space-between;gap:12px;padding:12px 0;border-bottom:1px solid var(--line)}div.t .row span:first-child{font-family:Marcellus,serif;font-size:19px}
.checks{background:var(--studio);padding:clamp(22px,3vw,36px);margin-bottom:44px}.checks h2{margin-bottom:10px}.checks ol{margin:0;padding-left:22px}.checks li{margin-bottom:8px}
.fine{color:var(--mute);font-size:14px}.src a{color:var(--gold)}
.pn{display:grid;grid-template-columns:1fr 1fr;gap:16px;border-top:1px solid var(--line);padding-top:20px}.pn a{text-decoration:none}.pn .n{text-align:right}.pn span{display:block;color:var(--mute)}.pn b{font:400 20px Marcellus,serif}
.letter{background:var(--studio);text-align:center;padding-block:clamp(40px,6vw,72px)}.letter h2{margin-bottom:8px}
.letter form{display:flex;gap:8px;max-width:460px;margin:18px auto 0}.letter input[type=email]{flex:1;border:1px solid var(--line);background:#fff;padding:14px;font:inherit}
.btn{border:1px solid var(--noir);background:var(--noir);color:#fff;padding:14px 22px;font:400 12px Jost,sans-serif;letter-spacing:.16em;text-transform:uppercase;cursor:pointer;text-decoration:none;display:inline-block}
.hp{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);opacity:0;pointer-events:none}
footer{background:var(--noir);color:#b8ae9f;padding-block:40px;font-size:14px;text-align:center}footer a{color:#d8cfc2;margin:0 8px;display:inline-block}
select{font:inherit;border:1px solid var(--line);padding:10px;background:#fff}
.big{font-family:Marcellus,serif;font-size:clamp(48px,7vw,88px);line-height:1;display:block;margin:6px 0 10px}
.chg{font-size:15px;color:var(--mute)}.up{color:#2f6b3a}.dn{color:#8a2d2d}
details{border-bottom:1px solid var(--line);padding:14px 0}summary{cursor:pointer;font-family:Marcellus,serif;font-size:20px}
svg.chart{width:100%;height:auto;display:block}
@keyframes tick{0%{background:rgba(184,154,98,.35)}100%{background:transparent}}.tick{animation:tick 1.6s ease-out}
@media(max-width:600px){.pn{grid-template-columns:1fr}.pn .n{text-align:left}.letter form{flex-direction:column}}"""

NAV = [('/gold-rate-dubai', 'Dubai gold rate'), ('/fair-price-check', 'Fair-price check'), ('/report/', 'Gold Report'), ('/gold-price-history', 'Price history'), ('/#pieces', 'Guides'), ('/#buy-smart', 'Buy smart'), ('/#souks', 'The souks'), ('/about', 'About')]

SUBJS = """<script>
document.querySelectorAll('form.sub').forEach(f=>f.addEventListener('submit',async e=>{e.preventDefault();const b=f.querySelector('button'),m=f.parentNode.querySelector('.msg');b.disabled=true;
try{const r=await fetch('/api/subscribe',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({email:f.email.value,website:f.website.value,source:location.pathname})});const j=await r.json();
m.textContent=j.ok?'Thank you. You are on the list for the Gold Souk letter.':(j.error||'Please check the address and try again.');if(j.ok)f.reset()}catch(_){m.textContent='Something went wrong. Please try again in a moment.'}b.disabled=false}));
</script>"""


def letter():
    return ('<div class="letter g"><h2>The Gold Souk letter</h2><p class="fine">The gold price, the souk of the week and the checks worth knowing. Free, weekly, unsubscribe at any time.</p>'
            '<form class="sub"><input name="email" type="email" required placeholder="Your email address" aria-label="Email address"><input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true"><button class="btn" type="submit">Subscribe</button></form>'
            '<p class="fine msg" role="status" aria-live="polite" style="margin-top:12px"></p><p class="fine">We use your email only to send the letter. See <a href="/privacy">privacy</a>.</p></div>')


AR_PAIRS = {'/gold-rate-dubai': '/ar/gold-rate-dubai', '/about': '/ar/about', '/guides/hallmarks': '/ar/guides/hallmarks', '/guides/karats': '/ar/guides/karats', '/guides/making-charges': '/ar/guides/making-charges', '/guides/bars-and-coins': '/ar/guides/bars-and-coins', '/guides/visitors': '/ar/guides/visitors'}


def page(path, title, desc, body, current='', ld=None, extra_head='', scripts='', with_letter=True):
    url = SITE + path
    if path in AR_PAIRS:
        extra_head += f'<link rel="alternate" hreflang="en" href="{url}"><link rel="alternate" hreflang="ar" href="{SITE}{AR_PAIRS[path]}"><link rel="alternate" hreflang="x-default" href="{url}">'
    navh = ''.join(f'<a href="{h}"{" aria-current=page" if h == current else ""}>{t}</a>' for h, t in NAV)
    lds = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    return f"""<!doctype html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}"><meta property="og:type" content="article"><meta property="og:site_name" content="Gold Souk"><meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/images/dubai-souk-1600.webp"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="preload" as="style" href="{FONTS}" onload="this.onload=null;this.rel='stylesheet'"><noscript><link rel="stylesheet" href="{FONTS}"></noscript>
<style>{CSS}</style>{extra_head}{lds}</head><body>
<header class="g" style="position:relative"><a class="gs-ring" href="/" aria-label="Gold Souk home"><img src="/logo-ring.svg" alt="" width="56" height="56"></a><a class="mark" href="/" aria-label="Gold Souk home"><span style="position:relative;display:inline-block"><img src="/wordmark.svg" alt="GOLD SOUK" width="300" height="44" style="height:clamp(28px,3.3vw,44px);width:auto;max-width:76vw;display:block"></span></a>
<nav class="top cap" aria-label="Main">{navh}</nav></header>
{body}
{letter() if with_letter else ''}
<footer class="g">© {datetime.date.today().year} goldsouk.com · An independent guide. We do not sell gold, jewellery or watches.<br><a href="/fair-price-check">Fair-price check</a><a href="/gold-unit-converter">Unit converter</a><a href="/gold-resale-value">Resale value</a><a href="/is-gold-cheaper-in-dubai">Is it cheaper in Dubai?</a><a href="/dubai-gold-souk-map">Souk map</a><a href="/ask">Ask Gold Souk</a><br><a href="/gold-price-by-year">Gold by year</a><a href="/wedding-gold-budget">Wedding budget</a><a href="/gold-buying-festivals">Festivals 2027</a><a href="/souk-etiquette">Souk etiquette</a><a href="/gold-glossary">Glossary</a><a href="/gold-quiz">Quiz</a><a href="/embed">Gold rate for your site</a><br><a href="/gold-rates">Gold rates by country</a><a href="/24k-gold-price">24K price</a><a href="/22k-gold-price">22K price</a><a href="/souks/">The souks</a><a href="/gold-customs-allowance">Customs allowances</a><a href="/uae-vat-refund-gold">UAE VAT refund</a><a href="/letter">The letter</a><a href="/hi/gold-rate-india" lang="hi">हिंदी</a><br><a href="/about">About</a><a href="/faq">Questions</a><a href="/ask">Ask Gold Souk</a><a href="/how-we-check-prices">How we check prices</a><a href="/editorial-standards">Editorial standards</a><a href="/credits">Sources and credits</a><a href="/privacy">Privacy</a><a href="/terms">Terms</a><a href="/dealers/apply">For dealers</a><a href="/ar/" lang="ar">العربية</a><a href="mailto:info@goldsouk.com">info@goldsouk.com</a><a href="https://www.instagram.com/goldsouk.official/">Instagram</a><a href="https://www.tiktok.com/@goldsouk.official">TikTok</a><a href="https://www.youtube.com/@goldsouk.official">YouTube</a><a href="https://x.com/_GoldSouk">X</a></footer>
{SUBJS}{scripts}
<script src="/season.js" defer></script>
</body></html>"""


def crumbs(*items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + p} for i, (n, p) in enumerate(items)]}


KARATS_JS = """<script>
(async()=>{const OZ=31.1035,K=[[24,.999],[22,.916],[21,.875],[18,.75]];
try{const d=await fetch('https://api.gold-api.com/price/XAU',{cache:'no-store'}).then(r=>r.json());if(!(d.price>0))throw 0;
let c='USD';try{c=localStorage.getItem('gs-cur')||'USD'}catch(e){}let r={USD:1,AED:3.6725,SAR:3.75,QAR:3.64,BHD:.376,OMR:.3845}[c];if(!r){try{const fx=await fetch('/api/fx?from=USD&to='+c).then(x=>x.json());r=fx.rates[c]}catch(e){}}if(!r){c='USD';r=1}const nf=v=>new Intl.NumberFormat('en-GB',{style:'currency',currency:c,currencyDisplay:['USD','EUR','GBP','JPY'].includes(c)?'symbol':'code'}).format(v);document.getElementById('live').innerHTML=K.map(([k,f])=>`<div class="row"><span>${k} karat</span><span>${nf(d.price/OZ*f*r)}</span></div>`).join('');
document.getElementById('livenote').innerHTML=`Spot gold US$${d.price.toLocaleString('en-US',{maximumFractionDigits:2})} an ounce at ${new Date(d.updatedAt).toLocaleString('en-GB',{day:'numeric',month:'long',hour:'2-digit',minute:'2-digit',timeZone:'Asia/Dubai'})} Dubai time, from <a href="https://gold-api.com">gold-api.com</a>. Shown in your chosen currency. See the full <a href="/gold-rate-dubai">Dubai gold rate</a>.`;}
catch(e){document.getElementById('livenote').innerHTML='Live prices are unavailable just now. See the <a href="/gold-rate-dubai">Dubai gold rate</a>.'}})();
</script>"""


def build_guides(urls):
    os.makedirs(os.path.join(PUB, 'guides'), exist_ok=True)
    n = len(GUIDES)
    for i, g in enumerate(GUIDES):
        prev = GUIDES[i - 1] if i else None
        nxt = GUIDES[i + 1] if i + 1 < n else None
        pn = (f'<a href="/guides/{prev["slug"]}"><span class="cap">Previous</span><b>{prev["title"]}</b></a>' if prev else '<span></span>') + \
             (f'<a class="n" href="/guides/{nxt["slug"]}"><span class="cap">Next</span><b>{nxt["title"]}</b></a>' if nxt else '<a class="n" href="/#pieces"><span class="cap">All guides</span><b>Back to the guides</b></a>')
        fig = f'<span class="fig">{g["fig"]}</span>' if g['fig'] else ''
        checks = ''.join(f'<li>{c}</li>' for c in g['checks'])
        body = (f'<div class="hero g"><span class="k cap">Guide {i+1:02d} of {n}</span>{fig}<h1>{g["title"]}</h1><p class="lead">{g["desc"]}</p></div>'
                f'<main class="g">{g["body"]}<div class="checks"><h2>The checks to make</h2><ol>{checks}</ol></div>'
                f'<p class="fine src">Sources: {g["src"]}. General information as of December 2026, not financial or tax advice. Gold Souk is independent and does not sell gold, jewellery or watches.</p>'
                f'<nav class="pn" aria-label="More guides">{pn}</nav></main>')
        path = f'/guides/{g["slug"]}'
        ld = [{"@context": "https://schema.org", "@type": "Article", "headline": g['title'], "description": g['desc'], "inLanguage": "en-GB",
               "publisher": {"@type": "Organization", "name": "Gold Souk", "url": SITE}, "mainEntityOfPage": SITE + path, "dateModified": datetime.date.today().isoformat()},
              crumbs(('Gold Souk', '/'), ('Guides', '/#pieces'), (g['title'], path))]
        open(os.path.join(PUB, 'guides', g['slug'] + '.html'), 'w').write(
            page(path, f'{g["title"]} · Gold Souk', g['desc'], body, ld=ld, scripts=KARATS_JS if g.get('live') else ''))
        urls.append(path)


RATE_FAQ = [
 ('What is the gold rate in Dubai today?', 'The table at the top of this page shows the value of one gram of 24, 22, 21 and 18 karat gold in dirhams, worked out from the live international spot price. It updates every time you open the page.'),
 ('Is this the price I will pay in the souk?', 'No. It is the value of the metal. Shops post a daily retail rate per karat, which can differ slightly from this figure, and then add a making charge for the workmanship and 5% VAT. Use the rate to check that the gold part of a quote is fair, and bargain on the making charge.'),
 ('What is a tola?', 'A tola is a traditional unit still used for gold in the Gulf and South Asia. One tola is 11.6638 grams. The 10-tola bar is a common size in Dubai.'),
 ('Why do 22 and 21 karat cost less per gram than 24 karat?', 'Because they contain less gold: 22 karat is 91.6% gold and 21 karat is 87.5%. The rest is other metals that make the piece harder.'),
 ('Why is gold good value in Dubai?', 'Hundreds of shops compete side by side, which keeps making charges low, and visitors can reclaim most of the 5% VAT when they leave. See our guide to buying as a visitor.'),
]

RATE_JS = """<script>
const RUN=async()=>{const OZ=31.1035,TOLA=11.6638,K=[[24,.999],[22,.916],[21,.875],[18,.75]];
const $=id=>document.getElementById(id);const fmt=(v,c)=>{try{return new Intl.NumberFormat('en-GB',{style:'currency',currency:c,currencyDisplay:['USD','EUR','GBP','JPY'].includes(c)?'symbol':'code',maximumFractionDigits:v>=1000?0:2}).format(v).replace(/^US\\$/,'US$')}catch(e){return c+' '+v.toFixed(2)}};
let spot,rates={USD:1,AED:3.6725,SAR:3.75,QAR:3.64,BHD:.376,OMR:.3845},hist=[];
try{const [d,fx,h]=await Promise.all([fetch('https://api.gold-api.com/price/XAU',{cache:'no-store'}).then(r=>r.json()),fetch('/api/fx?from=USD').then(r=>r.json()).catch(()=>null),fetch('/data/prices.json',{cache:'no-store'}).then(r=>r.json()).catch(()=>[])]);
if(!(d.price>0))throw 0;spot=d;if(fx&&fx.rates)Object.assign(rates,fx.rates);rates.USD=1;hist=h||[];
const usdg=d.price/OZ;
$('when').innerHTML=`Spot gold US$${d.price.toLocaleString('en-US',{maximumFractionDigits:2})} an ounce at ${new Date(d.updatedAt).toLocaleString('en-GB',{day:'numeric',month:'long',year:'numeric',hour:'2-digit',minute:'2-digit',timeZone:'Asia/Dubai'})} Dubai time, from <a href="https://gold-api.com">gold-api.com</a>. Currencies from the European Central Bank via Frankfurter${fx?', '+fx.date:''}; Gulf currencies at their fixed dollar pegs.`;
const today=new Date().toLocaleDateString('en-CA',{timeZone:'Asia/Dubai'});
const past=hist.filter(x=>x.date<today);const ch=(p,lbl)=>{if(!p)return '';const v=(d.price-p.xau)/p.xau*100;return `<span class="${v>=0?'up':'dn'}">${v>=0?'+':''}${v.toFixed(2)}%</span> ${lbl}`};
const y=past[past.length-1],w=past.find(x=>x.date>=new Date(Date.now()-7*864e5).toLocaleDateString('en-CA',{timeZone:'Asia/Dubai'}));
$('chg').innerHTML=[ch(y,'since yesterday'),ch(w&&w!==y?w:null,'over the week')].filter(Boolean).join(' · ')||'Daily history begins on 6 December 2026.';
const sel=$('cur');const show=()=>{const c=sel.value,r=rates[c];if(!r)return;try{localStorage.setItem('gs-cur',c)}catch(e){}
$('big').textContent=fmt(usdg*K[0][1]*r,c);
$('rows').innerHTML=K.map(([k,f])=>`<tr><td>${k} karat</td><td class="num">${fmt(usdg*f*r,c)}</td><td class="num">${fmt(usdg*f*r*10,c)}</td><td class="num">${fmt(usdg*f*r*TOLA,c)}</td></tr>`).join('');
$('conv').innerHTML=`<div class="row"><span>24 karat in dirhams</span><span>${fmt(usdg*.999*3.6725,'AED')} a gram</span></div>`};
const pref=['USD','AED','EUR','GBP','INR','PHP','CNY','HKD','SGD','SAR','QAR','BHD','OMR','AUD','CAD','CHF','JPY','ZAR','TRY','IDR','MYR','THB','KRW','SEK','NOK','DKK','PLN','NZD','BRL','MXN','HUF','CZK','RON','ILS'];
let pc=sel.value||'USD';if(!sel.value){try{pc=localStorage.getItem('gs-cur')||'USD'}catch(e){}}sel.innerHTML=pref.filter(c=>rates[c]).map(c=>`<option${c===pc?' selected':''}>${c}</option>`).join('');sel.onchange=show;show();
}catch(e){if(!spot)$('when').innerHTML='Live prices are unavailable just now. Please try again in a moment.'}};let prevBig='';const go=async()=>{await RUN();const b=document.getElementById('big');if(prevBig&&prevBig!==b.textContent){b.classList.remove('tick');void b.offsetWidth;b.classList.add('tick')}prevBig=b.textContent};go();setInterval(()=>{if(!document.hidden)go()},20000);
</script>"""


def build_rate(urls):
    faq = ''.join(f'<details><summary>{q}</summary><p style="margin-top:10px">{a}</p></details>' for q, a in RATE_FAQ)
    body = f"""<div class="hero g"><span class="k cap">Live · per gram</span><h1>Gold rate in Dubai today</h1><p class="cap" style="margin:22px 0 0;color:var(--mute)">24 karat, per gram, in <select id="cur" aria-label="Currency" style="font:inherit;padding:2px 4px;border:1px solid var(--line);background:#fff"></select></p><span class="big" id="big">…</span><p class="chg" id="chg"></p><p class="fine" id="when" style="max-width:40em;margin:8px auto 0">Fetching the live price.</p></div>
<main class="g wide"><section><h2>Gold rate by karat</h2><p>The value of the gold in each purity, before making charges and VAT, in your chosen currency.</p>
<table class="t"><thead><tr><th>Karat</th><th class="num">Per gram</th><th class="num">10 grams</th><th class="num">Per tola (11.66 g)</th></tr></thead><tbody id="rows"></tbody></table></section>
<section><h2>Currencies</h2><p>Prices show in US dollars unless you choose another currency at the top of the page: 30 currencies, including the Gulf currencies, rupees, pesos, pounds and euros. Your choice is remembered across the site.</p><div class="t" id="conv" style="margin-top:12px"></div>
<p class="fine">The Pakistani rupee and the Bangladeshi taka are not published by the European Central Bank, so they are not shown yet.</p></section>
<div class="checks"><h2>Before you buy</h2><ol><li>Ask the shop for its rate per gram for your karat today and compare it with the table above.</li><li>Ask for weight, gold value, making charge and VAT as separate lines on the invoice.</li><li>Bargain on the making charge, not the gold rate. Our <a href="/guides/making-charges">making-charges guide</a> explains how.</li><li>Check the hallmark. <a href="/guides/hallmarks">How to read it</a>.</li></ol></div>
<section><h2>Questions</h2>{faq}</section>
<p class="fine src">This page shows the international spot value of gold, not a shop's selling price. Prices refresh every 20 seconds while the page is open and are for information only, not financial advice. Gold Souk is independent and does not sell gold. See also the <a href="/gold-price-history">price history</a> and today's <a href="/report/">Gold Report</a>.</p></main>"""
    ld = [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in RATE_FAQ]},
          crumbs(('Gold Souk', '/'), ('Dubai gold rate', '/gold-rate-dubai'))]
    open(os.path.join(PUB, 'gold-rate-dubai.html'), 'w').write(page('/gold-rate-dubai', 'Gold rate in Dubai today: 24K, 22K, 21K and 18K per gram · Gold Souk',
        'Today’s gold rate in Dubai per gram for 24, 22, 21 and 18 karat in dirhams, with tola prices and conversions to rupees, pesos, pounds and euros. Live, independent, sourced.',
        body, current='/gold-rate-dubai', ld=ld, scripts=RATE_JS))
    urls.append('/gold-rate-dubai')


HIST_JS = """<script>
(async()=>{const $=id=>document.getElementById(id);let h=[];try{h=await fetch('/data/prices.json',{cache:'no-store'}).then(r=>r.json())}catch(e){}
if(!h.length){$('hc').innerHTML='<p class="fine">The daily record begins on 6 December 2026.</p>';return}
const PEG={USD:1,AED:3.6725,SAR:3.75,QAR:3.64,BHD:.376,OMR:.3845},CS=['USD','AED','EUR','GBP','INR','CNY','HKD','SGD','SAR','QAR','BHD','OMR','PHP','TRY','CHF','JPY','AUD','CAD','ZAR','MYR','IDR','THB','KRW'];
const rate=(x,c)=>PEG[c]||(x.fx&&x.fx[c])||x[c.toLowerCase()]||null;
let c='USD';try{c=localStorage.getItem('gs-cur')||'USD'}catch(e){}
const sel=$('hcur');sel.innerHTML=CS.filter(k=>rate(h[h.length-1],k)).map(k=>`<option${k===c?' selected':''}>${k}</option>`).join('');if(!rate(h[h.length-1],c))c='USD';sel.value=c;
const draw=()=>{c=sel.value;try{localStorage.setItem('gs-cur',c)}catch(e){}const nf=(v,d)=>new Intl.NumberFormat('en-GB',{style:'currency',currency:c,currencyDisplay:['USD','EUR','GBP','JPY'].includes(c)?'symbol':'code',maximumFractionDigits:d}).format(v);
const rows=h.map(x=>({d:x.date,r:rate(x,c)})).map((o,i)=>({...o,v:o.r?h[i].xau*o.r:null})).filter(o=>o.v);
const W=900,H=320,P=40,xs=rows.map(o=>o.v),mn=Math.min(...xs),mx=Math.max(...xs),sp=(mx-mn)||1;
const X=i=>P+(rows.length<2?0.5:i/(rows.length-1))*(W-2*P),Y=v=>H-P-(v-mn)/sp*(H-2*P);
const pts=rows.map((o,i)=>`${X(i).toFixed(1)},${Y(o.v).toFixed(1)}`).join(' ');
$('hc').innerHTML=`<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="Gold spot price an ounce, by day, in ${c}"><line x1="${P}" x2="${W-P}" y1="${H-P}" y2="${H-P}" stroke="#e6e2dd"/><polyline fill="none" stroke="#b89a62" stroke-width="2" points="${pts}"/>${rows.length<2?`<circle cx="${X(0)}" cy="${Y(xs[0])}" r="4" fill="#b89a62"/>`:''}<text x="${P}" y="${P-14}" font-size="13" fill="#67625c" font-family="Jost">${nf(mx,0)} an ounce</text><text x="${P}" y="${H-P+22}" font-size="13" fill="#67625c" font-family="Jost">${rows[0].d}</text><text x="${W-P}" text-anchor="end" y="${H-P+22}" font-size="13" fill="#67625c" font-family="Jost">${rows[rows.length-1].d}</text></svg>`;
$('hh').innerHTML=`<tr><th>Date</th><th class="num">Spot, ounce</th><th class="num">24K, gram</th><th class="num">22K, gram</th><th class="num">21K, gram</th></tr>`;
$('ht').innerHTML=rows.slice().reverse().map(o=>`<tr><td>${new Date(o.d+'T12:00:00Z').toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric'})}</td><td class="num">${nf(o.v,2)}</td><td class="num">${nf(o.v/31.1035*.999,2)}</td><td class="num">${nf(o.v/31.1035*.916,2)}</td><td class="num">${nf(o.v/31.1035*.875,2)}</td></tr>`).join('')};
sel.onchange=draw;draw()})();
</script>"""


def build_history(urls):
    body = """<div class="hero g"><span class="k cap">Price history</span><h1>The gold price, day by day</h1><p class="lead">The spot price we record each morning, Dubai time, with the value per gram of 24, 22 and 21 karat, in the currency you choose.</p><p class="cap" style="margin-top:18px;color:var(--mute)">Currency <select id="hcur" aria-label="Currency" style="font:inherit;padding:2px 4px;border:1px solid var(--line);background:#fff"></select></p></div>
<main class="g wide"><section><h2>Spot gold, per ounce</h2><div id="hc"></div></section>
<section><h2>Daily record</h2><div style="overflow-x:auto"><table class="t" style="min-width:520px"><thead id="hh"></thead><tbody id="ht"></tbody></table></div></section>
<p class="fine src">Spot price recorded daily from 6 December 2026; each day is converted at that day's European Central Bank rate, and Gulf currencies at their fixed pegs. Sources are listed on the <a href="/credits">sources and credits</a> page.</p></main>"""
    open(os.path.join(PUB, 'gold-price-history.html'), 'w').write(page('/gold-price-history', 'Gold price history, day by day · Gold Souk',
        'The daily gold spot price with 24, 22 and 21 karat per gram, in US dollars or your own currency, recorded every morning from 6 December 2026.', body,
        current='/gold-price-history', ld=[crumbs(('Gold Souk', '/'), ('Price history', '/gold-price-history'))], scripts=HIST_JS))
    urls.append('/gold-price-history')


def build_about(urls):
    body = """<div class="hero g"><span class="k cap">About</span><h1>An independent guide</h1><p class="lead">Gold Souk is an independent guide to buying gold in the world’s great gold souks, starting in Dubai. We do not sell gold, jewellery or watches.</p></div>
<main class="g"><section><h2>Where our prices come from</h2><p>Spot prices come from <a href="https://gold-api.com">gold-api.com</a>. Euro, pound and other exchange rates come from the European Central Bank via Frankfurter. The UAE dirham is shown at its fixed peg of 3.6725 to the US dollar. Every price states its source and the time it was taken. A spot price is the value of the metal, not a shop’s selling price.</p></section>
<section><h2>Gold Souk Verified</h2><p>A dealer will be described as verified only after passing our published checks: trade licence, calibrated scales, purity testing and fair pricing. No dealer can pay to be verified, to be checked sooner or to keep the mark after failing. No dealer has been verified yet. Dealers can <a href="/dealers/apply">apply for the checks</a>, free of charge.</p></section>
<section><h2>How we make money</h2><p>Today we do not. In future we may earn from advertising, sponsorship and affiliate links. When we do, each one will be labelled where you see it, and sponsored content will never appear on price pages, the fair-price check or the buying guides.</p></section>
<section><h2>Corrections</h2><p>If we get something wrong, tell us at <a href="mailto:info@goldsouk.com">info@goldsouk.com</a>. We correct errors promptly and note the change on the page.</p></section>
<section id="privacy"><h2>Privacy</h2><p>If you subscribe to the Gold Souk letter we keep your email address, the date you subscribed and the page you subscribed from, and use them only to send the letter. We do not sell or share your address. Every letter has an unsubscribe link, or email <a href="mailto:info@goldsouk.com">info@goldsouk.com</a> to be removed. The site does not use advertising cookies. Full details are in our <a href="/privacy">privacy notice</a>.</p></section></main>"""
    open(os.path.join(PUB, 'about.html'), 'w').write(page('/about', 'About Gold Souk: independent, sourced, no gold for sale',
        'How Gold Souk sources its prices, what Gold Souk Verified means, how we will make money and how we handle your data.', body, current='/about'))
    urls.append('/about')


def build_reports(urls):
    os.makedirs(os.path.join(PUB, 'report'), exist_ok=True)
    reps = []
    for f in sorted(glob.glob(os.path.join(ROOT, 'automation', 'reports', '*.json'))):
        r = json.load(open(f)); reps.append(r)
        d = datetime.date.fromisoformat(r['date']); nice = f'{d.day} {d.strftime("%B %Y")}'
        paras = ''.join(f'<p>{p}</p>' for p in r['paragraphs'])
        figs = ''.join(f'<div class="row"><span>{html.escape(k)}</span><span>{html.escape(v)}</span></div>' for k, v in r.get('figures', []))
        srcs = ' · '.join(f'<a href="{html.escape(s["url"])}">{html.escape(s["name"])}</a>' for s in r['sources'])
        body = (f'<div class="hero g"><span class="k cap">The Gold Report · {nice}</span><h1>{html.escape(r["headline"])}</h1><p class="lead">{html.escape(r["summary"])}</p></div>'
                f'<main class="g">' + (f'<section><h2>The figures</h2><div class="t">{figs}</div><p class="fine">{html.escape(r.get("figures_note",""))}</p></section>' if figs else '') +
                f'<section><h2>What moved gold</h2>{paras}</section><div class="checks"><h2>For buyers today</h2><p style="margin:0">{r.get("for_buyers","")}</p></div>'
                f'<p class="fine src">Sources: {srcs}. Information only, not financial advice. Gold Souk is independent and does not sell gold.</p>'
                f'<nav class="pn"><a href="/report/"><span class="cap">All reports</span><b>The Gold Report</b></a><a class="n" href="/gold-rate-dubai"><span class="cap">Today</span><b>Dubai gold rate</b></a></nav></main>')
        path = f'/report/{r["date"]}'
        ld = [{"@context": "https://schema.org", "@type": "NewsArticle", "headline": r['headline'], "description": r['summary'], "datePublished": r['date'], "inLanguage": "en-GB",
               "publisher": {"@type": "Organization", "name": "Gold Souk", "url": SITE}, "mainEntityOfPage": SITE + path},
              crumbs(('Gold Souk', '/'), ('Gold Report', '/report/'), (nice, path))]
        open(os.path.join(PUB, 'report', r['date'] + '.html'), 'w').write(page(path, (r['headline'] + ' · Gold Report') if len(r['headline']) > 52 else f'{r["headline"]} · The Gold Report, {nice}', r['summary'], body, current='/report/', ld=ld))
        urls.append(path)
    items = ''.join(f'<tr><td><a href="/report/{r["date"]}" style="text-decoration:none">{html.escape(r["headline"])}</a></td><td class="num" style="font-family:Jost;font-size:15px">{datetime.date.fromisoformat(r["date"]).strftime("%-d %b %Y")}</td></tr>' for r in reversed(reps))
    body = ('<div class="hero g"><span class="k cap">Daily</span><h1>The Gold Report</h1><p class="lead">What moved the gold price, in a few paragraphs, with the figures and the sources. Published each morning, Dubai time.</p></div>'
            f'<main class="g"><table class="t"><tbody>{items or "<tr><td>The first report is published on 7 December 2026.</td></tr>"}</tbody></table></main>')
    open(os.path.join(PUB, 'report', 'index.html'), 'w').write(page('/report/', 'The Gold Report: the gold price explained, daily · Gold Souk',
        'A short daily report on what moved the gold price, with the figures and sources. Independent, published each morning Dubai time.', body, current='/report/'))
    urls.append('/report/')


def build_credits(urls):
    """Sources and photo credits, gathered in one place (linked from every footer) so the guide itself stays uncluttered."""
    import re as _re
    idx = open(os.path.join(PUB, 'index.html')).read()
    cities = _re.findall(r"\[\s*'([^']+)','[^']*',\[.*?\],\s*'(https?://[^']+)'\]", idx)
    recs = _re.findall(r"\['[^']*','([^']+)','[^']*','(https?://[^']+)'\]", idx)
    _m = _re.search(r'const CGAL=(\{.*?\});', idx); used = [g for v in (json.loads(_m.group(1)).values() if _m else []) for g in v]
    used += [m for m in _re.findall(r'cm/([a-z]+-\d+)', idx) if m not in used]
    cr = json.load(open(os.path.join(PUB, 'images', 'cm', 'credits.json'))) if os.path.exists(os.path.join(PUB, 'images', 'cm', 'credits.json')) else {}
    li = lambda a, b: f'<li>{html.escape(a)}: <a href="{html.escape(b)}" rel="nofollow noopener">{html.escape(_re.sub(r"^https?://(www\\.)?", "", b).split("/")[0])}</a></li>'
    photos = ''.join(f'<li>{html.escape(cr[k]["title"][5:])}, by {html.escape(cr[k]["artist"] or "unknown")}, {html.escape(cr[k]["lic"])}, via <a href="{html.escape(cr[k]["page"])}" rel="nofollow noopener">Wikimedia Commons</a></li>' for k in dict.fromkeys(used) if k in cr)
    body = ('<div class="hero g"><span class="k cap">Sources and credits</span><h1>Where our facts and photographs come from</h1><p class="lead">Everything on Gold Souk is checked against a published source. We list them here so you can check them too.</p></div>'
            '<main class="g"><section><h2>Prices</h2><p>Spot prices: gold-api.com. Exchange rates: the European Central Bank via Frankfurter. The UAE dirham at its fixed peg of 3.6725 to the US dollar.</p></section>'
            '<section><h2>Central bank reserves</h2><p>IMF International Financial Statistics, as compiled by the World Gold Council.</p></section>'
            f'<section><h2>The souks</h2><ul>{"".join(li(a, b) for a, b in cities)}</ul></section>'
            f'<section><h2>Records</h2><ul>{"".join(li(a, b) for a, b in recs)}</ul></section>'
            f'<section><h2>Photographs</h2><p>Most photographs are from contributors on Pixabay, Pexels and Unsplash under their free licences. Photographs marked below are from Wikimedia Commons and are used under the licence shown.</p><ul>{photos}</ul></section></main>')
    open(os.path.join(PUB, 'credits.html'), 'w').write(page('/credits', 'Sources and credits · Gold Souk', 'The published sources behind Gold Souk prices, guides and records, and credits for the photographs.', body))
    urls.append('/credits')


def build_links(urls):
    """Link-in-bio page for the social profiles: one tap to today's rate, alerts, the letter and the guides."""
    items = [('/gold-rate-dubai', "Today's gold rate in Dubai", '24, 22, 21 and 18 karat, per gram'),
             ('/#alerts', 'Set a gold price alert', 'One email when gold crosses your price'),
             ('/report/', 'The Gold Report', 'What moved gold, every morning'),
             ('/#today', 'Fair-price check', 'Work out what a piece should cost'),
             ('/guides/hallmarks', 'Reading a hallmark', 'What 999, 916, 875 and 750 mean'),
             ('/guides/making-charges', 'Making charges', 'Where there is room to bargain'),
             ('/#souks', 'The great souks', 'Dubai, Istanbul, Mumbai, London and more'),
             ('/faq', 'Questions buyers ask', 'Short answers on rates, karats, VAT and the souks'),
             ('/downloads/gold-souk-buyers-checklist.pdf', 'Free buyer\u2019s checklist', 'One page to take to the souk (PDF)')]
    lis = ''.join(f'<a class="lk" href="{u}"><b>{html.escape(t)}</b><span>{html.escape(d)}</span></a>' for u, t, d in items)
    body = ('<style>.lk{display:block;border:1px solid var(--line);padding:18px 20px;margin:12px 0;text-decoration:none;color:var(--ink)}.lk b{display:block;font:400 20px Marcellus,serif}.lk span{color:var(--mute);font-size:14px}.lk:hover{border-color:var(--ink)}</style>'
            '<div class="hero g"><span class="k cap">@goldsouk.official</span><h1>The world’s gold souks, priced and explained</h1><p class="lead">An independent guide. Start here.</p></div>'
            f'<main class="g" style="max-width:640px">{lis}</main>')
    open(os.path.join(PUB, 'links.html'), 'w').write(page('/links', 'Gold Souk: start here', 'Today’s gold rate, price alerts, the Gold Report and the buying guides, in one place.', body))
    urls.append('/links')


FAQ = [
 ("What is the gold rate in Dubai today?", "Shops price gold per gram from the international spot price, by karat. Our live page shows 24, 22, 21 and 18 karat per gram in dirhams or your own currency: <a href=\"/gold-rate-dubai\">today's gold rate in Dubai</a>."),
 ("What do 999, 916, 875 and 750 mean?", "They are purity stamps, in parts per thousand: 999 is 24 karat (99.9% gold), 916 is 22 karat, 875 is 21 karat and 750 is 18 karat. Look for the stamp inside a ring or on the clasp. More in <a href=\"/guides/hallmarks\">reading a hallmark</a>."),
 ("Which karat is best for jewellery?", "22 and 21 karat are the Gulf favourites for their rich colour. 18 karat is harder, so it suits rings worn every day and pieces set with stones. 24 karat is very soft and is mostly bought as bars and coins. See <a href=\"/guides/karats\">karats explained</a>."),
 ("What is a making charge?", "The jeweller's fee for the work, added on top of the value of the gold. It is usually quoted per gram or as a fixed amount, and it is where there is room to negotiate. See <a href=\"/guides/making-charges\">making charges</a>."),
 ("Can you bargain in the Dubai Gold Souk?", "On the making charge, often yes. The gold itself is priced from the day's rate per gram, so ask for the price in three parts (gold, making charge, VAT) and negotiate the making charge."),
 ("Is there VAT on gold in the UAE?", "Gold jewellery carries 5% VAT. Investment gold of 99% purity or more, such as most bars and many coins, is zero-rated. Ask for an itemised tax invoice either way."),
 ("Can visitors claim the VAT back?", "The UAE runs a tourist VAT refund scheme at participating shops. Ask before you pay whether the shop takes part and what can be refunded. See our guide to <a href=\"/guides/visitors\">buying as a visitor</a>."),
 ("How many grams are in a troy ounce and a tola?", "A troy ounce is 31.1035 grams; gold spot prices are quoted per troy ounce. A tola, still used in South Asia and the Gulf, is about 11.66 grams."),
 ("Where is the Dubai Gold Souk?", "In Deira, close to Dubai Creek. The nearest metro stations are Al Ras and Gold Souq on the Green Line, and the abra boats cross the creek from Bur Dubai."),
 ("How much is my old gold worth?", "Multiply the weight of the gold, in grams, by today's rate for its karat. Use our <a href=\"/#sell\">gold value calculator</a>, then compare it with the buy-back rate a dealer offers."),
 ("How do I know the scales are honest?", "Ask to see the piece weighed in grams in front of you, on a scale that reads to at least 0.01 g, and check the reading is zero before the piece goes on."),
 ("Does Gold Souk sell gold?", "No. Gold Souk is an independent guide. We do not sell gold, jewellery or watches, and no dealer can pay to be listed or verified."),
]


def build_ask(urls):
    qs = ''.join(f'<details class="qa"><summary>{html.escape(q)}</summary><p>{a}</p></details>' for q, a in FAQ)
    import re as _re
    ld = [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": _re.sub('<[^>]+>', '', a)}} for q, a in FAQ]},
          crumbs(('Gold Souk', '/'), ('Questions buyers ask', '/faq'))]
    body = ('<style>.qa{border-bottom:1px solid var(--line);padding:16px 0}.qa summary{cursor:pointer;font:400 20px Marcellus,serif;list-style:none}.qa summary::-webkit-details-marker{display:none}.qa p{margin:12px 0 0;color:var(--ink)}</style>'
            '<div class="hero g"><span class="k cap">Questions</span><h1>Questions buyers ask</h1><p class="lead">Short, sourced answers to what people ask us most about buying gold in the souks. Have a question we have not answered? <a href="/ask">Ask Gold Souk</a>.</p></div>'
            f'<main class="g">{qs}</main>')
    open(os.path.join(PUB, 'faq.html'), 'w').write(page('/faq', 'Gold buying questions, answered · Gold Souk', 'Gold rates, karats, hallmarks, making charges, VAT and the Dubai Gold Souk: short answers to the questions buyers ask most.', body, current='/faq', ld=ld))
    urls.append('/faq')


def main():
    urls = ['/']
    build_guides(urls); build_rate(urls); build_history(urls); build_about(urls); build_reports(urls); build_credits(urls); build_links(urls); build_ask(urls)
    import build_tools; build_tools.build_all(urls)
    import build_more; build_more.build_all(urls)
    import build_fun; build_fun.build_all(urls)
    import build_extra; build_extra.build_legal(urls); build_extra.build_ar(urls)
    import build_seo; build_seo.build_all(urls)  # country, karat, customs, VAT refund, souk, standards, letter and Hindi pages
    import sitewide; sitewide.apply()  # site-wide rules: $ default, visitor's time, guide photos
    today = datetime.date.today().isoformat()
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
        f'<url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod></url>\n' for u in urls) + '</urlset>\n'
    open(os.path.join(PUB, 'sitemap.xml'), 'w').write(sm)
    open(os.path.join(PUB, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nDisallow: /api/\nDisallow: /photos-cat/\nDisallow: /speed/\nDisallow: /social/\n\nSitemap: {SITE}/sitemap.xml\n')
    print(len(urls), 'pages')


if __name__ == '__main__':
    main()
