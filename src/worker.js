// goldsouk.com Worker: static site from ./public, plus a small newsletter API.
// Subscribers are stored in the SUBSCRIBERS KV namespace (key "sub:<email>").
// Export: GET /api/subscribers.csv?token=... (token checked against ADMIN_TOKEN_SHA256).
const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
const sha256 = async t => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t)))].map(b => b.toString(16).padStart(2, '0')).join('');
const EMAIL = /^[^\s@]{1,64}@[^\s@]{1,190}\.[a-z]{2,24}$/i;

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.pathname === '/api/subscribe') {
      if (req.method !== 'POST') return json({ ok: false, error: 'Use POST.' }, 405);
      let b = {};
      try { b = (req.headers.get('content-type') || '').includes('json') ? await req.json() : Object.fromEntries(await req.formData()); } catch (e) { return json({ ok: false, error: 'Please check the address and try again.' }, 400); }
      if (b.website) return json({ ok: true }); // honeypot: bots fill the hidden field
      const email = String(b.email || '').trim().toLowerCase();
      if (!EMAIL.test(email)) return json({ ok: false, error: 'Please enter a valid email address.' }, 400);
      if (!env.SUBSCRIBERS) return json({ ok: false, error: 'Sign-up is briefly unavailable. Please try again later.' }, 503);
      const key = 'sub:' + email, had = await env.SUBSCRIBERS.get(key);
      if (!had) await env.SUBSCRIBERS.put(key, JSON.stringify({ email, at: new Date().toISOString(), source: String(b.source || '').slice(0, 120), country: (req.cf && req.cf.country) || '' }));
      return json({ ok: true });
    }
    if (url.pathname === '/api/subscribers.csv') {
      const tok = url.searchParams.get('token') || '';
      if (!env.ADMIN_TOKEN_SHA256 || !tok || (await sha256(tok)) !== env.ADMIN_TOKEN_SHA256) return json({ ok: false }, 403);
      let rows = ['email,subscribed_at,source,country'], cursor;
      do { const l = await env.SUBSCRIBERS.list({ prefix: 'sub:', cursor }); for (const k of l.keys) { const v = JSON.parse(await env.SUBSCRIBERS.get(k.name) || '{}'); rows.push([v.email, v.at, v.source, v.country].map(x => '"' + String(x || '').replace(/"/g, '""') + '"').join(',')); } cursor = l.list_complete ? null : l.cursor; } while (cursor);
      return new Response(rows.join('\n'), { headers: { 'content-type': 'text/csv; charset=utf-8', 'cache-control': 'no-store' } });
    }
    if (url.pathname === '/api/health') return json({ ok: true, kv: !!env.SUBSCRIBERS });
    return env.ASSETS.fetch(req);
  }
};
