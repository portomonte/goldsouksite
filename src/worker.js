// goldsouk.com Worker: static site from ./public, plus a small newsletter API.
// Subscribers are stored in the SUBSCRIBERS KV namespace (key "sub:<email>").
// Export: GET /api/subscribers.csv?token=... (token checked against ADMIN_TOKEN_SHA256).
const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
const sha256 = async t => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t)))].map(b => b.toString(16).padStart(2, '0')).join('');
const EMAIL = /^[^\s@]{1,64}@[^\s@]{1,190}\.[a-z]{2,24}$/i;

// New sign-up: email info@goldsouk.com and add the address to the Resend newsletter audience.
// Inert until RESEND_API_KEY (secret) and ALERT_FROM (verified sender) are set; NOTIFY_TO defaults to info@goldsouk.com.
async function notifySignup(env, r) {
  if (!env.RESEND_API_KEY || !env.ALERT_FROM) return;
  const h = { authorization: 'Bearer ' + env.RESEND_API_KEY, 'content-type': 'application/json' };
  const esc = t => String(t || '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  try {
    await fetch('https://api.resend.com/emails', { method: 'POST', headers: h, body: JSON.stringify({ from: env.ALERT_FROM, to: [env.NOTIFY_TO || 'info@goldsouk.com'], reply_to: r.email, subject: 'New Gold Souk letter subscriber: ' + r.email, html: `<div style="font-family:Georgia,serif;color:#0B0A0A"><p style="letter-spacing:.3em">GOLD SOUK</p><p>New subscriber to the Gold Souk letter.</p><p><b>${esc(r.email)}</b><br>Page: ${esc(r.source) || '/'}<br>Country: ${esc(r.country) || 'unknown'}<br>Time: ${esc(r.at)}</p></div>` }) });
    if (env.RESEND_SEGMENT_ID) await fetch('https://api.resend.com/contacts', { method: 'POST', headers: h, body: JSON.stringify({ email: r.email, unsubscribed: false, segments: [{ id: env.RESEND_SEGMENT_ID }] }) });
  } catch (e) {}
}

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    // Site offline (owner's decision, 11 December 2026). Set OFFLINE to "false" in wrangler.jsonc to bring it back.
    // 503 with Retry-After tells search engines the outage is temporary, so rankings are kept. The owner's subscriber export still works.
    if (String(env.OFFLINE) === 'true' && url.pathname !== '/api/subscribers.csv') {
      const page = '<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Gold Souk</title><style>@font-face{font-family:Marcellus;src:url(/fonts/marcellus-400.woff2) format("woff2")}body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#fff;color:#0B0A0A;font:300 17px/1.6 Jost,Helvetica,Arial,sans-serif;text-align:center}h1{font:400 clamp(34px,6vw,56px) Marcellus,Georgia,serif;letter-spacing:.32em;margin:0 0 28px;padding-left:.32em}i{display:block;width:90px;height:1px;background:#B89A62;margin:0 auto 28px}p{color:#67625C;margin:0 24px}</style></head><body><main><h1>GOLD SOUK</h1><i></i><p>We are away for a short while.</p><p>For anything urgent, write to <a href="mailto:info@goldsouk.com" style="color:#86693A">info@goldsouk.com</a>.</p></main></body></html>';
      if (url.pathname.startsWith('/fonts/')) return env.ASSETS.fetch(req);
      return new Response(page, { status: 503, headers: { 'content-type': 'text/html; charset=utf-8', 'retry-after': '86400', 'cache-control': 'no-store', 'x-robots-tag': 'noindex' } });
    }
    if (url.pathname === '/api/subscribe') {
      if (req.method !== 'POST') return json({ ok: false, error: 'Use POST.' }, 405);
      let b = {};
      try { b = (req.headers.get('content-type') || '').includes('json') ? await req.json() : Object.fromEntries(await req.formData()); } catch (e) { return json({ ok: false, error: 'Please check the address and try again.' }, 400); }
      if (b.website) return json({ ok: true }); // honeypot: bots fill the hidden field
      const email = String(b.email || '').trim().toLowerCase();
      if (!EMAIL.test(email)) return json({ ok: false, error: 'Please enter a valid email address.' }, 400);
      if (!env.SUBSCRIBERS) return json({ ok: false, error: 'Sign-up is briefly unavailable. Please try again later.' }, 503);
      const key = 'sub:' + email, had = await env.SUBSCRIBERS.get(key);
      if (!had) {
        const rec = { email, at: new Date().toISOString(), source: String(b.source || '').slice(0, 120), country: (req.cf && req.cf.country) || '' };
        await env.SUBSCRIBERS.put(key, JSON.stringify(rec));
        ctx.waitUntil(notifySignup(env, rec));
      }
      return json({ ok: true });
    }
    if (url.pathname === '/api/subscribers.csv') {
      const tok = url.searchParams.get('token') || '';
      if (!env.ADMIN_TOKEN_SHA256 || !tok || (await sha256(tok)) !== env.ADMIN_TOKEN_SHA256) return json({ ok: false }, 403);
      let rows = ['email,subscribed_at,source,country'], cursor;
      do { const l = await env.SUBSCRIBERS.list({ prefix: 'sub:', cursor }); for (const k of l.keys) { const v = JSON.parse(await env.SUBSCRIBERS.get(k.name) || '{}'); rows.push([v.email, v.at, v.source, v.country].map(x => '"' + String(x || '').replace(/"/g, '""') + '"').join(',')); } cursor = l.list_complete ? null : l.cursor; } while (cursor);
      return new Response(rows.join('\n'), { headers: { 'content-type': 'text/csv; charset=utf-8', 'cache-control': 'no-store' } });
    }
    if (url.pathname === '/api/dealer-apply') {
      if (req.method !== 'POST') return json({ ok: false, error: 'Use POST.' }, 405);
      let b = {};
      try { b = await req.json(); } catch (e) { return json({ ok: false, error: 'Please check the form and try again.' }, 400); }
      if (b.website) return json({ ok: true });
      const f = k => String(b[k] || '').trim().slice(0, 200);
      const rec = { at: new Date().toISOString(), business: f('business'), licence: f('licence'), location: f('location'), website_url: f('website_url'), sells: f('sells'), contact: f('contact'), role: f('role'), email: f('email').toLowerCase(), phone: f('phone'), consent: !!b.consent, country: (req.cf && req.cf.country) || '' };
      if (!rec.business || !rec.licence || !rec.location || !rec.contact || !EMAIL.test(rec.email) || !rec.consent) return json({ ok: false, error: 'Please complete the required fields and the agreement.' }, 400);
      if (!env.SUBSCRIBERS) return json({ ok: false, error: 'Applications are briefly unavailable. Please email info@goldsouk.com.' }, 503);
      await env.SUBSCRIBERS.put('dealer:' + rec.at + ':' + Math.random().toString(36).slice(2, 8), JSON.stringify(rec));
      return json({ ok: true });
    }
    if (url.pathname === '/api/dealers.csv') {
      const tok = url.searchParams.get('token') || '';
      if (!env.ADMIN_TOKEN_SHA256 || !tok || (await sha256(tok)) !== env.ADMIN_TOKEN_SHA256) return json({ ok: false }, 403);
      const cols = ['at', 'business', 'licence', 'location', 'website_url', 'sells', 'contact', 'role', 'email', 'phone', 'country'];
      let rows = [cols.join(',')], cursor;
      do { const l = await env.SUBSCRIBERS.list({ prefix: 'dealer:', cursor }); for (const k of l.keys) { const v = JSON.parse(await env.SUBSCRIBERS.get(k.name) || '{}'); rows.push(cols.map(c => '"' + String(v[c] || '').replace(/"/g, '""') + '"').join(',')); } cursor = l.list_complete ? null : l.cursor; } while (cursor);
      return new Response(rows.join('\n'), { headers: { 'content-type': 'text/csv; charset=utf-8', 'cache-control': 'no-store' } });
    }
    if (url.pathname === '/api/alert') {
      if (req.method !== 'POST') return json({ ok: false, error: 'Use POST.' }, 405);
      let b = {};
      try { b = await req.json(); } catch (e) { return json({ ok: false, error: 'Please check the form and try again.' }, 400); }
      if (b.website) return json({ ok: true });
      const email = String(b.email || '').trim().toLowerCase(), dir = b.dir === 'below' ? 'below' : 'above', price = Number(b.price);
      const cur = /^[A-Z]{3}$/.test(String(b.cur || '')) ? String(b.cur) : 'USD', unit = b.unit === 'oz' ? 'oz' : 'g', karat = [24, 22, 21, 18].includes(+b.karat) ? +b.karat : 24;
      if (!EMAIL.test(email)) return json({ ok: false, error: 'Please enter a valid email address.' }, 400);
      if (!(price > 0 && price < 1e9)) return json({ ok: false, error: 'Please enter a target price.' }, 400);
      if (!env.SUBSCRIBERS) return json({ ok: false, error: 'Alerts are briefly unavailable. Please try again later.' }, 503);
      const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 8), tok = Math.random().toString(36).slice(2) + Math.random().toString(36).slice(2);
      await env.SUBSCRIBERS.put('alert:' + id, JSON.stringify({ id, tok, email, dir, price, cur, unit, karat, at: new Date().toISOString(), fired: false, country: (req.cf && req.cf.country) || '' }));
      if (b.letter && !(await env.SUBSCRIBERS.get('sub:' + email))) await env.SUBSCRIBERS.put('sub:' + email, JSON.stringify({ email, at: new Date().toISOString(), source: 'price-alert', country: (req.cf && req.cf.country) || '' }));
      return json({ ok: true });
    }
    if (url.pathname === '/api/alert/off') {
      const id = url.searchParams.get('id') || '', t = url.searchParams.get('t') || '';
      const v = env.SUBSCRIBERS && JSON.parse(await env.SUBSCRIBERS.get('alert:' + id) || 'null');
      if (v && v.tok === t) await env.SUBSCRIBERS.delete('alert:' + id);
      return new Response('<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><body style="font-family:Georgia,serif;text-align:center;padding:60px 20px">Your Gold Souk price alert has been removed. <a href="/">goldsouk.com</a></body>', { headers: { 'content-type': 'text/html; charset=utf-8' } });
    }
    if (url.pathname === '/api/ask') {
      if (req.method !== 'POST') return json({ ok: false, error: 'Use POST.' }, 405);
      let b = {}; try { b = await req.json(); } catch (e) { return json({ ok: false, error: 'Please try again.' }, 400); }
      if (b.website) return json({ ok: true });
      const q = String(b.q || '').trim().slice(0, 1500), email = String(b.email || '').trim().toLowerCase().slice(0, 200);
      if (q.length < 5) return json({ ok: false, error: 'Please write your question.' }, 400);
      if (email && !EMAIL.test(email)) return json({ ok: false, error: 'Please check the email address, or leave it empty.' }, 400);
      if (!env.SUBSCRIBERS) return json({ ok: false, error: 'Questions are briefly unavailable. Please email info@goldsouk.com.' }, 503);
      const rec = { at: new Date().toISOString(), q, email, country: (req.cf && req.cf.country) || '' };
      await env.SUBSCRIBERS.put('ask:' + rec.at + ':' + Math.random().toString(36).slice(2, 8), JSON.stringify(rec));
      if (env.RESEND_API_KEY && env.ALERT_FROM) ctx.waitUntil(fetch('https://api.resend.com/emails', { method: 'POST', headers: { authorization: 'Bearer ' + env.RESEND_API_KEY, 'content-type': 'application/json' }, body: JSON.stringify({ from: env.ALERT_FROM, to: [env.NOTIFY_TO || 'info@goldsouk.com'], ...(email ? { reply_to: email } : {}), subject: 'Ask Gold Souk: new question', text: q + '\n\nFrom: ' + (email || 'no email given') + '\nCountry: ' + rec.country }) }).catch(() => {}));
      return json({ ok: true });
    }
    if (url.pathname === '/api/questions.csv') {
      const tok = url.searchParams.get('token') || '';
      if (!env.ADMIN_TOKEN_SHA256 || !tok || (await sha256(tok)) !== env.ADMIN_TOKEN_SHA256) return json({ ok: false }, 403);
      let rows = ['asked_at,question,email,country'], cursor;
      do { const l = await env.SUBSCRIBERS.list({ prefix: 'ask:', cursor }); for (const k of l.keys) { const v = JSON.parse(await env.SUBSCRIBERS.get(k.name) || '{}'); rows.push([v.at, v.q, v.email, v.country].map(x => '"' + String(x || '').replace(/"/g, '""') + '"').join(',')); } cursor = l.list_complete ? null : l.cursor; } while (cursor);
      return new Response(rows.join('\n'), { headers: { 'content-type': 'text/csv; charset=utf-8', 'cache-control': 'no-store' } });
    }
    if (url.pathname === '/api/fx') {
      // Euro reference rates from the European Central Bank (via Frankfurter), cached for an hour, same origin so no CORS failures
      const cache = caches.default, key = new Request('https://goldsouk.com/api/fx-cache');
      let hit = await cache.match(key);
      if (!hit) {
        let body = null;
        for (const u of ['https://api.frankfurter.dev/v1/latest?base=USD', 'https://api.frankfurter.app/latest?from=USD']) {
          try { const r = await fetch(u, { headers: { 'User-Agent': 'GoldSouk/1.0 (goldsouk.com)' } }); if (r.ok) { const j = await r.json(); if (j && j.rates) { body = JSON.stringify({ base: 'USD', date: j.date, rates: j.rates, source: 'European Central Bank via Frankfurter' }); break; } } } catch (e) {}
        }
        if (!body) return json({ error: 'fx unavailable' }, 503);
        hit = new Response(body, { headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'public, max-age=3600', 'access-control-allow-origin': '*' } });
        ctx.waitUntil(cache.put(key, hit.clone()));
      }
      return hit;
    }
    if (url.pathname === '/api/health') return json({ ok: true, kv: !!env.SUBSCRIBERS });
    return env.ASSETS.fetch(req);
  },
  // Every 15 minutes: check gold against each alert; email through Resend once RESEND_API_KEY and ALERT_FROM are set.
  async scheduled(ev, env, ctx) {
    if (!env.SUBSCRIBERS) return;
    let spot; try { spot = (await (await fetch('https://api.gold-api.com/price/XAU')).json()).price; } catch (e) { return; }
    if (!(spot > 0)) return;
    const PEG = { USD: 1, AED: 3.6725, SAR: 3.75, QAR: 3.64, BHD: 0.376, OMR: 0.3845 }; let fx = null;
    const rate = async c => { if (PEG[c]) return PEG[c]; if (!fx) { try { fx = (await (await fetch('https://api.frankfurter.dev/v1/latest?base=USD')).json()).rates || {}; } catch (e) { fx = {}; } } return fx[c]; };
    const KAR = { 24: 0.999, 22: 0.916, 21: 0.875, 18: 0.75 };
    let cursor;
    do {
      const l = await env.SUBSCRIBERS.list({ prefix: 'alert:', cursor });
      for (const k of l.keys) {
        const a = JSON.parse(await env.SUBSCRIBERS.get(k.name) || 'null'); if (!a || a.fired) continue;
        const r = await rate(a.cur); if (!r) continue;
        const now = (a.unit === 'oz' ? spot : spot / 31.1035 * KAR[a.karat]) * r;
        const hit = a.dir === 'above' ? now >= a.price : now <= a.price; if (!hit) continue;
        if (!env.RESEND_API_KEY || !env.ALERT_FROM) continue; // stored until email sending is switched on
        const what = a.unit === 'oz' ? 'Gold spot, per troy ounce' : `${a.karat} karat gold, per gram`;
        const fmt = v => new Intl.NumberFormat('en-GB', { style: 'currency', currency: a.cur, maximumFractionDigits: 2 }).format(v);
        const off = `https://goldsouk.com/api/alert/off?id=${a.id}&t=${a.tok}`;
        const html = `<div style="font-family:Georgia,serif;color:#0B0A0A;max-width:520px"><p style="letter-spacing:.3em">GOLD SOUK</p><p>${what} is now <b>${fmt(now)}</b>, ${a.dir} your alert of ${fmt(a.price)}.</p><p style="color:#67625C;font-size:13px">Spot price from gold-api.com at ${new Date().toUTCString()}${a.cur !== 'USD' ? ', converted at the ECB or pegged rate' : ''}. Shop prices add a making charge and, in the UAE, 5% VAT. This is information, not investment advice.</p><p><a href="https://goldsouk.com/gold-rate-dubai">Today's rates on goldsouk.com</a></p><p style="font-size:12px;color:#67625C">This alert has now been used. <a href="${off}">Remove it</a>.</p></div>`;
        const res = await fetch('https://api.resend.com/emails', { method: 'POST', headers: { authorization: 'Bearer ' + env.RESEND_API_KEY, 'content-type': 'application/json' }, body: JSON.stringify({ from: env.ALERT_FROM, to: [a.email], subject: `Gold ${a.dir} ${fmt(a.price)}: your Gold Souk alert`, html }) });
        if (res.ok) { a.fired = true; a.firedAt = new Date().toISOString(); a.firedPrice = now; await env.SUBSCRIBERS.put(k.name, JSON.stringify(a)); }
      }
      cursor = l.list_complete ? null : l.cursor;
    } while (cursor);
  }
};
