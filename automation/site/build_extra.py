"""Arabic pages (/ar/...) and legal pages (/privacy, /terms, /dealers/apply). Called from build_pages.main()."""
import os, json, html, datetime
import build_pages as B
from pages_ar import NAV_AR, UI, GUIDES_AR, RATE_FAQ_AR, ABOUT_AR, HUB_AR

AR_FONTS = 'https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@500&family=IBM+Plex+Sans+Arabic:wght@300;400&family=Marcellus&display=swap'
AR_CSS = """body{font-family:'IBM Plex Sans Arabic',system-ui,sans-serif;font-weight:300;line-height:1.9}
h1,h2,h3,.fig,.big,summary,.t td:first-child,div.t .row span:first-child,.pn b{font-family:'Noto Naskh Arabic',Marcellus,serif;font-weight:500}
.cap{letter-spacing:0;text-transform:none;font-size:14px}.t th{text-align:right;letter-spacing:0}.num{text-align:left!important}
.checks ol{padding-left:0;padding-right:22px}@media(max-width:720px){nav.top{flex-wrap:wrap!important;overflow:visible!important;justify-content:center!important}}.pn .n{text-align:left}.fig,.big{direction:ltr;unicode-bidi:isolate}"""

AR_SUBJS = """<script>
document.querySelectorAll('form.sub').forEach(f=>f.addEventListener('submit',async e=>{e.preventDefault();const b=f.querySelector('button'),m=f.parentNode.querySelector('.msg');b.disabled=true;
try{const r=await fetch('/api/subscribe',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({email:f.email.value,website:f.website.value,source:location.pathname})});const j=await r.json();
m.textContent=j.ok?'%(ok)s':'%(bad)s';if(j.ok)f.reset()}catch(_){m.textContent='%(err)s'}b.disabled=false}));
</script>""" % UI


def page_ar(path, title, desc, body, current='', ld=None, scripts='', alt_en=None):
    url = B.SITE + path
    navh = ''.join(f'<a href="{h}"{" aria-current=page" if h == current else ""}{" lang=en dir=ltr" if h == "/" else ""}>{t}</a>' for h, t in NAV_AR)
    lds = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    alts = (f'<link rel="alternate" hreflang="ar" href="{url}"><link rel="alternate" hreflang="en" href="{B.SITE}{alt_en}"><link rel="alternate" hreflang="x-default" href="{B.SITE}{alt_en}">' if alt_en else '')
    letter = (f'<div class="letter g"><h2>{UI["letter_h"]}</h2><p class="fine">{UI["letter_p"]}</p>'
              f'<form class="sub"><input name="email" type="email" required placeholder="{UI["email"]}" aria-label="{UI["email"]}" dir="ltr"><input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true"><button class="btn" type="submit">{UI["subscribe"]}</button></form>'
              f'<p class="fine msg" role="status" aria-live="polite" style="margin-top:12px"></p><p class="fine">{UI["privacy_note"]} <a href="/ar/about#privacy">{UI["privacy"]}</a>.</p></div>')
    return f"""<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">{alts}<meta property="og:type" content="article"><meta property="og:locale" content="ar_AE"><meta property="og:site_name" content="Gold Souk"><meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{B.SITE}/images/dubai-souk-1600.webp">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="preload" as="style" href="{AR_FONTS}" onload="this.onload=null;this.rel='stylesheet'"><noscript><link rel="stylesheet" href="{AR_FONTS}"></noscript>
<style>{B.CSS}{AR_CSS}</style>{lds}</head><body>
<header class="g" style="position:relative"><a class="gs-ring" href="/ar/" aria-label="Gold Souk home"><img src="/logo-ring.svg" alt="" width="56" height="56"></a><a class="mark" href="/ar/" aria-label="Gold Souk"><span style="position:relative;display:inline-block"><img src="/wordmark.svg" alt="GOLD SOUK" width="300" height="44" style="height:clamp(28px,3.3vw,44px);width:auto;max-width:76vw;display:block"></span></a>
<nav class="top cap" aria-label="القائمة">{navh}</nav></header>
{body}
{letter}
<footer class="g">© {datetime.date.today().year} goldsouk.com · {UI['footer']}<br><a href="/ar/about">{UI['about']}</a><a href="/privacy" lang="en">Privacy</a><a href="/terms" lang="en">Terms</a><a href="mailto:info@goldsouk.com">info@goldsouk.com</a><a href="https://www.instagram.com/goldsouk.official/">Instagram</a><a href="https://www.tiktok.com/@goldsouk.official">TikTok</a><a href="https://www.youtube.com/@goldsouk.official">YouTube</a></footer>
{AR_SUBJS}{scripts}
<script src="/season.js" defer></script>
</body></html>"""


def _ar_js(js):
    rep = [("${k} karat", "عيار ${k}"), ("24 karat in dirhams", "عيار 24 بالدرهم"), ("Shown in your chosen currency. See the full <a href=\"/gold-rate-dubai\">Dubai gold rate</a>.", "بالعملة التي اخترتها. انظر <a href=\"/ar/gold-rate-dubai\">سعر الذهب في دبي</a>."), ("Currencies from the European Central Bank via Frankfurter${fx?', '+fx.date:''}; Gulf currencies at their fixed dollar pegs.", "العملات من البنك المركزي الأوروبي عبر Frankfurter${fx?'، '+fx.date:''}؛ وعملات الخليج بأسعار ربطها الثابتة بالدولار."), (" a gram", " للغرام"), ("'en-GB'", "'ar-AE-u-nu-latn'"),
           ("`Spot gold US$${d.price.toLocaleString('en-US',{maximumFractionDigits:2})} an ounce at ${new Date(d.updatedAt).toLocaleString('ar-AE-u-nu-latn',{day:'numeric',month:'long',year:'numeric',hour:'2-digit',minute:'2-digit',timeZone:'Asia/Dubai'})} Dubai time, from <a href=\"https://gold-api.com\">gold-api.com</a>. Dirham at its fixed peg of ${PEG}.${fx?` Other currencies from the European Central Bank via Frankfurter, ${fx.date}.`:''}`",
            "`سعر الذهب الفوري ${d.price.toLocaleString('en-US',{maximumFractionDigits:2})} دولار أمريكي للأونصة، في ${new Date(d.updatedAt).toLocaleString('ar-AE-u-nu-latn',{day:'numeric',month:'long',year:'numeric',hour:'2-digit',minute:'2-digit',timeZone:'Asia/Dubai'})} بتوقيت دبي، من <a href=\"https://gold-api.com\">gold-api.com</a>. الدرهم بسعر ربطه الثابت ${PEG}.${fx?` العملات الأخرى من البنك المركزي الأوروبي عبر Frankfurter بتاريخ ${fx.date}.`:''}`"),
           ("'since yesterday'", "'منذ أمس'"), ("'over the week'", "'خلال الأسبوع'"), ("'Daily history begins on 6 December 2026.'", "'يبدأ السجل اليومي في 6 ديسمبر 2026.'"),
           ("'Live prices are unavailable just now. Please try again in a moment.'", "'الأسعار المباشرة غير متاحة الآن. يرجى المحاولة بعد قليل.'"),
           
           ("AED ${(g*f).toFixed(2)}", "${(g*f).toFixed(2)} درهم"), ("AED ${(g*f*10).toFixed(0)}", "${(g*f*10).toFixed(0)} درهم"), ("AED ${(g*f*TOLA).toFixed(0)}", "${(g*f*TOLA).toFixed(0)} درهم"),
           ("AED ${(a*f).toFixed(2)} · US$${(d.price/OZ*f).toFixed(2)}", "${(a*f).toFixed(2)} درهم · ${(d.price/OZ*f).toFixed(2)} دولار"),
           ("`Spot gold US$${d.price.toLocaleString('en-US',{maximumFractionDigits:2})} an ounce at ${new Date(d.updatedAt).toLocaleString('ar-AE-u-nu-latn',{day:'numeric',month:'long',hour:'2-digit',minute:'2-digit',timeZone:'Asia/Dubai'})} Dubai time, from <a href=\"https://gold-api.com\">gold-api.com</a>. Dirham at its fixed peg of 3.6725. See the full <a href=\"/gold-rate-dubai\">Dubai gold rate</a>.`",
            "`سعر الذهب الفوري ${d.price.toLocaleString('en-US',{maximumFractionDigits:2})} دولار للأونصة، في ${new Date(d.updatedAt).toLocaleString('ar-AE-u-nu-latn',{day:'numeric',month:'long',hour:'2-digit',minute:'2-digit',timeZone:'Asia/Dubai'})} بتوقيت دبي، من <a href=\"https://gold-api.com\">gold-api.com</a>. الدرهم بسعر ربطه الثابت 3.6725. انظر <a href=\"/ar/gold-rate-dubai\">سعر الذهب في دبي</a>.`"),
           ("'Live prices are unavailable just now. See the <a href=\"/gold-rate-dubai\">Dubai gold rate</a>.'", "'الأسعار المباشرة غير متاحة الآن. انظر <a href=\"/ar/gold-rate-dubai\">سعر الذهب في دبي</a>.'")]
    for a, b in rep:
        js = js.replace(a, b)
    js = js.replace("`Spot gold US$${d.price.toLocaleString('en-US',{maximumFractionDigits:2})} an ounce at ${new Date(d.updatedAt).toLocaleString('ar-AE-u-nu-latn',{day:'numeric',month:'long',year:'numeric',hour:'2-digit',minute:'2-digit',timeZone:'Asia/Dubai'})} Dubai time, from <a href=\"https://gold-api.com\">gold-api.com</a>. ", "`سعر الذهب الفوري ${d.price.toLocaleString('en-US',{maximumFractionDigits:2})} دولار للأونصة، في ${new Date(d.updatedAt).toLocaleString('ar-AE-u-nu-latn',{day:'numeric',month:'long',year:'numeric',hour:'2-digit',minute:'2-digit',timeZone:'Asia/Dubai'})} بتوقيت دبي، من <a href=\"https://gold-api.com\">gold-api.com</a>. ")
    return js


def build_ar(urls):
    d = os.path.join(B.PUB, 'ar', 'guides'); os.makedirs(d, exist_ok=True)
    n = len(GUIDES_AR); rows = []
    for i, g in enumerate(GUIDES_AR):
        prev = GUIDES_AR[i - 1] if i else None; nxt = GUIDES_AR[i + 1] if i + 1 < n else None
        pn = (f'<a href="/ar/guides/{prev["slug"]}"><span class="cap">{UI["prev"]}</span><b>{prev["title"]}</b></a>' if prev else '<span></span>') + \
             (f'<a class="n" href="/ar/guides/{nxt["slug"]}"><span class="cap">{UI["next"]}</span><b>{nxt["title"]}</b></a>' if nxt else f'<a class="n" href="/ar/"><span class="cap">{UI["all_guides"]}</span><b>{UI["back"]}</b></a>')
        fig = f'<span class="fig">{g["fig"]}</span>' if g['fig'] else ''
        checks = ''.join(f'<li>{c}</li>' for c in g['checks'])
        body = (f'<div class="hero g"><span class="k cap">{UI["guide_of"].format(i=i+1, n=n)}</span>{fig}<h1>{g["title"]}</h1><p class="lead">{g["desc"]}</p></div>'
                f'<main class="g">{g["body"]}<div class="checks"><h2>{UI["checks"]}</h2><ol>{checks}</ol></div>'
                f'<p class="fine src">{UI["sources"]}: {g["src"]}. {UI["disclaimer"]}</p><nav class="pn">{pn}</nav></main>')
        path = f'/ar/guides/{g["slug"]}'
        ld = [{"@context": "https://schema.org", "@type": "Article", "headline": g['title'], "description": g['desc'], "inLanguage": "ar", "publisher": {"@type": "Organization", "name": "Gold Souk", "url": B.SITE}, "mainEntityOfPage": B.SITE + path}]
        open(os.path.join(d, g['slug'] + '.html'), 'w').write(page_ar(path, f'{g["title"]} · سوق الذهب', g['desc'], body, ld=ld, scripts=_ar_js(B.KARATS_JS) if g.get('live') else '', alt_en=f'/guides/{g["slug"]}'))
        urls.append(path); rows.append(f'<tr><td><a href="{path}" style="text-decoration:none">{g["title"]}</a></td><td class="fine">{g["desc"][:90]}…</td></tr>')
    # rate page
    faq = ''.join(f'<details><summary>{q}</summary><p style="margin-top:10px">{a}</p></details>' for q, a in RATE_FAQ_AR)
    body = f"""<div class="hero g"><span class="k cap">مباشر · للغرام</span><h1>سعر الذهب في دبي اليوم</h1><p class="cap" style="margin:22px 0 0;color:var(--mute)">عيار 24، للغرام، بعملة <select id="cur" dir="ltr" aria-label="العملة" style="font:inherit;padding:2px 4px;border:1px solid var(--line);background:#fff"></select></p><span class="big" id="big">…</span><p class="chg" id="chg"></p><p class="fine" id="when" style="max-width:40em;margin:8px auto 0">جارٍ جلب السعر المباشر.</p></div>
<main class="g wide"><section><h2>سعر الذهب حسب العيار</h2><p>قيمة الذهب في كل عيار، قبل أجرة المصنعية وضريبة القيمة المضافة، بالعملة التي تختارها.</p>
<table class="t"><thead><tr><th>العيار</th><th class="num">للغرام</th><th class="num">10 غرامات</th><th class="num">للتولة (11.66 غ)</th></tr></thead><tbody id="rows"></tbody></table></section>
<section><h2>العملات</h2><p>تظهر الأسعار بالدولار الأمريكي ما لم تختر عملة أخرى أعلى الصفحة: 30 عملة، منها عملات الخليج والروبية والبيزو والجنيه واليورو. ويُحفظ اختيارك في الموقع كله.</p><div class="t" id="conv" style="margin-top:12px"></div>
<p class="fine">لا ينشر البنك المركزي الأوروبي سعر الروبية الباكستانية ولا التاكا البنغلاديشية، لذلك لا تظهران بعد.</p></section>
<div class="checks"><h2>قبل أن تشتري</h2><ol><li>اسأل المتجر عن سعره للغرام لعيارك اليوم وقارنه بالجدول أعلاه.</li><li>اطلب الوزن وقيمة الذهب وأجرة المصنعية والضريبة بنودًا منفصلة في الفاتورة.</li><li>ساوم على المصنعية لا على سعر الذهب. <a href="/ar/guides/making-charges">دليل أجرة المصنعية</a>.</li><li>تحقق من الدمغة. <a href="/ar/guides/hallmarks">كيف تقرؤها</a>.</li></ol></div>
<section><h2>أسئلة شائعة</h2>{faq}</section>
<p class="fine src">تعرض هذه الصفحة القيمة الفورية العالمية للذهب، وليس سعر البيع في المتجر. تتحدث الأسعار كل 20 ثانية ما دامت الصفحة مفتوحة، وهي للمعلومات فقط وليست نصيحة مالية. سوق الذهب مستقل ولا يبيع الذهب.</p></main>"""
    ld = [{"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": "ar", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in RATE_FAQ_AR]}]
    open(os.path.join(B.PUB, 'ar', 'gold-rate-dubai.html'), 'w').write(page_ar('/ar/gold-rate-dubai', 'سعر الذهب في دبي اليوم: عيار 24 و22 و21 و18 للغرام · سوق الذهب',
        'سعر الذهب في دبي اليوم للغرام عيار 24 و22 و21 و18 بالدرهم، مع سعر التولة والتحويل إلى الروبية والبيزو والجنيه واليورو. مباشر ومستقل وموثّق المصدر.',
        body, current='/ar/gold-rate-dubai', ld=ld, scripts=_ar_js(B.RATE_JS), alt_en='/gold-rate-dubai'))
    urls.append('/ar/gold-rate-dubai')
    open(os.path.join(B.PUB, 'ar', 'about.html'), 'w').write(page_ar('/ar/about', 'من نحن: مستقلون، بمصادر موثقة، ولا نبيع الذهب · سوق الذهب',
        'كيف يحصل سوق الذهب على أسعاره، وماذا يعني «معتمد من سوق الذهب»، وكيف نتعامل مع بياناتك.', ABOUT_AR, current='/ar/about', alt_en='/about'))
    urls.append('/ar/about')
    open(os.path.join(B.PUB, 'ar', 'index.html'), 'w').write(page_ar('/ar/', 'سوق الذهب: دليل مستقل لشراء الذهب في دبي وأسواق الذهب في العالم',
        'سعر الذهب اليوم للغرام، وقراءة الدمغة، وأجرة المصنعية، والفحوص قبل الشراء. دليل مستقل لا يبيع الذهب.', HUB_AR.format(rows=''.join(rows)), current='/ar/', alt_en='/'))
    urls.append('/ar/')


PRIVACY = """<div class="hero g"><span class="k cap">Privacy notice</span><h1>How we handle your information</h1><p class="lead">Gold Souk collects very little about you, uses it only for the purpose you gave it, and never sells it.</p></div>
<main class="g">
<section><h2>Who we are</h2><p>This notice covers goldsouk.com, an independent guide to buying gold published under the name Gold Souk. You can reach us at <a href="mailto:info@goldsouk.com">info@goldsouk.com</a> about anything in this notice.</p></section>
<section><h2>What we collect</h2><p><strong>The Gold Souk letter.</strong> If you subscribe we keep your email address, the date and time you subscribed, the page you subscribed from and the country your connection came from.</p>
<p><strong>Dealer applications.</strong> If a business applies for the Gold Souk Verified checks we keep the details entered in the form: business name, trade licence number, location, website, and the name, role, email and telephone number of the contact person.</p>
<p><strong>Questions.</strong> If you send a question through Ask Gold Souk we keep the question, the email address if you give one, the date and the country your connection came from. We use them to answer you and to improve our guides, and may publish the question without your name or email.</p><p><strong>Technical data.</strong> Our hosting provider, Cloudflare, processes the network address and browser details of every visit to deliver the site and protect it from abuse. To show live prices and fonts, your browser also connects to gold-api.com, the European Central Bank's rates via frankfurter.app, and Google Fonts, which receive your network address in doing so.</p>
<p>We do not use advertising cookies, tracking pixels or third-party analytics.</p></section>
<section><h2>Why we use it</h2><p>We use your email address only to send the letter you asked for, on the basis of your consent, which you can withdraw at any time. We use dealer applications only to assess the business against our published checks and to contact the applicant about them. We use technical data only to run and secure the site.</p></section>
<section><h2>Who we share it with</h2><p>We do not sell or rent personal information. We share it only with the service providers that run the site and, when connected, the email service that sends the letter, under contracts that limit their use of it. These providers may process data outside your country; where they do, they use the safeguards required by applicable data protection law.</p></section>
<section><h2>How long we keep it</h2><p>Letter subscriptions are kept until you unsubscribe. Dealer applications are kept for up to 24 months after the last contact, or longer while a business holds or is being assessed for Gold Souk Verified.</p></section>
<section><h2>Your rights</h2><p>Depending on where you live, including under the UAE Personal Data Protection Law and the UK and EU GDPR, you can ask to see the information we hold about you, correct it, delete it, object to its use or receive a copy of it. Email <a href="mailto:info@goldsouk.com">info@goldsouk.com</a>; we reply within 30 days. You can also complain to your local data protection authority.</p></section>
<section><h2>Children</h2><p>The site is not directed at anyone under 18, and we do not knowingly collect their information.</p></section>
<section><h2>Changes</h2><p>We will update this notice if our practices change and show the date of the latest version below.</p></section>
<p class="fine">Last updated: 6 December 2026.</p></main>"""

TERMS = """<div class="hero g"><span class="k cap">Terms of use</span><h1>Terms of use</h1><p class="lead">The rules for using goldsouk.com. By using the site you accept them.</p></div>
<main class="g">
<section><h2>What the site is</h2><p>Gold Souk is an independent guide to buying gold and other precious goods. We do not sell gold, jewellery, watches or any other goods, and we do not take orders, deposits or payments.</p></section>
<section><h2>Information, not advice</h2><p>Everything on the site is general information. It is not financial, investment, tax or legal advice, and it does not take your circumstances into account. Speak to a qualified adviser before making financial decisions.</p></section>
<section><h2>Prices</h2><p>Prices on the site are international spot values of the metal, taken from gold-api.com and converted with exchange rates from the European Central Bank, with the UAE dirham at its fixed peg of 3.6725. They can be delayed, can contain errors and are not offers to buy or sell. Shop prices differ: retailers set their own rates and add making charges and taxes. Always confirm the price with the seller before you pay.</p></section>
<section><h2>Gold Souk Verified</h2><p>A dealer is described as verified only after passing our published checks at the time of checking. Verification is not a guarantee of any future transaction, and you remain responsible for checking what you buy. No dealer can pay to be verified, and verification can be withdrawn if a dealer no longer meets the checks.</p></section>
<section><h2>Advertising and links</h2><p>We may in future carry advertising, sponsored content or affiliate links. Each will be labelled where you see it, and never placed on price pages, the fair-price check or the buying guides. Links to other sites are provided for convenience; we are not responsible for their content.</p></section>
<section><h2>Using our content</h2><p>The text, design, data presentation and logo of Gold Souk are protected by intellectual property rights. Photographs are used under their licences. You may share links and quote short extracts with credit to goldsouk.com; please ask before reproducing anything more.</p></section>
<section><h2>Fair use of the site</h2><p>Do not attempt to disrupt the site, scrape it at a volume that affects other visitors, submit false information through its forms or use it for anything unlawful.</p></section>
<section><h2>Liability</h2><p>We work to keep the site accurate but provide it as it is, without warranties. To the extent the law allows, we are not liable for any loss arising from reliance on the site, including loss from buying or selling precious goods. Nothing in these terms limits liability that cannot be limited by law.</p></section>
<section><h2>Changes and contact</h2><p>We may update these terms and will show the date of the latest version below. Questions: <a href="mailto:info@goldsouk.com">info@goldsouk.com</a>.</p></section>
<p class="fine">Last updated: 6 December 2026.</p></main>"""

APPLY = """<div class="hero g"><span class="k cap">For dealers</span><h1>Apply for Gold Souk Verified</h1><p class="lead">The checks are free. No dealer can pay to be verified, to be checked sooner or to keep the mark after failing. No dealer has been verified yet.</p></div>
<main class="g">
<section><h2>The checks</h2><ol style="padding-left:22px"><li><strong>Licence.</strong> A valid trade licence for the business and the premises.</li><li><strong>Scales.</strong> Scales that are calibrated and certified, and placed where the buyer can read them.</li><li><strong>Purity.</strong> Hallmarked stock, with test purchases checked by an independent laboratory.</li><li><strong>Price.</strong> A posted daily rate, and invoices that show weight, karat, gold value, making charge and tax as separate lines.</li></ol>
<p>Verification is reviewed regularly and is withdrawn if a dealer stops meeting the checks. A verified dealer that also advertises or sponsors on Gold Souk will have this shown next to its listing.</p></section>
<section><h2>Application</h2>
<form id="apply" class="t" style="display:grid;gap:12px">
<label>Business name<br><input name="business" required maxlength="160" style="width:100%;padding:12px;border:1px solid var(--line);font:inherit"></label>
<label>Trade licence number<br><input name="licence" required maxlength="80" style="width:100%;padding:12px;border:1px solid var(--line);font:inherit"></label>
<label>City and souk or mall<br><input name="location" required maxlength="160" placeholder="For example: Dubai, Deira Gold Souk" style="width:100%;padding:12px;border:1px solid var(--line);font:inherit"></label>
<label>Website or social account (optional)<br><input name="website_url" maxlength="200" style="width:100%;padding:12px;border:1px solid var(--line);font:inherit"></label>
<label>What you sell<br><select name="sells" style="width:100%"><option>Gold jewellery</option><option>Bars and coins</option><option>Jewellery, bars and coins</option></select></label>
<label>Contact name<br><input name="contact" required maxlength="120" style="width:100%;padding:12px;border:1px solid var(--line);font:inherit"></label>
<label>Role<br><input name="role" maxlength="80" style="width:100%;padding:12px;border:1px solid var(--line);font:inherit"></label>
<label>Email<br><input name="email" type="email" required maxlength="200" style="width:100%;padding:12px;border:1px solid var(--line);font:inherit"></label>
<label>Telephone<br><input name="phone" type="tel" maxlength="40" style="width:100%;padding:12px;border:1px solid var(--line);font:inherit"></label>
<input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<label style="display:flex;gap:10px;align-items:flex-start"><input type="checkbox" name="consent" required style="margin-top:6px"> <span>I agree to the checks described above, including unannounced test purchases, and to Gold Souk keeping these details as set out in the <a href="/privacy">privacy notice</a>.</span></label>
<button class="btn" type="submit" style="justify-self:start">Send application</button>
<p class="fine" id="amsg" role="status" aria-live="polite"></p>
</form></section></main>"""

APPLY_JS = """<script>
document.getElementById('apply').addEventListener('submit',async e=>{e.preventDefault();const f=e.target,b=f.querySelector('button'),m=document.getElementById('amsg');b.disabled=true;
const data=Object.fromEntries(new FormData(f));try{const r=await fetch('/api/dealer-apply',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(data)});const j=await r.json();
m.textContent=j.ok?'Thank you. Your application has been received. We will contact you by email about the next step.':(j.error||'Please check the form and try again.');if(j.ok)f.reset()}catch(_){m.textContent='Something went wrong. Please try again, or email info@goldsouk.com.'}b.disabled=false});
</script>"""


def build_legal(urls):
    open(os.path.join(B.PUB, 'privacy.html'), 'w').write(B.page('/privacy', 'Privacy notice · Gold Souk', 'What Gold Souk collects, why, who it is shared with, how long it is kept and your rights.', PRIVACY))
    open(os.path.join(B.PUB, 'terms.html'), 'w').write(B.page('/terms', 'Terms of use · Gold Souk', 'The terms for using goldsouk.com: information not advice, how prices work, Gold Souk Verified, links and liability.', TERMS))
    os.makedirs(os.path.join(B.PUB, 'dealers'), exist_ok=True)
    open(os.path.join(B.PUB, 'dealers', 'apply.html'), 'w').write(B.page('/dealers/apply', 'Apply for Gold Souk Verified · Gold Souk', 'Gold dealers can apply, free of charge, for the Gold Souk Verified checks: licence, scales, purity and price. No dealer can pay to be verified.', APPLY, scripts=APPLY_JS, with_letter=False))
    urls += ['/privacy', '/terms', '/dealers/apply']
