"""More tools: unit converter, resale value, "is gold cheaper in Dubai?", souk map, and Ask Gold Souk.
Called from build_pages.main()."""
import os
import build_pages as B

LIVE = """const OZ=31.1035,KF={24:.999,22:.916,21:.875,18:.75},PEG={USD:1,AED:3.6725,SAR:3.75,QAR:3.64,BHD:.376,OMR:.3845};
const $=id=>document.getElementById(id);let rates=Object.assign({},PEG),spot=null,at=null;
const live=async()=>{try{const [d,fx]=await Promise.all([fetch('https://api.gold-api.com/price/XAU',{cache:'no-store'}).then(r=>r.json()),fetch('https://api.frankfurter.app/latest?from=USD').then(r=>r.json()).catch(()=>null)]);
if(d.price>0){spot=d.price;at=d.updatedAt}if(fx&&fx.rates)for(const k in fx.rates)if(!PEG[k])rates[k]=fx.rates[k];}catch(e){}
if(!spot){try{const h=await fetch('/data/prices.json').then(r=>r.json());const l=h[h.length-1];spot=l.xau;at=l.taken_utc+'Z';for(const k of['eur','gbp','inr','php'])if(l[k])rates[k.toUpperCase()]=l[k]}catch(e){}}};
const fmt=(v,c)=>new Intl.NumberFormat('en-GB',{style:'currency',currency:c,currencyDisplay:'code',maximumFractionDigits:2}).format(v);
const stamp=()=>spot?`Spot gold US$${spot.toLocaleString('en-US',{maximumFractionDigits:2})} an ounce at ${new Date(at).toLocaleString('en-GB',{day:'numeric',month:'long',year:'numeric',hour:'2-digit',minute:'2-digit',timeZone:'Asia/Dubai'})} Dubai time, from gold-api.com. Exchange rates from the European Central Bank via Frankfurter; Gulf currencies at their dollar pegs.`:'Live prices are unavailable just now.';
const CUR=['AED','USD','EUR','GBP','INR','HKD','SGD','SAR','QAR','TRY','CNY','PHP'];"""

INP = 'style="font:inherit;width:100%;padding:10px;border:1px solid var(--line)"'
GRID = 'style="display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:14px 20px;margin:10px 0 18px"'
KSEL = '<select id="k" style="width:100%"><option value="24">24 karat · 999</option><option value="22" selected>22 karat · 916</option><option value="21">21 karat · 875</option><option value="18">18 karat · 750</option></select>'
NOTE = '<p class="fine src">For information only, not financial advice. Gold Souk is independent and does not sell gold. Nothing you enter is stored.</p>'


def write(urls, path, title, desc, body, js, ld_extra=None, current=''):
    ld = [B.crumbs(('Gold Souk', '/'), (title.split(' · ')[0].split(':')[0], path))] + (ld_extra or [])
    open(os.path.join(B.PUB, path.strip('/') + '.html'), 'w').write(B.page(path, title, desc, body, ld=ld, scripts=f'<script>(async()=>{{{LIVE}\n{js}}})();</script>' if js else '', current=current))
    urls.append(path)


def converter(urls):
    body = f"""<div class="hero g"><span class="k cap">Free tool</span><h1>Gold unit converter</h1><p class="lead">Grams, tolas, taels and troy ounces side by side, with the live value of the gold.</p></div>
<main class="g"><section><h2>Convert</h2><div {GRID}>
<label class="cap">Amount<br><input id="n" type="number" min="0" step="any" value="1" inputmode="decimal" {INP}></label>
<label class="cap">Unit<br><select id="u" style="width:100%"><option value="11.6638">Tola</option><option value="1">Gram</option><option value="31.1035">Troy ounce</option><option value="37.429">Tael (Hong Kong)</option><option value="1000">Kilogram</option></select></label>
<label class="cap">Purity<br>{KSEL}</label><label class="cap">Currency<br><select id="c" style="width:100%"></select></label></div>
<div class="t" id="out" aria-live="polite"></div><p class="fine" id="src"></p></section>
<section><h2>The units</h2><table class="t"><thead><tr><th>Unit</th><th class="num">Grams</th><th>Where it is used</th></tr></thead><tbody>
<tr><td>Tola</td><td class="num">11.6638</td><td>The Gulf, India and Pakistan. The 10-tola bar is a common Dubai size.</td></tr>
<tr><td>Troy ounce</td><td class="num">31.1035</td><td>International spot prices and bullion.</td></tr>
<tr><td>Tael</td><td class="num">37.429</td><td>Hong Kong gold trading (the Chinese Gold and Silver Exchange tael).</td></tr></tbody></table></section>{NOTE}</main>"""
    js = """$('c').innerHTML=CUR.map(c=>`<option>${c}</option>`).join('');await live();
const U=[['Grams',1],['Tolas',11.6638],['Troy ounces',31.1035],['Taels',37.429]];
const run=()=>{const g=(+$('n').value||0)*(+$('u').value),k=+$('k').value,c=$('c').value,r=rates[c];
$('out').innerHTML=U.map(([n,f])=>`<div class="row"><span>${n}</span><span>${(g/f).toLocaleString('en-GB',{maximumFractionDigits:4})}</span></div>`).join('')+(spot&&r?`<div class="row"><span>Value of ${k} karat gold</span><span>${fmt(spot/OZ*KF[k]*r*g,c)}</span></div>`:'');$('src').textContent=stamp()};
['n','u','k','c'].forEach(i=>$(i).addEventListener('input',run));run();"""
    write(urls, '/gold-unit-converter', 'Gold unit converter: tola, gram, tael and ounce · Gold Souk',
          'Convert gold between tolas, grams, taels and troy ounces, with the live value per karat in dirhams, rupees, dollars and more.', body, js)


def resale(urls):
    body = f"""<div class="hero g"><span class="k cap">Free tool</span><h1>What is my gold worth if I sell it?</h1><p class="lead">A buyer pays for the gold, not the workmanship. See the value of the metal in your piece today, and how much of what you paid was making charge.</p></div>
<main class="g"><section><h2>Your piece</h2><div {GRID}>
<label class="cap">Weight, grams<br><input id="w" type="number" min="0" step="0.01" value="20" inputmode="decimal" {INP}></label>
<label class="cap">Purity stamp<br>{KSEL}</label><label class="cap">Currency<br><select id="c" style="width:100%"></select></label>
<label class="cap">Price you paid (optional)<br><input id="p" type="number" min="0" step="1" inputmode="decimal" {INP}></label>
<label class="cap">Buyer's deduction, %<br><input id="d" type="number" min="0" max="50" step="0.5" value="0" inputmode="decimal" {INP}></label></div>
<div id="out" aria-live="polite"></div><p class="fine" id="src"></p></section>
<div class="checks"><h2>Before you sell</h2><ol><li>Ask the buyer to weigh the piece in front of you and to test the purity.</li><li>Ask what deduction they make from the day's rate, as a percentage, and put it in the box above.</li><li>Get offers from more than one buyer.</li><li>Stones are usually weighed out and paid for separately, if at all.</li></ol></div>{NOTE}</main>"""
    js = """$('c').innerHTML=CUR.map(c=>`<option>${c}</option>`).join('');await live();
const run=()=>{const w=+$('w').value,k=+$('k').value,c=$('c').value,r=rates[c],p=+$('p').value,d=+$('d').value||0;$('src').textContent=stamp();
if(!spot||!r||!(w>0)){$('out').innerHTML='<p class="fine">Enter the weight.</p>';return}
const g=spot/OZ*KF[k]*r*w,net=g*(1-d/100);const row=(a,b)=>`<div class="row"><span>${a}</span><span>${b}</span></div>`;
$('out').innerHTML=`<p class="cap" style="color:var(--mute)">Value of the gold today</p><span class="big">${fmt(g,c)}</span><div class="t">${d?row(`After a ${d}% deduction`,fmt(net,c)):''}${p>0?row('You paid',fmt(p,c))+row(p>net?'Difference: making charge, tax and price change':'Gain since you bought',fmt(Math.abs(p-net),c)):''}</div>`};
['w','k','c','p','d'].forEach(i=>$(i).addEventListener('input',run));run();"""
    write(urls, '/gold-resale-value', 'Gold resale value calculator: what is my gold worth? · Gold Souk',
          'Work out what a gold piece is worth if you sell it today: the live value of the metal by weight and karat, the buyer’s deduction and the making charge you will not get back.', body, js)


def cheaper(urls):
    body = """<div class="hero g"><span class="k cap">Comparison</span><h1>Is gold cheaper in Dubai?</h1><p class="lead">The gold itself costs the same everywhere: it trades at one world price. What changes is the tax on top. Here is today’s 22 karat value per gram with each country’s tax on the metal.</p></div>
<main class="g wide"><section><h2>22 karat, per gram, with tax on the metal</h2><table class="t"><thead><tr><th>Where</th><th class="num">Local</th><th class="num">US$</th></tr></thead><tbody id="rows"></tbody></table><p class="fine" id="src"></p></section>
<section><h2>What the table leaves out</h2><p>Making charges, dealer margins and local premiums are not included, and they often matter more than tax. India’s posted retail rates already include the import duty; the figure here shows its effect on the metal alone. A visitor in Dubai who reclaims VAT at departure gets most, not all, of the 5% back, because a processing fee is deducted.</p>
<p>Use the <a href="/fair-price-check">fair-price check</a> to see the making charge in a real quote.</p></section>
<p class="fine src">Taxes as of December 2026: UAE 5% VAT (UAE Federal Tax Authority). India: 15% effective import duty on gold from 13 May 2026, plus 3% GST (reported by Goodreturns and MMTC-PAMP). United Kingdom: 20% VAT on jewellery; investment-grade bars and coins are VAT-free (HMRC). Hong Kong: no VAT or sales tax. For information only, not financial or tax advice. Sources are listed on our <a href="/credits">sources page</a>.</p></main>"""
    js = """await live();const C=[['Dubai, UAE (visitor, after VAT refund)','AED',1.0,'5% VAT, mostly refunded at departure'],['Dubai, UAE (resident)','AED',1.05,'5% VAT'],['India','INR',1.15*1.03,'15% import duty, then 3% GST'],['United Kingdom, jewellery','GBP',1.20,'20% VAT'],['United Kingdom, investment bars and coins','GBP',1.0,'None'],['Hong Kong','HKD',1.0,'None']];
const g=spot?spot/OZ*.916:0;$('src').textContent=stamp();
$('rows').innerHTML=g?C.map(([n,c,t,x])=>{const r=rates[c];return `<tr><td>${n}<br><span class="fine" style="font-family:Jost,sans-serif">${x}</span></td><td class="num">${r?fmt(g*t*r,c):'–'}</td><td class="num">${(g*t).toFixed(2)}</td></tr>`}).join(''):'<tr><td colspan="3">Live prices are unavailable just now.</td></tr>';"""
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": "Is gold cheaper in Dubai?", "inLanguage": "en-GB", "publisher": {"@type": "Organization", "name": "Gold Souk", "url": B.SITE}}]
    write(urls, '/is-gold-cheaper-in-dubai', 'Is gold cheaper in Dubai than India, the UK or Hong Kong? · Gold Souk',
          'Today’s 22 karat gold price per gram in Dubai, India, the UK and Hong Kong, with each country’s tax on the metal. Live, sourced and independent.', body, js, ld)


def souk_map(urls):
    body = """<div class="hero g"><span class="k cap">The souks</span><h1>Dubai Gold Souk: map and getting there</h1><p class="lead">The covered lanes of the Gold Souk are in Deira, on the north side of Dubai Creek.</p></div>
<main class="g wide"><section><h2>Map</h2><iframe title="Map of the Dubai Gold Souk, Deira" src="https://www.openstreetmap.org/export/embed.html?bbox=55.2905%2C25.2655%2C55.3045%2C25.2735&amp;layer=mapnik&amp;marker=25.2697%2C55.2975" style="width:100%;height:440px;border:1px solid var(--line)" loading="lazy"></iframe>
<p class="fine">Map © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors. <a href="https://www.openstreetmap.org/?mlat=25.2697&amp;mlon=55.2975#map=17/25.2697/55.2975">Open a larger map</a>.</p></section>
<section><h2>Getting there</h2><p>From Bur Dubai, the cheapest and most memorable way is the abra, the wooden water taxi across the Creek, to the Deira Old Souk station; the Gold Souk is a short walk inland through the spice souk. Taxis and ride-hailing will drop you at the souk entrance. Check the RTA journey planner for metro and bus routes on the day.</p></section>
<div class="checks"><h2>Take with you</h2><ol><li>Today’s rate per gram for your karat: the <a href="/gold-rate-dubai">Dubai gold rate</a> on your phone.</li><li>Your passport, if you want the VAT refund as a visitor.</li><li>The <a href="/hallmark-card">hallmark pocket card</a>.</li><li>The <a href="/fair-price-check">fair-price check</a>, to test each quote.</li></ol></div>
<p class="fine src">See also our <a href="/guides/visitors">guide to buying as a visitor</a>. Gold Souk is independent and does not sell gold.</p></main>"""
    write(urls, '/dubai-gold-souk-map', 'Dubai Gold Souk map: where it is and how to get there · Gold Souk',
          'Map of the Dubai Gold Souk in Deira, how to get there by abra, taxi or metro, and what to take with you.', body, '')


def ask(urls):
    body = f"""<div class="hero g"><span class="k cap">Ask Gold Souk</span><h1>Ask us about buying gold</h1><p class="lead">A hallmark you cannot read, a quote you are not sure of, a souk you are about to visit. Send us your question; the most useful answers become guides.</p></div>
<main class="g"><section><h2>Your question</h2><form id="askf"><label class="cap">Question<br><textarea name="q" required maxlength="1500" rows="6" {INP}></textarea></label>
<label class="cap" style="display:block;margin-top:14px">Email, if you would like a reply (optional)<br><input name="email" type="email" {INP}></label><input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<p style="margin-top:16px"><button class="btn" type="submit">Send</button></p><p class="fine" id="askm" role="status" aria-live="polite"></p></form>
<p class="fine">We may publish your question without your name or email. We do not give personal investment advice. See our <a href="/privacy">privacy notice</a>.</p></section></main>"""
    js = """document.getElementById('askf').addEventListener('submit',async e=>{e.preventDefault();const f=e.target,b=f.querySelector('button'),m=document.getElementById('askm');b.disabled=true;
try{const r=await fetch('/api/ask',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({q:f.q.value,email:f.email.value,website:f.website.value})});const j=await r.json();m.textContent=j.ok?'Thank you. Your question has reached us.':(j.error||'Please try again.');if(j.ok)f.reset()}catch(_){m.textContent='Something went wrong. Please try again in a moment.'}b.disabled=false});"""
    write(urls, '/ask', 'Ask Gold Souk a question about buying gold · Gold Souk', 'Send Gold Souk your question about buying gold, hallmarks, prices or the souks.', body, js)


def build_all(urls):
    converter(urls); resale(urls); cheaper(urls); souk_map(urls); ask(urls)
