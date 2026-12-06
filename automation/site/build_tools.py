"""Extra pages: the stand-alone fair-price check, the printable hallmark card, and the daily price card for social.
Called from build_pages.main(); uses its page() shell so the look stays the same as the rest of the site."""
import os, json, html, datetime
import build_pages as B

KAR = [(24, .999, '999'), (22, .916, '916'), (21, .875, '875'), (18, .75, '750')]

CHECK_JS = """<script>
(async()=>{const OZ=31.1035,KF={24:.999,22:.916,21:.875,18:.75},PEG={USD:1,AED:3.6725,SAR:3.75,QAR:3.64,BHD:.376,OMR:.3845};
const $=id=>document.getElementById(id),q=new URLSearchParams(location.search);
const CUR=['AED','USD','EUR','GBP','INR','SAR','QAR','HKD','SGD','TRY','CNY','PHP'];let rates=Object.assign({},PEG),spot=null,at=null;
$('c').innerHTML=CUR.map(c=>`<option>${c}</option>`).join('');
['w','k','c','p','v'].forEach(id=>{if(q.get(id))$(id).value=q.get(id)});
try{const [d,fx]=await Promise.all([fetch('https://api.gold-api.com/price/XAU',{cache:'no-store'}).then(r=>r.json()),fetch('https://api.frankfurter.app/latest?from=USD').then(r=>r.json()).catch(()=>null)]);
if(d.price>0){spot=d.price;at=d.updatedAt}if(fx&&fx.rates)for(const k in fx.rates)if(!PEG[k])rates[k]=fx.rates[k];}catch(e){}
if(!spot){try{const h=await fetch('/data/prices.json').then(r=>r.json());const l=h[h.length-1];spot=l.xau;at=l.taken_utc+'Z'}catch(e){}}
const fmt=(v,c)=>new Intl.NumberFormat('en-GB',{style:'currency',currency:c,currencyDisplay:'code',maximumFractionDigits:2}).format(v);
const run=()=>{const w=+$('w').value,k=+$('k').value,c=$('c').value,p=+$('p').value,vat=$('v').checked,r=rates[c];
if(!spot||!r){$('out').innerHTML='<p>Live prices are unavailable just now. Please try again in a moment.</p>';return}
$('src').innerHTML=`Spot gold US$${spot.toLocaleString('en-US',{maximumFractionDigits:2})} an ounce at ${new Date(at).toLocaleString('en-GB',{day:'numeric',month:'long',year:'numeric',hour:'2-digit',minute:'2-digit',timeZone:'Asia/Dubai'})} Dubai time, from gold-api.com${c in PEG?'':' converted at the European Central Bank rate via Frankfurter'}. Spot is the value of the metal; a shop's posted rate for the day can differ slightly.`;
if(!(w>0)||!(p>0)){$('out').innerHTML='<p class="fine">Enter the weight and the price you were quoted.</p>';return}
const gold=spot/OZ*KF[k]*r*w,pre=vat?p/1.05:p,mk=pre-gold,pct=mk/gold*100,pg=mk/w;
const row=(a,b)=>`<div class="row"><span>${a}</span><span>${b}</span></div>`;
let v;if(mk<0)v='The quote is below the value of the gold at spot. Check the weight and the karat stamp before paying, and ask for both on the invoice.';
else v=`The shop is charging ${fmt(pg,c)} a gram for the work, ${pct.toFixed(0)}% on top of the gold. Plain machine-made chains and bangles should sit at the low end; handmade, filigree and stone-set pieces cost more. Ask two other shops for the making charge on a similar piece before you agree.`;
$('out').innerHTML=`<p class="cap" style="color:var(--mute)">The making charge in this quote</p><span class="big">${mk<0?'Below spot':pct.toFixed(0)+'%'}</span>`+
`<div class="t">${row(`Gold value, ${w} g of ${k} karat`,fmt(gold,c))}${vat?row('Quote before 5% VAT',fmt(pre,c)):''}${row('Making charge, whole piece',fmt(Math.max(mk,0),c))}${row('Making charge, per gram',fmt(Math.max(pg,0),c))}</div><p class="verdict">${v}</p>`;
const u=new URL(location.href);['w','k','c','p'].forEach(id=>u.searchParams.set(id,$(id).value));u.searchParams.set('v',vat?'1':'');history.replaceState(null,'',u);};
['w','k','c','p','v'].forEach(id=>$(id).addEventListener('input',run));
$('share').onclick=async()=>{try{if(navigator.share)await navigator.share({title:'Gold Souk fair-price check',url:location.href});else{await navigator.clipboard.writeText(location.href);$('share').textContent='Link copied'}}catch(e){}};run();})();
</script>"""


def build_check(urls):
    karats = ''.join(f'<option value="{k}"{" selected" if k == 22 else ""}>{k} karat · {m}</option>' for k, _, m in KAR)
    body = f"""<div class="hero g"><span class="k cap">Free tool</span><h1>The fair-price check</h1><p class="lead">Type in the weight, the karat and the price the shop quoted. We take out the value of the gold and show you exactly what you are paying for the work.</p></div>
<main class="g"><section><h2>Check a quote</h2>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px 20px;margin:10px 0 18px">
<label class="cap">Weight, grams<br><input id="w" type="number" min="0" step="0.01" inputmode="decimal" value="20" style="font:inherit;width:100%;padding:10px;border:1px solid var(--line)"></label>
<label class="cap">Purity stamp<br><select id="k" style="width:100%">{karats}</select></label>
<label class="cap">Currency<br><select id="c" style="width:100%"></select></label>
<label class="cap">Price quoted, whole piece<br><input id="p" type="number" min="0" step="1" inputmode="decimal" placeholder="e.g. 7200" style="font:inherit;width:100%;padding:10px;border:1px solid var(--line)"></label></div>
<label class="fine" style="display:flex;gap:8px;align-items:center"><input id="v" type="checkbox" checked value="1"> The quote includes 5% UAE VAT</label>
<div id="out" aria-live="polite" style="margin-top:22px"></div>
<p style="margin-top:18px"><button class="btn" type="button" id="share">Share this check</button></p>
<p class="fine" id="src"></p></section>
<div class="checks"><h2>Before you pay</h2><ol><li>Ask for weight, gold rate, making charge and VAT as separate lines on the invoice.</li><li>Match the karat stamp on the piece to the invoice. <a href="/guides/hallmarks">How to read a hallmark</a>.</li><li>Bargain on the making charge, never on the gold rate. <a href="/guides/making-charges">How making charges work</a>.</li><li>Visitors can reclaim most of the VAT when leaving the UAE. <a href="/guides/visitors">Buying as a visitor</a>.</li></ol></div>
<p class="fine src">For information only, not financial advice. Gold Souk is independent, does not sell gold and takes no payment from shops. Nothing you enter is stored or sent to us. See today's <a href="/gold-rate-dubai">Dubai gold rate</a>.</p></main>"""
    ld = [{"@context": "https://schema.org", "@type": "WebApplication", "name": "Gold Souk fair-price check", "url": B.SITE + '/fair-price-check', "applicationCategory": "FinanceApplication", "operatingSystem": "Any",
           "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "description": "Works out the making charge in a gold jewellery quote from live spot prices."},
          B.crumbs(('Gold Souk', '/'), ('Fair-price check', '/fair-price-check'))]
    open(os.path.join(B.PUB, 'fair-price-check.html'), 'w').write(B.page('/fair-price-check', 'Gold fair-price check: what is the making charge in my quote? · Gold Souk',
        'Enter the weight, karat and price of a gold piece. The free Gold Souk check takes out the live value of the gold and shows the making charge per gram and as a percentage.',
        body, current='/fair-price-check', ld=ld, scripts=CHECK_JS))
    urls.append('/fair-price-check')


CARD_CSS = """<style>@page{size:A6;margin:0}.card{max-width:420px;margin:30px auto;border:1px solid var(--ring);padding:26px 24px;background:#fff}
.card h1{font-size:28px;text-align:center;margin:4px 0 14px}.card .t td,.card .t th{padding:7px 8px 7px 0}.card ol{padding-left:20px;margin:6px 0 0;font-size:15px}
.card .foot{text-align:center;letter-spacing:.3em;font-size:12px;margin-top:16px;color:var(--gold)}
@media print{header,footer,.letter,.noprint{display:none!important}body{background:#fff}.card{margin:0;border:0;max-width:none}}</style>"""


def build_card(urls):
    rows = ''.join(f'<tr><td>{m}</td><td>{k}K</td><td class="num">{f*100:.1f}%</td></tr>' for k, f, m in KAR) + '<tr><td>585</td><td>14K</td><td class="num">58.5%</td></tr><tr><td>375</td><td>9K</td><td class="num">37.5%</td></tr>'
    body = f"""<main class="g"><div class="card"><p class="cap" style="text-align:center;color:var(--gold);margin:0">Gold Souk · pocket card</p><h1>Reading a hallmark</h1>
<table class="t"><thead><tr><th>Stamp</th><th>Karat</th><th class="num">Gold</th></tr></thead><tbody>{rows}</tbody></table>
<p style="font-size:15px;margin:10px 0 4px"><b>Not a hallmark:</b> GP, GF, GEP and HGE mean plated or filled. "18K" with no fineness number or assay mark is only a maker's claim.</p>
<ol><li>Find the stamp with a loupe, inside a ring or on the clasp.</li><li>Match the stamp to the invoice.</li><li>Ask for weight, rate, making and VAT on separate lines.</li><li>No stamp? Ask for an XRF test before paying.</li></ol>
<p class="foot">GOLDSOUK.COM</p></div>
<p class="noprint" style="text-align:center"><button class="btn" type="button" onclick="print()">Print or save as PDF</button></p>
<p class="fine noprint" style="text-align:center">Sources: Bureau of Indian Standards; UK Assay Office. The full guide: <a href="/guides/hallmarks">Reading a hallmark</a>.</p></main>"""
    open(os.path.join(B.PUB, 'hallmark-card.html'), 'w').write(B.page('/hallmark-card', 'The hallmark pocket card · Gold Souk',
        'A printable pocket card of gold purity stamps and the four checks to make before you buy.', body, extra_head=CARD_CSS + '<meta name="robots" content="noindex">', with_letter=False))


CARD_OFFER = ('<div class="checks noprint" id="card-offer"><h2>Take the card to the souk</h2><p>A printable pocket card of every purity stamp and the four checks, free with the Gold Souk letter.</p>'
              '<form class="sub" style="display:flex;gap:8px;flex-wrap:wrap"><input name="email" type="email" required placeholder="Your email address" aria-label="Email address" style="flex:1;border:1px solid var(--line);background:#fff;padding:14px;font:inherit"><input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true"><button class="btn" type="submit">Get the card</button></form>'
              '<p class="fine msg" role="status" aria-live="polite" style="margin-top:12px"></p></div>'
              '<script>document.addEventListener("DOMContentLoaded",()=>{const o=document.getElementById("card-offer");if(!o)return;const m=o.querySelector(".msg");new MutationObserver(()=>{if(/Thank you/.test(m.textContent))m.innerHTML=\'Thank you. <a href="/hallmark-card">Open your hallmark card</a>.\'}).observe(m,{childList:true})})</script>')


def add_card_offer():
    p = os.path.join(B.PUB, 'guides', 'hallmarks.html')
    s = open(p).read()
    if 'card-offer' not in s:
        s = s.replace('<nav class="pn"', CARD_OFFER + '<nav class="pn"', 1)
        open(p, 'w').write(s)


def build_price_card():
    """1080x1080 SVG of today's recorded rate, for the daily social post. The workflow converts it to PNG."""
    try:
        h = json.load(open(os.path.join(B.PUB, 'data', 'prices.json')))
    except Exception:
        return
    if not h:
        return
    d = h[-1]
    g = lambda f: d['xau'] / 31.1035 * f * 3.6725
    day = datetime.date.fromisoformat(d['date']).strftime('%-d %B %Y')
    rows = ''.join(f'<text x="200" y="{560 + i*82}" font-size="44">{k} karat</text><text x="880" y="{560 + i*82}" font-size="44" text-anchor="end">AED {g(f):,.2f}</text>' for i, (k, f, _) in enumerate(KAR[1:]))
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1080" viewBox="0 0 1080 1080" font-family="Marcellus, Georgia, serif" fill="#0B0A0A">
<rect width="1080" height="1080" fill="#FFFFFF"/><rect x="40" y="40" width="1000" height="1000" fill="none" stroke="#B89A62" stroke-width="2"/>
<text x="540" y="150" font-size="30" letter-spacing="10" text-anchor="middle" fill="#86693A">GOLD PRICE TODAY · DUBAI</text>
<text x="540" y="260" font-size="40" text-anchor="middle">24 karat, per gram</text>
<text x="540" y="390" font-size="130" text-anchor="middle">AED {g(.999):,.2f}</text>
<line x1="200" x2="880" y1="460" y2="460" stroke="#E6E2DD" stroke-width="2"/>{rows}
<text x="540" y="830" font-size="26" text-anchor="middle" fill="#67625C">Spot US${d['xau']:,.2f} an ounce, gold-api.com, {day}.</text><text x="540" y="868" font-size="26" text-anchor="middle" fill="#67625C">Value of the metal, before making charge and VAT.</text>
<text x="540" y="960" font-size="34" letter-spacing="14" text-anchor="middle">GOLD SOUK</text><text x="540" y="1002" font-size="22" letter-spacing="6" text-anchor="middle" fill="#86693A">GOLDSOUK.COM</text></svg>"""
    os.makedirs(os.path.join(B.PUB, 'social'), exist_ok=True)
    open(os.path.join(B.PUB, 'social', 'price-today.svg'), 'w').write(svg)


def build_all(urls):
    build_check(urls); build_card(urls); add_card_offer(); build_price_card()
