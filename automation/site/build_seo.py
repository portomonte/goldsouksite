"""Search pages added 8 December 2026: gold rate by country and city, gold price by karat, customs allowances,
the UAE tourist VAT refund, a page per souk, how we check prices, editorial standards, the letter and a Hindi gold rate page.
Every figure is either live (gold-api.com spot, ECB rates via /api/fx, Gulf pegs) or a sourced rule with the date it was checked."""
import os, json, html, re
from build_pages import page, crumbs, PUB, SITE

CHECKED = '11 December 2026'  # India Baggage Rules 2026 and 15% import duty (PIB, Notification 14/2026), UK £390 (GOV.UK), UAE AED 60,000 (ICP), VAT refund 87% less AED 3.60 (tax.gov.ae), all re-checked 11 Dec 2026
FAQ_LD = lambda qa: {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub('<[^>]+>', '', a)}} for q, a in qa]}
faqh = lambda qa: ''.join(f'<details><summary>{q}</summary><p style="margin-top:10px">{a}</p></details>' for q, a in qa)

# ---------- live price script shared by the country and karat pages ----------
LIVE_JS = """<script>
(()=>{const CFG=JSON.parse(document.getElementById('cfg').textContent);const OZ=31.1035;const $=id=>document.getElementById(id);
const PEG={USD:1,AED:3.6725,SAR:3.75,QAR:3.64,BHD:.376,OMR:.3845};
const fmt=(v,c,d)=>{try{return new Intl.NumberFormat('en-GB',{style:'currency',currency:c,currencyDisplay:['USD','EUR','GBP','JPY'].includes(c)?'symbol':'code',maximumFractionDigits:d??(v>=1000?0:2)}).format(v)}catch(e){return c+' '+v.toFixed(2)}};
const run=async()=>{try{const [g,fx]=await Promise.all([fetch('https://api.gold-api.com/price/XAU',{cache:'no-store'}).then(r=>r.json()),fetch('/api/fx?from=USD').then(r=>r.json()).catch(()=>null)]);
if(!(g.price>0))throw 0;const rates=Object.assign({},fx&&fx.rates||{},PEG);
let c=CFG.cur;if(CFG.pick){const sel=$('cur');if(!sel.options.length){let pc='USD';try{pc=localStorage.getItem('gs-cur')||'USD'}catch(e){}
sel.innerHTML=['USD','AED','EUR','GBP','INR','SAR','QAR','OMR','BHD','PHP','CNY','HKD','SGD','TRY','CHF','JPY','AUD','CAD','ZAR','MYR','THB'].filter(k=>rates[k]).map(k=>`<option${k===pc?' selected':''}>${k}</option>`).join('');sel.onchange=()=>{try{localStorage.setItem('gs-cur',sel.value)}catch(e){}run()}}c=sel.value}
const r=rates[c];if(!r)throw 0;const g1=g.price/OZ*r;const m=CFG.mult||1;
$('big').textContent=fmt(g1*CFG.big[1]*CFG.big[2]*m,c,CFG.big[2]>=10?0:2);
const nf=(v,d)=>v.toLocaleString(c==='INR'?'en-IN':'en-GB',{minimumFractionDigits:d,maximumFractionDigits:d});document.querySelectorAll('.cc').forEach(e=>e.textContent=c);
$('rows').innerHTML=CFG.rows.map(([lbl,f])=>`<tr><td>${lbl}</td>${CFG.units.map(([u,gr])=>`<td class="num">${nf(g1*f*gr*m,gr>=10?0:2)}</td>`).join('')}</tr>`).join('');
if(CFG.est){$('est').innerHTML=CFG.rows.map(([lbl,f])=>`<tr><td>${lbl}</td><td class="num">${nf(g1*f*10,0)}</td><td class="num">${nf(g1*f*10*CFG.est,0)}</td></tr>`).join('')}
$('when').innerHTML=`Spot gold US$${g.price.toLocaleString('en-US',{maximumFractionDigits:2})} an ounce at ${new Date(g.updatedAt).toLocaleString('en-GB',{day:'numeric',month:'long',hour:'2-digit',minute:'2-digit'})} your time, from <a href="https://gold-api.com">gold-api.com</a>. ${PEG[c]?c+' at its fixed peg to the US dollar':'Exchange rate from the European Central Bank via Frankfurter'+(fx?', '+fx.date:'')}. Spot value of the metal, before any shop's margin, making charge or tax.`;
}catch(e){$('when').textContent='Live prices are unavailable just now. Please try again in a moment.'}};run();setInterval(()=>{if(!document.hidden)run()},30000)})();
</script>"""

HERO = lambda k, h1, sub, pick=False: (f'<div class="hero g"><span class="k cap">{k}</span><h1>{h1}</h1>'
    + (f'<p class="cap" style="margin:22px 0 0;color:var(--mute)">{sub} <select id="cur" aria-label="Currency" style="font:inherit;padding:2px 4px;border:1px solid var(--line);background:#fff"></select></p>' if pick else f'<p class="cap" style="margin:22px 0 0;color:var(--mute)">{sub}</p>')
    + '<span class="big" id="big">…</span><p class="fine" id="when" style="max-width:42em;margin:12px auto 0">Fetching the live price.</p></div>')

def table(units):
    return '<table class="t" style="width:100%;font-size:15px"><thead><tr><th>Karat</th>' + ''.join(f'<th class="num">{u}<br><span class="cc"></span></th>' for u, _ in units) + '</tr></thead><tbody id="rows"></tbody></table>'

KROWS = [['24 karat (999)', .999], ['22 karat (916)', .916], ['21 karat (875)', .875], ['18 karat (750)', .75]]
TOLA, TAEL = 11.6638, 37.429

COUNTRIES = [
  # slug, place, currency, units, notes (h2, html) list, faq, extra
  ('abu-dhabi', 'Abu Dhabi', 'AED', [('Per gram', 1), ('Per tola', TOLA), ('10 grams', 10)],
   [('What you pay in an Abu Dhabi shop', 'Shops price jewellery at the day’s rate for its karat, plus a making charge for the work, plus 5% VAT on the total. Investment gold of 99% purity or more is zero-rated for VAT. The dirham is pegged at 3.6725 to the US dollar, so prices in Abu Dhabi and Dubai move together.'),
    ('Where to buy', 'The Gold Centre in Madinat Zayed and the jewellery floors of the big malls. Our <a href="/souks/dubai">Dubai souk guide</a> and <a href="/guides/visitors">visitors’ guide</a> apply across the UAE.')],
   [('Is the gold rate the same in Abu Dhabi and Dubai?', 'Very close. Both use the dirham at its fixed peg and the same international price; shops differ mainly on making charges.'),
    ('Can visitors reclaim VAT on gold in Abu Dhabi?', 'Yes, on jewellery from shops in the tourist refund scheme. See <a href="/uae-vat-refund-gold">how the UAE VAT refund works</a>.')]),
  ('saudi-arabia', 'Saudi Arabia', 'SAR', [('Per gram', 1), ('10 grams', 10), ('Per ounce', 31.1035)],
   [('What you pay in a Saudi shop', 'Saudi jewellers quote by the gram for each karat, with 21 karat the most common for jewellery. Saudi Arabia charges 15% VAT, which applies to jewellery; ask for the gold value, making charge and VAT on separate lines. The riyal is pegged at 3.75 to the US dollar.'),
    ('Read the stamp', 'Look for the purity mark (875 for 21 karat, 916 for 22 karat) and the shop’s mark. Our <a href="/guides/hallmarks">hallmark guide</a> explains each stamp.')],
   [('Why is 21 karat so popular in Saudi Arabia?', '21 karat is 87.5% gold: rich in colour but harder wearing than 22 or 24 karat, so it suits everyday bangles and sets.'),
    ('Is gold cheaper in Dubai than in Saudi Arabia?', 'The gold itself costs the same everywhere at the spot price; the difference is tax and making charges. The UAE charges 5% VAT on jewellery and Saudi Arabia 15%. See <a href="/is-gold-cheaper-in-dubai">is gold cheaper in Dubai?</a>')]),
  ('qatar', 'Qatar', 'QAR', [('Per gram', 1), ('10 grams', 10), ('Per ounce', 31.1035)],
   [('What you pay in Doha', 'Qatar has no VAT, so a shop’s price is the gold value plus the making charge. The Gold Souq in Souq Waqif area is the traditional place to buy. The riyal is pegged at 3.64 to the US dollar.'),
    ('Before you buy', 'Ask for the rate per gram for your karat, the weight and the making charge separately, and check the purity stamp. Our <a href="/fair-price-check">fair-price check</a> works out what a quote really includes.')],
   [('Does Qatar charge VAT on gold?', 'No. Qatar has not introduced VAT, so there is no sales tax on gold jewellery.'),
    ('What karat is most common in Qatar?', 'Mostly 21 and 22 karat for jewellery, and 24 karat for bars and coins.')]),
  ('oman', 'Oman', 'OMR', [('Per gram', 1), ('10 grams', 10), ('Per ounce', 31.1035)],
   [('What you pay in Oman', 'Oman charges 5% VAT, which applies to jewellery. Muttrah Souq in Muscat is the best-known place to buy. The rial is pegged at 0.3845 to the US dollar, which is why prices per gram look small.'),
    ('Before you buy', 'Ask for the gold value, making charge and VAT on separate lines, and check the purity stamp with our <a href="/guides/hallmarks">hallmark guide</a>.')],
   [('Why is the gold price per gram so low in rials?', 'One Omani rial is worth about 2.6 US dollars, so the same gold costs fewer rials.'),
    ('Where is the gold souk in Muscat?', 'Muttrah Souq, on the Corniche in Muttrah, has lanes of gold and silver jewellers.')]),
  ('bahrain', 'Bahrain', 'BHD', [('Per gram', 1), ('10 grams', 10), ('Per ounce', 31.1035)],
   [('What you pay in Bahrain', 'Bahrain charges 10% VAT, which applies to jewellery; investment gold is treated differently. The Gold City in Manama is the main market. The dinar is pegged at 0.376 to the US dollar.'),
    ('Before you buy', 'Ask for weight, gold value, making charge and VAT separately, and check the purity stamp.')],
   [('Why are gold prices so low in dinars?', 'One Bahraini dinar is worth about 2.66 US dollars, so the same gold costs fewer dinars.'),
    ('Where is Gold City in Bahrain?', 'In the old market area of Manama, near Bab Al Bahrain.')]),
  ('india', 'India', 'INR', [('Per gram', 1), ('10 grams', 10), ('Per tola', TOLA)],
   [('Spot value and the Indian market rate', 'The table shows the international spot value in rupees. Gold in India costs more than this because imports carry customs duty of 15% (10% basic customs duty and 5% agriculture cess, since 13 May 2026), and 3% GST is added when you buy. Jewellery also carries a making charge, with 5% GST on that charge.'),
    ('Spot value with duty and GST', '<div><table class="t" style="width:100%;font-size:15px"><thead><tr><th>Karat, 10 grams</th><th class="num">Spot value (INR)</th><th class="num">With 15% duty and 3% GST (INR)</th></tr></thead><tbody id="est"></tbody></table></div><p class="fine">An estimate for comparison only. Shop rates also reflect local premiums or discounts and the shop’s margin, and exclude making charges.</p>'),
    ('Before you buy in India', 'Insist on the BIS hallmark with its six-character HUID code, and ask for the gold value, making charge and GST to be shown separately. Bringing gold from abroad? See <a href="/gold-customs-allowance">customs allowances</a>.')],
   [('Why is gold dearer in India than in Dubai?', 'Mainly import duty: 15% since 13 May 2026, plus 3% GST. Dubai charges 5% VAT, which visitors can largely reclaim.'),
    ('How much gold jewellery can I bring into India duty free?', 'Under the Baggage Rules, 2026, a passenger of Indian origin who has lived abroad for more than a year may bring up to 40 grams of jewellery (female passengers) or 20 grams (other passengers). <a href="/gold-customs-allowance">Full details</a>.')],
   {'est': 1.15 * 1.03}),
  ('uk', 'the UK', 'GBP', [('Per gram', 1), ('Per ounce', 31.1035), ('10 grams', 10)],
   [('Jewellery and investment gold', 'In the UK, investment gold (bars of at least 99.5% purity and coins of at least 90% that meet HMRC’s conditions) is exempt from VAT. Jewellery carries 20% VAT. Hatton Garden in London is the traditional jewellery quarter.'),
    ('Hallmarks', 'In the UK, gold articles above a small weight must be hallmarked by one of the four assay offices. Our <a href="/guides/hallmarks">hallmark guide</a> explains the marks.')],
   [('Do I pay VAT on gold bars in the UK?', 'Not on investment gold that meets HMRC’s definition (VAT Notice 701/21). Jewellery and gold below the purity thresholds carry 20% VAT.'),
    ('Can I bring gold jewellery bought in Dubai into the UK?', 'New goods count towards the £390 personal allowance; above it, duty and VAT are due on the full value. <a href="/gold-customs-allowance">Customs allowances</a>.')]),
  ('singapore', 'Singapore', 'SGD', [('Per gram', 1), ('Per ounce', 31.1035), ('10 grams', 10)],
   [('Investment gold and jewellery', 'Singapore exempts investment-grade precious metals from GST; jewellery carries GST at 9%. Little India and the Chinatown jewellers are the traditional places to buy 22 and 24 karat gold.'),
    ('Before you buy', 'Ask for the gold value and workmanship charge separately and check the purity stamp.')],
   [('Is there GST on gold bars in Singapore?', 'Investment-grade precious metals that meet the Singapore Customs conditions are exempt from GST. Jewellery is taxed at 9%.'),
    ('Where do people buy gold in Singapore?', 'Jewellers in Little India and Chinatown, and bullion dealers in the city centre.')]),
  ('hong-kong', 'Hong Kong', 'HKD', [('Per gram', 1), ('Per tael', TAEL), ('Per ounce', 31.1035)],
   [('Sold by the tael', 'Hong Kong jewellers traditionally price 999.9 gold by the tael, a weight of about 37.43 grams. Hong Kong has no sales tax or VAT, so the price is the gold value plus any workmanship charge.'),
    ('Before you buy', 'Check whether a quote is per tael or per gram, ask whether workmanship is charged separately, and check the purity mark.')],
   [('How many grams is a tael of gold?', 'The Hong Kong tael used for gold is about 37.43 grams.'),
    ('Is there tax on gold in Hong Kong?', 'No. Hong Kong has no sales tax or VAT.')]),
  ('turkey', 'Turkey', 'TRY', [('Per gram', 1), ('10 grams', 10), ('Per ounce', 31.1035)],
   [('Buying in Turkey', 'Turkish jewellers sell bracelets (bilezik) and gold coins by weight at the day’s rate. The Grand Bazaar in Istanbul is the most famous place to buy; see our <a href="/souks/istanbul">Istanbul souk guide</a>.'),
    ('Before you buy', 'Ask for the purity mark, the weight and the day’s rate, and whether the quote includes tax. Compare a few shops before agreeing.')],
   [('What is a bilezik?', 'A traditional Turkish gold bracelet, usually 22 karat, bought and sold by weight.'),
    ('Is the Grand Bazaar open on Sundays?', 'No. It opens every day except Sundays and bank holidays.')]),
]

KARATS = [('24k', '24 karat', .999, '999', '99.9% gold, the purest form sold to the public. Used for bars, coins and some Chinese and Indian jewellery. It is soft, so it scratches and bends easily.'),
          ('22k', '22 karat', .916, '916', '91.6% gold, the favourite for bridal and everyday jewellery across the Gulf and India: rich in colour and a little harder than 24 karat.'),
          ('21k', '21 karat', .875, '875', '87.5% gold, the most popular karat in Saudi Arabia and much of the Gulf: deep yellow but tougher for everyday wear.'),
          ('18k', '18 karat', .75, '750', '75% gold, the standard for fine jewellery in Europe and for pieces set with diamonds: harder wearing and available in white and rose gold.')]


def cfg(d): return f'<script type="application/json" id="cfg">{json.dumps(d)}</script>'


def build_countries(urls):
    links = []
    for slug, place, cur, units, notes, faq, *extra in COUNTRIES:
        ex = extra[0] if extra else {}
        path = f'/gold-rate-{slug}'
        name = place.replace('the ', '') if place.startswith('the ') else place
        h1 = f'Gold rate in {place} today'
        body = (HERO('Live · per gram', h1, f'24 karat, per gram, in {cur}') + '<main class="g wide">'
                + f'<section><h2>Gold rate by karat in {cur}</h2><p>The value of the gold in each purity today, before any shop’s margin, making charge or tax.</p>{table(units)}</section>'
                + ''.join(f'<section><h2>{h}</h2><p>{t}</p></section>' if not t.startswith('<div') else f'<section><h2>{h}</h2>{t}</section>' for h, t in notes)
                + f'<section><h2>Questions</h2>{faqh(faq)}</section>'
                + '<p class="fine src">Prices are live while this page is open and are indicative valuations, not offers. Tax rules: checked ' + CHECKED + '; check the current rules before you rely on them. Compare with the <a href="/gold-rate-dubai">Dubai gold rate</a> and the <a href="/gold-price-history">daily price history</a>.</p></main>'
                + cfg({'cur': cur, 'big': ['24', .999, 1], 'rows': KROWS, 'units': units, 'est': ex.get('est')}))
        desc = f'Today’s gold rate in {place} per gram for 24, 22, 21 and 18 karat in {cur}, live from the international spot price, with local tax rules and buying tips.'
        open(os.path.join(PUB, path[1:] + '.html'), 'w').write(page(path, f'Gold rate in {place} today: 24K, 22K, 21K and 18K · Gold Souk'.replace('in the UK today', 'in the UK today'), desc, body,
            ld=[FAQ_LD(faq), crumbs(('Gold Souk', '/'), ('Gold rates', '/gold-rates'), (f'{name[0].upper() + name[1:]}', path))], scripts=LIVE_JS))
        urls.append(path); links.append((path, place, cur))
    # hub
    body = ('<div class="hero g"><span class="k cap">Live</span><h1>Gold rates around the world</h1><p class="lead">Today’s gold price per gram in the currency of each great gold market, from the same live international price.</p></div><main class="g wide">'
            + '<div class="kc">' + ''.join(f'<article><h3><a href="{p}">{pl[0].upper() + pl[1:]}</a></h3><dl><dt>Currency</dt><dd>{c}</dd></dl></article>' for p, pl, c in [('/gold-rate-dubai', 'Dubai', 'AED')] + links) + '</div>'
            + '<section><h2>By karat</h2><p>' + ' · '.join(f'<a href="/{k}-gold-price">{n} gold price</a>' for k, n, *_ in KARATS) + '</p></section></main>')
    open(os.path.join(PUB, 'gold-rates.html'), 'w').write(page('/gold-rates', 'Gold rates today by country · Gold Souk',
        'Live gold rates per gram for the UAE, Saudi Arabia, Qatar, Oman, Bahrain, India, the UK, Singapore, Hong Kong and Turkey, in local currency.', body, ld=[crumbs(('Gold Souk', '/'), ('Gold rates', '/gold-rates'))]))
    urls.append('/gold-rates')


def build_karats(urls):
    for k, name, f, stamp, about in KARATS:
        path = f'/{k}-gold-price'
        units = [('Per gram', 1), ('Per tola', TOLA), ('Per ounce', 31.1035)]
        rows = [[name + ' (' + stamp + ')', f]]
        faq = [(f'What does {stamp} mean on gold?', f'{stamp} is the purity in parts per thousand: {stamp} parts of every 1,000 are gold, which is {name}.'),
               (f'Why does a shop charge more than the {name} price here?', 'This page shows the value of the gold itself. A shop adds a making charge for the work and, in most countries, a sales tax such as VAT or GST. Our <a href="/fair-price-check">fair-price check</a> splits a quote into its parts.'),
               (f'How do I check a piece is really {name}?', f'Look for the {stamp} stamp and the shop’s mark, ask for an invoice that states the karat and weight, and ask for an XRF test if in doubt. See our <a href="/guides/hallmarks">hallmark guide</a>.')]
        body = (HERO('Live', f'{name[0].upper() + name[1:]} gold price today', 'Per gram, in', pick=True) + '<main class="g wide">'
                + f'<section><h2>{name[0].upper() + name[1:]} gold today</h2><p>The value of the gold in {name} jewellery or bullion, before any making charge or tax.</p>{table(units)}</section>'
                + f'<section><h2>What {name} means</h2><p>{about} The stamp is <strong>{stamp}</strong>.</p><p>Other purities: ' + ' · '.join(f'<a href="/{kk}-gold-price">{nn}</a>' for kk, nn, *_ in KARATS if kk != k) + '. All four on one page: the <a href="/gold-rate-dubai">Dubai gold rate</a>.</p></section>'
                + f'<section><h2>Questions</h2>{faqh(faq)}</section><p class="fine src">Live while this page is open; indicative valuations, not offers. See <a href="/how-we-check-prices">how we check prices</a>.</p></main>'
                + cfg({'cur': 'USD', 'pick': True, 'big': [k, f, 1], 'rows': rows, 'units': units}))
        open(os.path.join(PUB, path[1:] + '.html'), 'w').write(page(path, f'{name[0].upper() + name[1:]} gold price today per gram, tola and ounce · Gold Souk',
            f'Live {name} ({stamp}) gold price per gram, per tola and per ounce in your currency, what {name} means and how to check it before you buy.', body,
            ld=[FAQ_LD(faq), crumbs(('Gold Souk', '/'), ('Gold rates', '/gold-rates'), (f'{name} gold', path))], scripts=LIVE_JS))
        urls.append(path)


def build_customs(urls):
    faq = [('How much gold jewellery can I take from Dubai to India duty free?', 'Under India’s Baggage Rules, 2026 (in force since 2 February 2026), a resident or tourist of Indian origin who has lived abroad for more than one year may bring jewellery up to 40 grams (female passengers) or 20 grams (other passengers) duty free in bona fide baggage. There is no longer a rupee value cap.'),
           ('Can I bring gold coins or bars into India duty free?', 'No. Gold in any form other than jewellery is excluded from the free allowances and must be declared; duty is payable.'),
           ('Do I have to declare gold when leaving or entering the UAE?', 'Passengers aged 18 or over must declare cash, precious metals, jewellery and precious stones worth more than AED 60,000 in total, when arriving or departing. Declarations can be made online through the Afseh platform.'),
           ('What is the UK allowance for jewellery bought abroad?', 'New goods, including jewellery, count towards the £390 personal allowance (£270 by private plane or boat). If you go over it, tax and duty are due on the full value of the goods, not just the excess. Declare them in the red channel or online.')]
    body = f"""<div class="hero g"><span class="k cap">Travel</span><h1>Taking gold home: customs allowances</h1><p class="lead">What you can carry duty free when you fly home with gold from Dubai or another souk, for India, the UK and the UAE itself.</p><p class="fine">Checked {CHECKED} against official sources. Rules change: confirm with the customs authority before you travel.</p></div>
<main class="g wide"><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:18px"><article style="background:#fff;border:1px solid var(--line);padding:22px"><h3 style="margin:0 0 10px;font-size:22px"><img class="fl" src="/flags/in.svg" alt="" width="22" height="16" style="margin-right:10px">India</h3><p style="margin:0"><strong>Duty-free jewellery:</strong> 40 g (female passengers) or 20 g (others), for those of Indian origin who have lived abroad for more than one year. No value cap since 2 February 2026.</p><p style="margin:10px 0 0"><strong>Bars and coins:</strong> No free allowance. Declare and pay duty; eligible passengers may import up to 1 kg duty-paid.</p><p style="margin:10px 0 0"><strong>Declare:</strong> Anything above the allowance, and all bars and coins.</p></article><article style="background:#fff;border:1px solid var(--line);padding:22px"><h3 style="margin:0 0 10px;font-size:22px"><img class="fl" src="/flags/gb.svg" alt="" width="22" height="16" style="margin-right:10px">United Kingdom</h3><p style="margin:0"><strong>Duty-free jewellery:</strong> Counts towards the £390 allowance for all goods bought abroad.</p><p style="margin:10px 0 0"><strong>Bars and coins:</strong> Investment gold is exempt from VAT, but it counts towards the allowance like any other goods.</p><p style="margin:10px 0 0"><strong>Declare:</strong> Goods over £390: duty and VAT on the full value.</p></article><article style="background:#fff;border:1px solid var(--line);padding:22px"><h3 style="margin:0 0 10px;font-size:22px"><img class="fl" src="/flags/ae.svg" alt="" width="22" height="16" style="margin-right:10px">United Arab Emirates</h3><p style="margin:0"><strong>Duty-free jewellery:</strong> Personal gifts and goods up to AED 3,000 duty free on arrival.</p><p style="margin:10px 0 0"><strong>Bars and coins:</strong> No limit on buying, but see the declaration rule.</p><p style="margin:10px 0 0"><strong>Declare:</strong> Cash, precious metals and jewellery worth more than AED 60,000 in total, arriving or leaving (passengers aged 18 or over).</p></article></div>
<section><h2>India in detail</h2><p>India’s Baggage Rules, 2026 (Notification 14/2026-Customs (N.T.), in force from 2 February 2026) replaced the old allowance of 20 grams worth up to ₹50,000 for men and 40 grams worth up to ₹1 lakh for women with a weight-only limit: <strong>40 grams of jewellery for a female passenger and 20 grams for any other passenger</strong>, provided you are a resident or tourist of Indian origin who has lived abroad for more than one year. It covers jewellery in bona fide baggage only; coins, bars and biscuits get no free allowance.</p><p>Since 13 May 2026 India’s import duty on gold is 15% (10% basic customs duty plus 5% agriculture cess). Carry the shop’s invoice showing weight, karat and value, and use the red channel for anything you need to declare.</p></section>
<section><h2>United Kingdom in detail</h2><p>Arriving in Great Britain from outside the UK, you can bring goods worth up to £390 without paying tax or duty. Above that, tax and duty are charged on the total value, not just the excess. Jewellery carries import VAT at 20% plus any customs duty. Gold that meets HMRC’s definition of investment gold is exempt from VAT.</p></section>
<section><h2>Leaving or entering the UAE</h2><p>Passengers aged 18 or over arriving in or leaving the UAE must declare cash, precious metals, jewellery or precious stones worth more than AED 60,000 (or the equivalent). Declarations can be made in advance through the Afseh platform from the Federal Authority for Identity, Citizenship, Customs and Port Security. Keep your invoices: they help with both the declaration and any <a href="/uae-vat-refund-gold">VAT refund</a>.</p></section>
<section><h2>Questions</h2>{faqh(faq)}</section>
<p class="fine src">Sources: <a href="https://www.indiabudget.gov.in/doc/cen/cus1426.pdf">Baggage Rules, 2026 (Government of India)</a>; <a href="https://pib.gov.in/PressReleasePage.aspx?PRID=2222384">Press Information Bureau, 2 February 2026</a>; <a href="https://www.gov.uk/duty-free-goods/arriving-in-Great-Britain">GOV.UK: bringing goods into the UK</a>; <a href="https://www.gov.uk/government/publications/vat-notice-70121-gold">HMRC VAT Notice 701/21</a>; <a href="https://u.ae/en/information-and-services/finance-and-investment/taxation/clearing-the-customs-and-paying-customs-duty">UAE Government portal: customs clearance</a>; <a href="https://www.dubaicustoms.gov.ae/en/OpenData/Publications/PassengerCustomsGuide.pdf">Dubai Customs passenger guide</a>. General information, not legal advice; Gold Souk accepts no liability for decisions made on it.</p></main>"""
    open(os.path.join(PUB, 'gold-customs-allowance.html'), 'w').write(page('/gold-customs-allowance', 'How much gold can I take home? Customs allowances · Gold Souk',
        'Duty-free gold allowances when flying home from Dubai: India’s 40 g and 20 g limits, the UK £390 allowance and the UAE AED 60,000 declaration rule.', body,
        ld=[FAQ_LD(faq), crumbs(('Gold Souk', '/'), ('Customs allowances', '/gold-customs-allowance'))]))
    urls.append('/gold-customs-allowance')


def build_vat(urls):
    faq = [('Can tourists get VAT back on gold in Dubai?', 'Yes, on jewellery bought from a shop that belongs to the UAE tax refund scheme for tourists, run by Planet for the Federal Tax Authority. The minimum is AED 250 per invoice.'),
           ('How much of the VAT do I get back?', 'The scheme refunds 87% of the VAT paid, less a fixed fee for each tax-free tag (AED 3.60 since 12 July 2026, under FTA Decision No. 11 of 2026). On a VAT-inclusive price that is a little over 4% of what you paid.'),
           ('Is there VAT on gold bars in the UAE?', 'Investment gold of 99% purity or more is zero-rated, so there is no VAT to reclaim. Jewellery carries 5% VAT on the whole invoice, making charge included.'),
           ('When must I validate the refund?', 'At a Planet kiosk or desk at the airport or port when you leave the UAE, within 90 days of purchase, with your passport, the goods and the invoices.')]
    body = f"""<div class="hero g"><span class="k cap">Visitors</span><h1>The UAE VAT refund on gold, step by step</h1><p class="lead">Jewellery in the UAE carries 5% VAT. Visitors can reclaim most of it when they leave. Here is how.</p><p class="fine">Checked {CHECKED}. The fee and percentage are set by the Federal Tax Authority and can change.</p></div>
<main class="g"><div class="checks"><h2>Five steps</h2><ol><li>Buy from a shop in the tax refund scheme (look for the Planet tax-free sign) and spend at least AED 250 on one invoice.</li><li>Show your original passport at the till and ask for a tax-free tag on your invoice.</li><li>Keep the goods with you, unused, with the invoices.</li><li>Before check-in or before passport control, validate the tags at a Planet kiosk or desk at the airport or port, within 90 days of purchase.</li><li>Choose your refund: to a card, or in cash up to the scheme’s limit.</li></ol></div>
<section><h2>What you get back</h2><p>The refund is 87% of the VAT paid, less a fixed fee for each tax-free tag: AED 3.60 since 12 July 2026. On a piece costing AED 10,500 including VAT, the VAT is AED 500; 87% of it is AED 435, and the refund is AED 431.40 after the fee.</p></section>
<section><h2>What VAT applies to</h2><p>VAT is charged at 5% on the whole jewellery invoice: the gold value and the making charge. Investment gold of 99% purity or more is zero-rated, so a bar or coin carries no VAT to reclaim. Ask for the gold value, making charge and VAT on separate lines; our <a href="/fair-price-check">fair-price check</a> shows how they add up.</p></section>
<section><h2>Questions</h2>{faqh(faq)}</section>
<p class="fine src">Sources: <a href="https://tax.gov.ae/en/services/vat.refund.for.tourists.aspx">Federal Tax Authority: VAT refund for tourists</a>; <a href="https://tax.gov.ae/Datafolder/Files/eservices/Guide%20to%20Tax%20Free%20Shopping-LF-v1-en.pdf">FTA guide to tax-free shopping</a>; FTA Decision No. 11 of 2026. General information, not tax advice; Gold Souk accepts no liability for decisions made on it.</p></main>"""
    open(os.path.join(PUB, 'uae-vat-refund-gold.html'), 'w').write(page('/uae-vat-refund-gold', 'UAE VAT refund on gold for tourists: how to claim · Gold Souk',
        'How visitors reclaim UAE VAT on gold jewellery: the AED 250 minimum, 87% refund less a fixed fee, airport validation within 90 days, and why gold bars carry no VAT.', body,
        ld=[FAQ_LD(faq), {"@context": "https://schema.org", "@type": "HowTo", "name": "Claim the UAE VAT refund on gold jewellery", "step": [{"@type": "HowToStep", "text": t} for t in ['Buy from a shop in the tax refund scheme and spend at least AED 250 on one invoice.', 'Show your passport and ask for a tax-free tag.', 'Keep the goods and invoices with you.', 'Validate the tags at a Planet kiosk at the airport within 90 days of purchase.', 'Choose a card or cash refund.']]},
            crumbs(('Gold Souk', '/'), ('UAE VAT refund', '/uae-vat-refund-gold'))]))
    urls.append('/uae-vat-refund-gold')


SOUK_SLUG = {'Dubai': 'dubai', 'Istanbul': 'istanbul', 'Mumbai': 'mumbai', 'London': 'london', 'Antwerp': 'antwerp', 'Hong Kong': 'hong-kong', 'Singapore': 'singapore'}
SOUK_IMG = {'Dubai': ['dubaie-1', 'dubaie-2', 'dubaie-3'], 'Istanbul': ['istanbul-1', 'istanbul-2'], 'London': ['london-3', 'london-4', 'london-2'], 'Antwerp': ['antwerp-1', 'antwerp-2', 'antwerp-3'],
            'Hong Kong': ['hongkong-1', 'hongkong-2', 'hongkong-3'], 'Singapore': ['singapore-2', 'singapore-1'], 'Mumbai': []}
SOUK_RATE = {'Dubai': '/gold-rate-dubai', 'Istanbul': '/gold-rate-turkey', 'Mumbai': '/gold-rate-india', 'London': '/gold-rate-uk', 'Hong Kong': '/gold-rate-hong-kong', 'Singapore': '/gold-rate-singapore', 'Antwerp': '/gold-rates'}


def build_souks(urls):
    cities = json.load(open(os.path.join(os.path.dirname(__file__), 'souks.json')))
    cards = []
    for c in cities:
        city, place = c[0], c[1]; slug = SOUK_SLUG[city]; path = f'/souks/{slug}'
        imgs = ''.join(f'<img src="/images/cm/{g}-800.webp" alt="{html.escape(place)}" loading="lazy" style="width:100%;aspect-ratio:4/3;object-fit:cover">' for g in SOUK_IMG.get(city, []))
        secs = ''.join(f'<section><h2>{p[0]}</h2><p>{p[1]}</p></section>' for p in c[2:6])
        body = (f'<div class="hero g"><span class="k cap">The souks</span><h1>{html.escape(city)}: {html.escape(place)}</h1><p class="lead">How to find it, how to buy, and what to check before you pay.</p></div><main class="g wide">'
                + (f'<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin-bottom:28px">{imgs}</div>' if imgs else '')
                + secs + f'<p><a class="btn" href="{SOUK_RATE[city]}">Today’s gold rate</a> &nbsp; <a href="/guides/visitors">Visitors’ guide</a> · <a href="/souk-etiquette">Souk etiquette</a></p>'
                + '<p class="fine src">Photographs from Wikimedia Commons, credited on <a href="/credits">sources and credits</a>.</p></main>')
        # whole sentences only, 70 to 160 characters (review of 11 December 2026: no cut-off words in search snippets)
        sents = re.split(r'(?<=[.!?])\s+', re.sub('<[^>]+>', '', ' '.join(p[1] for p in c[2:6])))
        desc = ''
        for sn in sents:
            if len((desc + ' ' + sn).strip()) > 160:
                break
            desc = (desc + ' ' + sn).strip()
        if len(desc) < 70:
            desc = f'{place}, {city}: how to find it, how to buy, and what to check before you pay for gold. An independent Gold Souk guide.'
        open(os.path.join(PUB, 'souks', slug + '.html'), 'w').write(page(path, f'{city} gold souk guide: {place} · Gold Souk', desc, body,
            ld=[{"@context": "https://schema.org", "@type": "TouristAttraction", "name": place, "address": {"@type": "PostalAddress", "addressLocality": city}, "description": desc}, crumbs(('Gold Souk', '/'), ('The souks', '/souks/'), (city, path))]))
        urls.append(path); cards.append((path, city, place))
    body = ('<div class="hero g"><span class="k cap">The souks</span><h1>The great gold souks</h1><p class="lead">Where to buy gold, from Deira to the Grand Bazaar, and how each market works.</p></div><main class="g wide"><div class="kc">'
            + ''.join(f'<article><h3><a href="{p}">{c}</a></h3><dl><dd>{html.escape(pl)}</dd></dl></article>' for p, c, pl in cards) + '</div></main>')
    open(os.path.join(PUB, 'souks', 'index.html'), 'w').write(page('/souks/', 'The great gold souks: Dubai, Istanbul, Mumbai, London and more · Gold Souk',
        'Guides to the world’s great gold markets: Deira Gold Souk, the Grand Bazaar, Zaveri Bazaar, Hatton Garden, Antwerp, Hong Kong and Singapore.', body, ld=[crumbs(('Gold Souk', '/'), ('The souks', '/souks/'))]))
    urls.append('/souks/')


def build_standards(urls):
    body = f"""<div class="hero g"><span class="k cap">Method</span><h1>How we check prices</h1><p class="lead">Every price on Gold Souk is worked out the same way, from named sources, with the time it was taken.</p></div>
<main class="g"><section><h2>The gold price</h2><p>We take the international spot price of gold in US dollars per troy ounce from <a href="https://gold-api.com">gold-api.com</a>. Pages that show a live price fetch it in your browser and refresh it while the page is open. Each morning we also record the price, with that day’s exchange rates, in our <a href="/gold-price-history">daily history</a>.</p></section>
<section><h2>From ounce to gram and karat</h2><p>One troy ounce is 31.1035 grams. The value of a gram of gold of a given karat is the spot price per gram times its purity: 0.999 for 24 karat, 0.916 for 22, 0.875 for 21 and 0.75 for 18. A tola is 11.6638 grams and a Hong Kong tael about 37.43 grams.</p></section>
<section><h2>Currencies</h2><p>Euro, pound, rupee and other rates come from the European Central Bank via Frankfurter, refreshed hourly. Currencies with a fixed peg to the US dollar are shown at the peg: UAE dirham 3.6725, Saudi riyal 3.75, Qatari riyal 3.64, Bahraini dinar 0.376 and Omani rial 0.3845.</p></section>
<section><h2>What our prices are not</h2><p>A spot value is the value of the metal. It is not a shop’s selling price, which adds the shop’s margin, a making charge and local taxes, and it is not an offer by Gold Souk to buy or sell. Gold prices are live and change all the time.</p></section>
<section><h2>Changes since yesterday</h2><p>We show a change only when the earlier price comes from our own stored record, never from memory or an estimate.</p></section></main>"""
    open(os.path.join(PUB, 'how-we-check-prices.html'), 'w').write(page('/how-we-check-prices', 'How we check gold prices: sources and method · Gold Souk',
        'Where Gold Souk’s gold prices come from, how we convert ounces to grams and karats, which exchange rates we use and what a spot value is not.', body, ld=[crumbs(('Gold Souk', '/'), ('How we check prices', '/how-we-check-prices'))]))
    urls.append('/how-we-check-prices')
    body = """<div class="hero g"><span class="k cap">Standards</span><h1>Editorial standards</h1><p class="lead">Gold Souk is an independent guide. These are the rules we write by.</p></div>
<main class="g"><section><h2>Independence</h2><p>We do not buy or sell gold, jewellery or watches. No dealer can pay to be reviewed, recommended or verified, and commercial relationships never influence our checks. If we ever carry advertising, sponsorship or affiliate links, each will be labelled where you see it, and none will appear on price pages, the fair-price check or the buying guides.</p></section>
<section><h2>Accuracy</h2><p>Every price states its source and the time it was taken. Every figure in a guide or report comes from a named source, with the date we checked it. We never invent prices, quotes, statistics or news, and we do not present forecasts as facts.</p></section>
<section><h2>Sources</h2><p>We prefer primary sources: the World Gold Council, the LBMA, central banks, customs and tax authorities, and official announcements. Our sources are listed on each page and on <a href="/credits">sources and credits</a>.</p></section>
<section><h2>Photographs</h2><p>We use our own photographs or ones licensed for reuse, credited by name. A photograph that illustrates rather than shows the exact object is labelled.</p></section>
<section><h2>Corrections</h2><p>Tell us at <a href="mailto:info@goldsouk.com">info@goldsouk.com</a>. We correct errors promptly and note significant corrections on the page.</p></section>
<section><h2>Not advice</h2><p>Our content is general information, not financial, tax or legal advice, and Gold Souk accepts no liability for decisions made on it.</p></section></main>"""
    open(os.path.join(PUB, 'editorial-standards.html'), 'w').write(page('/editorial-standards', 'Editorial standards: independence, accuracy, corrections · Gold Souk',
        'How Gold Souk stays independent and accurate: no paid reviews, named sources for every figure, labelled photographs and a clear corrections policy.', body, ld=[crumbs(('Gold Souk', '/'), ('Editorial standards', '/editorial-standards'))]))
    urls.append('/editorial-standards')


def build_letter(urls):
    body = """<div class="hero g"><span class="k cap">The letter</span><h1>The Gold Souk letter</h1><p class="lead">One short email every Sunday: the week’s gold price in your currency, what moved it, and one thing worth knowing before you buy.</p></div>
<main class="g"><section><h2>What you get</h2><ul><li>The gold price per gram for 24, 22, 21 and 18 karat, with the change over the week.</li><li>The week’s gold news in plain words, with sources.</li><li>One practical tip for buying in the souks: a hallmark, a making charge, a customs rule.</li></ul><p>No advertising. Unsubscribe in one click. We use your email only to send the letter; see our <a href="/privacy">privacy notice</a>.</p></section>
<section><h2>Price alerts</h2><p>Want an email when gold crosses a price you choose? Set a <a href="/#alerts">price alert</a> on the home page.</p></section></main>"""
    open(os.path.join(PUB, 'letter.html'), 'w').write(page('/letter', 'The Gold Souk letter: the gold price every Sunday · Gold Souk',
        'A free weekly email: the gold price per gram by karat, the week’s gold news with sources, and one practical tip for buying in the souks.', body, ld=[crumbs(('Gold Souk', '/'), ('The letter', '/letter'))]))
    urls.append('/letter')


def build_hindi(urls):
    path = '/hi/gold-rate-india'
    units = [('प्रति ग्राम', 1), ('10 ग्राम', 10), ('प्रति तोला', TOLA)]
    rows = [['24 कैरेट (999)', .999], ['22 कैरेट (916)', .916], ['18 कैरेट (750)', .75]]
    body = ('<div class="hero g"><span class="k cap">लाइव</span><h1>आज भारत में सोने का भाव</h1><p class="cap" style="margin:22px 0 0;color:var(--mute)">24 कैरेट, प्रति ग्राम, रुपये में</p><span class="big" id="big">…</span><p class="fine" id="when" style="max-width:42em;margin:12px auto 0">लाइव भाव लोड हो रहा है।</p></div><main class="g wide">'
            + '<section><h2>कैरेट के अनुसार भाव</h2><p>यह अंतरराष्ट्रीय स्पॉट मूल्य है, यानी केवल सोने की कीमत, दुकान के मार्जिन, मेकिंग चार्ज या टैक्स के बिना।</p>'
            + '<div style="overflow-x:auto"><table class="t" style="min-width:420px"><thead><tr><th>कैरेट</th>' + ''.join(f'<th class="num">{u}</th>' for u, _ in units) + '</tr></thead><tbody id="rows"></tbody></table></div></section>'
            + '<section><h2>भारत में सोना महँगा क्यों है</h2><p>13 मई 2026 से सोने के आयात पर 15% शुल्क लगता है (10% मूल सीमा शुल्क और 5% कृषि उपकर), और खरीद पर 3% जीएसटी। आभूषण पर मेकिंग चार्ज भी लगता है, जिस पर 5% जीएसटी है।</p></section>'
            + '<section><h2>खरीदने से पहले</h2><p>बीआईएस हॉलमार्क और छह अंकों का एचयूआईडी कोड ज़रूर देखें। बिल में सोने का मूल्य, मेकिंग चार्ज और जीएसटी अलग-अलग लिखवाएँ।</p></section>'
            + '<section><h2>विदेश से सोना लाना</h2><p>बैगेज नियम 2026 के अनुसार, एक वर्ष से अधिक विदेश में रहे भारतीय मूल के यात्री 40 ग्राम (महिला यात्री) या 20 ग्राम (अन्य यात्री) तक के आभूषण बिना शुल्क ला सकते हैं। सिक्के और बार इस छूट में शामिल नहीं हैं। <a href="/gold-customs-allowance">अंग्रेज़ी में पूरी जानकारी</a>।</p></section>'
            + '<p class="fine src">भाव सांकेतिक हैं, कोई प्रस्ताव नहीं। स्रोत: gold-api.com, यूरोपियन सेंट्रल बैंक। <a href="/gold-rate-india">English</a></p></main>'
            + cfg({'cur': 'INR', 'big': ['24', .999, 1], 'rows': rows, 'units': units}))
    out = page(path, 'आज भारत में सोने का भाव: 24, 22 और 18 कैरेट · Gold Souk', 'आज भारत में सोने का लाइव भाव प्रति ग्राम, 10 ग्राम और तोला, 24, 22 और 18 कैरेट के लिए, आयात शुल्क और जीएसटी की जानकारी के साथ।', body, scripts=LIVE_JS)
    out = out.replace('<html lang="en-GB">', '<html lang="hi">', 1).replace('</head>', f'<link rel="alternate" hreflang="hi" href="{SITE}{path}"><link rel="alternate" hreflang="en" href="{SITE}/gold-rate-india"></head>', 1)
    out = out.replace("'Live prices are unavailable just now. Please try again in a moment.'", "'लाइव भाव अभी उपलब्ध नहीं है। कृपया थोड़ी देर बाद फिर कोशिश करें।'")
    os.makedirs(os.path.join(PUB, 'hi'), exist_ok=True)
    open(os.path.join(PUB, 'hi', 'gold-rate-india.html'), 'w').write(out)
    urls.append(path)
    # English India page links to the Hindi one
    p = os.path.join(PUB, 'gold-rate-india.html'); s = open(p).read()
    s = s.replace('</head>', f'<link rel="alternate" hreflang="en" href="{SITE}/gold-rate-india"><link rel="alternate" hreflang="hi" href="{SITE}{path}"></head>', 1).replace('<main class="g wide">', '<main class="g wide"><p class="fine" style="text-align:center"><a href="/hi/gold-rate-india" lang="hi">यह पेज हिंदी में</a></p>', 1)
    open(p, 'w').write(s)


def build_all(urls):
    os.makedirs(os.path.join(PUB, 'souks'), exist_ok=True)
    build_countries(urls); build_karats(urls); build_customs(urls); build_vat(urls); build_souks(urls); build_standards(urls); build_letter(urls); build_hindi(urls)
