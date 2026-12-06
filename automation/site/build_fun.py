"""Engagement pages: gold price by year (birthday lookup + explorable chart), wedding budget, festival calendar,
glossary, souk etiquette, embeddable price widget and the gold quiz. Called from build_pages.main()."""
import os, re, json
import build_pages as B
import build_more as M


def avg_data():
    s = open(os.path.join(B.PUB, 'index.html')).read()
    return re.search(r'const AVG=(\[\[.*?\]\]);', s).group(1), re.search(r'const NOTES=(\[\[.*?\]\]);', s).group(1)


def by_year(urls):
    avg, notes = avg_data()
    body = f"""<div class="hero g"><span class="k cap">Gold through the years</span><h1>What did gold cost the year you were born?</h1><p class="lead">Enter a year from 1970 to see the average price of gold then, and what that ounce is worth today.</p></div>
<main class="g wide"><section><h2>Your year</h2><div {M.GRID}><label class="cap">Year<br><input id="y" type="number" min="1970" max="2025" value="1990" inputmode="numeric" {M.INP}></label></div>
<div id="out" aria-live="polite"></div><p style="margin-top:14px"><button class="btn" type="button" id="share">Share this</button></p></section>
<section><h2>Every year since 1970</h2><p class="fine">Tap or hover on the chart to read a year.</p><div id="ch" style="position:relative"></div><p class="fine" id="tip" aria-live="polite" style="min-height:1.6em"></p>
<table class="t"><thead><tr><th>Year</th><th class="num">Average, US$ an ounce</th></tr></thead><tbody id="tb"></tbody></table></section>
<p class="fine src">Annual averages: LBMA gold price via metalcharts.org. Today's price: gold-api.com spot. Past prices are not a guide to future prices; for information only, not investment advice.</p></main>"""
    js = f"""const AVG={avg},NOTES=Object.fromEntries({notes});await live();const q=new URLSearchParams(location.search);if(q.get('y'))$('y').value=q.get('y');
const run=()=>{{const y=+$('y').value,a=AVG.find(x=>x[0]===y);if(!a||!spot){{$('out').innerHTML='<p class="fine">Choose a year from 1970 to 2025.</p>';return}}
const m=spot/a[1];$('out').innerHTML=`<p class="cap" style="color:var(--mute)">An ounce of gold in ${{y}}</p><span class="big">US$${{a[1].toLocaleString('en-US')}}</span><p>Today the same ounce is worth <b>US$${{spot.toLocaleString('en-US',{{maximumFractionDigits:0}})}}</b>, ${{m>=1?m.toFixed(1)+' times as much':'less than then'}}.${{NOTES[y]?' '+NOTES[y]+'.':''}}</p><p class="fine">${{stamp()}}</p>`;
const u=new URL(location.href);u.searchParams.set('y',y);history.replaceState(null,'',u)}};$('y').addEventListener('input',run);run();
$('share').onclick=async()=>{{try{{if(navigator.share)await navigator.share({{title:'Gold in the year I was born',url:location.href}});else{{await navigator.clipboard.writeText(location.href);$('share').textContent='Link copied'}}}}catch(e){{}}}};
const W=900,H=320,P=40,mx=Math.max(...AVG.map(x=>x[1])),X=i=>P+i/(AVG.length-1)*(W-2*P),Y=v=>H-P-v/mx*(H-2*P);
$('ch').innerHTML=`<svg class="chart" viewBox="0 0 ${{W}} ${{H}}" role="img" aria-label="Average gold price by year, 1970 to 2025"><line x1="${{P}}" x2="${{W-P}}" y1="${{H-P}}" y2="${{H-P}}" stroke="#e6e2dd"/><polyline fill="none" stroke="#b89a62" stroke-width="2" points="${{AVG.map((x,i)=>X(i).toFixed(1)+','+Y(x[1]).toFixed(1)).join(' ')}}"/>${{AVG.map((x,i)=>NOTES[x[0]]?`<circle cx="${{X(i)}}" cy="${{Y(x[1])}}" r="4" fill="#0b0a0a"/>`:'').join('')}}<line id="cur" x1="0" x2="0" y1="${{P}}" y2="${{H-P}}" stroke="#86693a" opacity="0"/>${{[1970,1980,1990,2000,2010,2020].map(y=>`<text x="${{X(y-1970)}}" y="${{H-P+22}}" font-size="13" fill="#67625c" text-anchor="middle" font-family="Jost">${{y}}</text>`).join('')}}</svg>`;
const sv=$('ch').querySelector('svg'),pick=e=>{{const r=sv.getBoundingClientRect(),cx=((e.touches?e.touches[0].clientX:e.clientX)-r.left)/r.width*W,i=Math.max(0,Math.min(AVG.length-1,Math.round((cx-P)/(W-2*P)*(AVG.length-1)))),a=AVG[i],l=sv.querySelector('#cur');l.setAttribute('x1',X(i));l.setAttribute('x2',X(i));l.setAttribute('opacity',1);$('tip').textContent=`${{a[0]}}: US$${{a[1].toLocaleString('en-US')}} an ounce${{NOTES[a[0]]?' · '+NOTES[a[0]]:''}}`}};
sv.addEventListener('mousemove',pick);sv.addEventListener('touchstart',pick,{{passive:true}});sv.addEventListener('touchmove',pick,{{passive:true}});
$('tb').innerHTML=AVG.slice().reverse().map(x=>`<tr><td>${{x[0]}}</td><td class="num">${{x[1].toLocaleString('en-US')}}</td></tr>`).join('');"""
    M.write(urls, '/gold-price-by-year', 'Gold price by year since 1970, and in the year you were born · Gold Souk',
            'The average gold price every year since 1970, an interactive chart, and what an ounce from the year you were born is worth today.', body, js)


def wedding(urls):
    pieces = [('Necklace', 40, 22), ('Bangles (set)', 60, 22), ('Earrings', 10, 22), ('Ring', 6, 22), ('Pendant and chain', 15, 22)]
    rows = ''.join(f'<tr><td><input aria-label="Piece" value="{n}" style="font:inherit;border:0;width:100%"></td><td><input class="pw" type="number" min="0" step="0.5" value="{w}" aria-label="Grams" style="font:inherit;width:80px;padding:6px;border:1px solid var(--line)"></td><td><select class="pk" aria-label="Karat"><option>24</option><option selected>22</option><option>21</option><option>18</option></select></td></tr>' for n, w, k in pieces)
    body = f"""<div class="hero g"><span class="k cap">Free tool</span><h1>Wedding gold budget</h1><p class="lead">List the pieces, their weight and karat. We price the gold live and add the making charge and VAT, so you know the budget before you walk into the souk.</p></div>
<main class="g"><section><h2>The set</h2><p class="fine">The weights shown are examples only. Change them to the pieces you have in mind.</p>
<table class="t"><thead><tr><th>Piece</th><th>Grams</th><th>Karat</th></tr></thead><tbody id="pcs">{rows}</tbody></table>
<div {M.GRID}><label class="cap">Making charge, % of gold value<br><input id="m" type="number" min="0" max="100" step="1" value="10" inputmode="decimal" {M.INP}></label><label class="cap">Currency<br><select id="c" style="width:100%"></select></label></div>
<label class="fine" style="display:flex;gap:8px;align-items:center"><input id="v" type="checkbox" checked> Add 5% UAE VAT</label>
<div id="out" aria-live="polite" style="margin-top:18px"></div><p class="fine" id="src"></p></section>
<div class="checks"><h2>Before you buy the set</h2><ol><li>Ask each shop for the making charge on the whole set, in writing.</li><li>Ask for each piece's weight and karat on the invoice.</li><li>Compare at least three shops. <a href="/fair-price-check">Check each quote</a>.</li><li>Visitors can reclaim most of the VAT when leaving the UAE.</li></ol></div>{M.NOTE}</main>"""
    js = """$('c').innerHTML=CUR.map(c=>`<option>${c}</option>`).join('');await live();
const run=()=>{const c=$('c').value,r=rates[c];$('src').textContent=stamp();if(!spot||!r)return;let g=0,wt=0;
document.querySelectorAll('#pcs tr').forEach(t=>{const w=+t.querySelector('.pw').value||0,k=+t.querySelector('.pk').value;wt+=w;g+=spot/OZ*KF[k]*r*w});
const mk=g*(+$('m').value||0)/100,vat=$('v').checked?(g+mk)*.05:0,row=(a,b)=>`<div class="row"><span>${a}</span><span>${b}</span></div>`;
$('out').innerHTML=`<p class="cap" style="color:var(--mute)">Estimated budget, ${wt} g in all</p><span class="big">${fmt(g+mk+vat,c)}</span><div class="t">${row('Gold value',fmt(g,c))}${row('Making charge',fmt(mk,c))}${vat?row('VAT at 5%',fmt(vat,c)):''}</div>`};
document.querySelector('main').addEventListener('input',run);run();"""
    M.write(urls, '/wedding-gold-budget', 'Wedding gold budget calculator · Gold Souk',
            'Plan the cost of a bridal gold set: necklace, bangles, earrings and more, priced live by weight and karat with making charge and UAE VAT.', body, js)


FEST = [('2027-02-06', 'Chinese New Year', 'Gold is a traditional New Year gift, and buying rises across Hong Kong, Singapore and mainland China in the weeks before.'),
        ('2027-05-09', 'Akshaya Tritiya', 'One of the most auspicious days in the Hindu calendar to buy gold. Souks in Dubai and jewellers across India are busiest on the day itself.'),
        ('2027-10-27', 'Dhanteras', 'The first day of Diwali, when buying gold and silver is a long-held custom. The biggest gold-buying day of the year in India.'),
        ('2027-10-29', 'Diwali (Lakshmi Puja)', 'The main night of Diwali. Gifts of gold coins and jewellery are common.')]


def festivals(urls):
    items = ''.join(f'<section><p class="cap" style="color:var(--gold)" data-d="{d}">{d}</p><h2>{n}</h2><p>{t}</p><p class="fine cd" data-d="{d}"></p></section>' for d, n, t in FEST)
    body = f"""<div class="hero g"><span class="k cap">Calendar</span><h1>The gold-buying festivals of 2027</h1><p class="lead">The days when the world buys the most gold, and when the souks are at their busiest.</p></div>
<main class="g">{items}<div class="checks"><h2>Buying on a festival day</h2><ol><li>Shops are busiest on the day itself; going a day or two earlier is calmer.</li><li>Check the <a href="/gold-rate-dubai">rate per gram</a> on the morning you buy.</li><li>Festival offers are usually on the making charge. <a href="/fair-price-check">Check the quote</a>.</li><li>Set a <a href="/#alerts">price alert</a> if you have a target price in mind.</li></ol></div>
<p class="fine src">Dates: Lunar New Year from the Hong Kong Labour Department's 2027 statutory holidays; Akshaya Tritiya, Dhanteras and Diwali for India, from Drik Panchang and Hindu Blog's 2027 calendar. Festival dates can differ by a day by region and almanac.</p></main>"""
    js = """const now=Date.now();document.querySelectorAll('[data-d]').forEach(e=>{const d=new Date(e.dataset.d+'T12:00:00Z');if(e.classList.contains('cd')){const n=Math.ceil((d-now)/864e5);e.textContent=n>0?n+' days to go':n===0?'Today':''}else e.textContent=d.toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long',year:'numeric'})});"""
    M.write(urls, '/gold-buying-festivals', 'Gold-buying festivals 2027: Dhanteras, Akshaya Tritiya, Diwali · Gold Souk',
            'The 2027 dates of Dhanteras, Akshaya Tritiya, Diwali and Chinese New Year, the biggest gold-buying days of the year, with tips for buying on the day.', body, js)


GLOSS = [('Gold', 'ذهب', 'dhahab', 'सोना', 'sona', 'سونا', 'sona', 'altın'),
         ('Karat (purity)', 'عيار', 'ʿiyār', 'कैरेट', 'kairet', 'قیراط', 'qirāt', 'ayar'),
         ('Weight', 'وزن', 'wazn', 'वज़न', 'vazan', 'وزن', 'wazan', 'ağırlık'),
         ('Gram', 'غرام', 'ghrām', 'ग्राम', 'grām', 'گرام', 'grām', 'gram'),
         ('Making charge', 'أجرة الصنعة', 'ujrat aṣ-ṣanʿa', 'मेकिंग चार्ज / घड़ाई', 'mēking chārj / ghaṛāī', 'بنوائی', 'banwāī', 'işçilik'),
         ('Hallmark', 'دمغة', 'damgha', 'हॉलमार्क', 'hôlmārk', 'ہال مارک', 'hôlmārk', 'damga'),
         ('Invoice', 'فاتورة', 'fātūra', 'बिल', 'bil', 'رسید', 'rasīd', 'fatura'),
         ('Discount', 'خصم', 'khaṣm', 'छूट', 'chhūṭ', 'رعایت', 'riʿāyat', 'indirim'),
         ('Bangle', 'إسوارة', 'iswāra', 'चूड़ी', 'chūṛī', 'چوڑی', 'chūṛī', 'bilezik'),
         ('Chain', 'سلسلة', 'silsila', 'चेन', 'chen', 'زنجیر', 'zanjīr', 'zincir')]


def glossary(urls):
    rows = ''.join(f'<tr><td>{e}</td><td><span lang="ar" dir="rtl">{a}</span><br><span class="fine">{at}</span></td><td><span lang="hi">{h}</span><br><span class="fine">{ht}</span></td><td><span lang="ur" dir="rtl">{u}</span><br><span class="fine">{ut}</span></td><td lang="tr">{t}</td></tr>' for e, a, at, h, ht, u, ut, t in GLOSS)
    body = f"""<div class="hero g"><span class="k cap">Glossary</span><h1>The words of the gold counter</h1><p class="lead">Ten words worth knowing in Arabic, Hindi, Urdu and Turkish, the languages you hear most in the world's gold souks.</p></div>
<main class="g wide"><section><div style="overflow-x:auto"><table class="t"><thead><tr><th>English</th><th>Arabic</th><th>Hindi</th><th>Urdu</th><th>Turkish</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="fine">Pronunciation is a guide only, and everyday usage varies by region. In Dubai's souks, English is widely spoken.</p></section></main>"""
    M.write(urls, '/gold-glossary', 'Gold souk glossary in Arabic, Hindi, Urdu and Turkish · Gold Souk',
            'Gold, karat, weight, making charge, hallmark and more in Arabic, Hindi, Urdu and Turkish, with pronunciation, for buying gold in the souks.', body, '')


def etiquette(urls):
    body = """<div class="hero g"><span class="k cap">The souks</span><h1>Souk etiquette</h1><p class="lead">The Gold Souk is a working market and a friendly one. A few habits make a visit easier, and a better price more likely.</p></div>
<main class="g"><section><h2>Dress</h2><p>Dubai is relaxed, but the souks are in the old city. Covering shoulders and knees is respectful and draws no attention.</p></section>
<section><h2>Timing</h2><p>Shops close for a while around Friday midday prayers, and many open later and stay open late during Ramadan. Hours vary by shop, so plan your visit for the morning or the evening and check before you set out.</p></section>
<section><h2>Bargaining</h2><p>Bargaining is expected, but on the making charge, not the gold rate. Be polite, be clear about the weight and karat you want, and be ready to walk away: a fair price will still be fair tomorrow.</p></section>
<section><h2>Photographs</h2><p>Window displays are fine to photograph. Ask before photographing shopkeepers, other customers or the inside of a shop.</p></section>
<section><h2>Tea and time</h2><p>You may be offered tea or water while you look. Accepting does not commit you to buy.</p></section>
<div class="checks"><h2>Before you go</h2><ol><li>Today's <a href="/gold-rate-dubai">rate per gram</a>.</li><li>The <a href="/dubai-gold-souk-map">map and directions</a>.</li><li>The <a href="/hallmark-card">hallmark pocket card</a>.</li><li>Your passport, for the visitor VAT refund.</li></ol></div></main>"""
    M.write(urls, '/souk-etiquette', 'Gold souk etiquette: dress, timing, bargaining and photographs · Gold Souk',
            'How to visit a gold souk well: what to wear, when to go, how to bargain on the making charge, and when to ask before taking photographs.', body, '')


WIDGET = """<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Gold rate · Gold Souk</title><meta name="robots" content="noindex">
<link href="https://fonts.googleapis.com/css2?family=Marcellus&family=Jost:wght@300;400&display=swap" rel="stylesheet">
<style>body{margin:0;font:300 14px Jost,system-ui,sans-serif;color:#0b0a0a;background:#fff}.w{border:1px solid #b89a62;padding:14px 16px;max-width:340px}.h{font-size:11px;letter-spacing:.2em;color:#86693a;text-transform:uppercase}.r{display:flex;justify-content:space-between;border-bottom:1px solid #e6e2dd;padding:6px 0}.r b{font:400 16px Marcellus,serif}.f{font-size:11px;color:#67625c;margin-top:8px}a{color:#0b0a0a}.m{font:400 13px Marcellus,serif;letter-spacing:.3em;text-decoration:none}</style></head>
<body><div class="w"><div class="h">Dubai gold rate · AED a gram</div><div id="r">Loading…</div><div class="f" id="f"></div><div style="text-align:right;margin-top:8px"><a class="m" href="https://goldsouk.com/gold-rate-dubai" target="_blank" rel="noopener">GOLD SOUK</a></div></div>
<script>(async()=>{try{let d;try{d=await fetch('https://api.gold-api.com/price/XAU',{cache:'no-store'}).then(r=>r.json());if(!(d.price>0))throw 0}catch(e){const h=await fetch('/data/prices.json').then(r=>r.json()),l=h[h.length-1];d={price:l.xau,updatedAt:l.taken_utc+'Z'}}const g=d.price/31.1035*3.6725;
document.getElementById('r').innerHTML=[[24,.999],[22,.916],[21,.875],[18,.75]].map(([k,f])=>`<div class="r"><span>${k} karat</span><b>${(g*f).toFixed(2)}</b></div>`).join('');
document.getElementById('f').textContent='Spot value from gold-api.com, '+new Date(d.updatedAt).toLocaleString('en-GB',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit',timeZone:'Asia/Dubai'})+' Dubai time. Before making charge and VAT.'}catch(e){document.getElementById('r').innerHTML='<a href="https://goldsouk.com/gold-rate-dubai" target="_blank">See today\\'s rate</a>'}})()</script></body></html>"""


def widget(urls):
    open(os.path.join(B.PUB, 'widget.html'), 'w').write(WIDGET)
    snippet = '<iframe src="https://goldsouk.com/widget" title="Dubai gold rate by Gold Souk" width="360" height="250" style="border:0" loading="lazy"></iframe>'
    import html as H
    body = f"""<div class="hero g"><span class="k cap">For websites</span><h1>Put the live gold rate on your site</h1><p class="lead">A free, live Dubai gold rate box for blogs, travel sites and community pages. Copy one line of code.</p></div>
<main class="g"><section><h2>Preview</h2><iframe src="/widget" title="Dubai gold rate by Gold Souk" width="360" height="250" style="border:0;max-width:100%"></iframe></section>
<section><h2>The code</h2><textarea readonly rows="4" style="font:13px monospace;width:100%;padding:10px;border:1px solid var(--line)" onclick="this.select()">{H.escape(snippet)}</textarea>
<p class="fine">Free to use. Please keep the Gold Souk link in the box. The price is the spot value of the metal, from gold-api.com.</p></section></main>"""
    M.write(urls, '/embed', 'Free live gold rate widget for your website · Gold Souk', 'Add a free, live Dubai gold rate box to your website with one line of code.', body, '')


QUIZ = [('What does the stamp 916 mean?', ['24 karat', '22 karat', '18 karat'], 1, '916 means 91.6% gold: 22 karat.'),
        ('Where should you bargain in a gold souk?', ['On the gold rate', 'On the making charge', 'On the VAT'], 1, 'Every shop posts the same daily gold rate. The making charge is where prices differ.'),
        ('How many grams are in one tola?', ['10 grams', '11.66 grams', '31.1 grams'], 1, 'One tola is 11.6638 grams.'),
        ('What does "GP" stamped on jewellery mean?', ['Gold pure', 'Gold plated', 'Grade premium'], 1, 'GP means gold plated: a thin layer of gold over another metal.'),
        ('How much VAT is charged on gold jewellery in the UAE?', ['None', '5%', '20%'], 1, '5% VAT on the gold and the making charge together. Visitors can reclaim most of it when they leave.')]


def quiz(urls):
    qs = ''
    for i, (q, opts, a, e) in enumerate(QUIZ):
        qs += f'<fieldset style="border:0;border-top:1px solid var(--line);padding:16px 0;margin:0"><legend style="font:400 20px Marcellus,serif;padding:0">{i+1}. {q}</legend>'
        qs += ''.join(f'<label style="display:block;margin:8px 0"><input type="radio" name="q{i}" value="{j}"> {o}</label>' for j, o in enumerate(opts))
        qs += f'<p class="fine ans" data-a="{a}" data-e="{e}"></p></fieldset>'
    body = f"""<div class="hero g"><span class="k cap">Quiz</span><h1>Could you buy gold like a local?</h1><p class="lead">Five questions on karats, hallmarks and the souk. No sign-up needed to see your score.</p></div>
<main class="g"><form id="qz">{qs}<p><button class="btn" type="submit">See my score</button></p></form><div id="res" aria-live="polite"></div></main>"""
    js = """$('qz').addEventListener('submit',e=>{e.preventDefault();let s=0;document.querySelectorAll('#qz fieldset').forEach((f,i)=>{const c=f.querySelector('input:checked'),p=f.querySelector('.ans'),ok=c&&+c.value===+p.dataset.a;if(ok)s++;p.innerHTML=(ok?'<b>Right.</b> ':'<b>Not quite.</b> ')+p.dataset.e});
$('res').innerHTML=`<div class="checks"><h2>You scored ${s} out of 5</h2><p>${s===5?'You are ready for the souk.':'The guides cover every answer.'} The Gold Souk letter brings one useful check every week.</p><p><a class="btn" href="#letter-box" onclick="document.querySelector('.letter input').focus();return false">Get the letter</a></p></div>`;$('res').scrollIntoView({behavior:'smooth'})});"""
    M.write(urls, '/gold-quiz', 'Gold buying quiz: karats, hallmarks and the souk · Gold Souk', 'Five quick questions on karats, hallmarks, tolas and bargaining. How well could you buy gold in a souk?', body, js)


def build_all(urls):
    by_year(urls); wedding(urls); festivals(urls); glossary(urls); etiquette(urls); widget(urls); quiz(urls)
