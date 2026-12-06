/* Gold Souk seasonal layer, shared by every page.
   Each season has a date window (MM-DD, inclusive, may wrap the year end).
   Winter: gentle snowfall over the whole page while scrolling, a snow drift on every photo band,
   and a snowy border with fir trees and a snowman above the footer.
   Off for visitors who ask for reduced motion (static decorations stay). ?season=winter previews it. */
(() => {
  const SEASONS = [{ name: 'winter', from: '12-01', to: '01-15' }];
  const now = new Date(), md = String(now.getMonth() + 1).padStart(2, '0') + '-' + String(now.getDate()).padStart(2, '0');
  const inWin = (f, t) => f <= t ? (md >= f && md <= t) : (md >= f || md <= t);
  const q = new URLSearchParams(location.search).get('season');
  const S = q ? SEASONS.find(z => z.name === q) : SEASONS.find(z => inWin(z.from, z.to));
  if (!S) return;
  document.documentElement.classList.add('season-' + S.name);
  const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;

  if (S.name === 'winter') {
    const drift = "data:image/svg+xml," + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 40" preserveAspectRatio="none"><path d="M0 40V22C60 12 120 26 190 18S320 6 400 16 520 30 610 20 760 8 850 17 990 28 1070 16 1160 10 1200 14V40Z" fill="#fff"/><path d="M0 40V30C90 24 180 34 300 29S520 22 640 30 860 36 980 28 1140 24 1200 28V40Z" fill="#eef1f4"/></svg>');
    const css = `
.season-winter .band::after{content:"";position:absolute;left:0;right:0;bottom:-1px;height:clamp(18px,2.6vw,34px);background:url("${drift}") bottom/100% 100% no-repeat;filter:drop-shadow(0 -2px 3px rgba(11,10,10,.18));pointer-events:none;z-index:2}
.season-winter .band figcaption{padding-bottom:calc(clamp(24px,4vw,48px) + 18px)}
.gs-xmas{position:relative;height:clamp(64px,8vw,96px);background:#fff;overflow:hidden}
.gs-xmas svg{position:absolute;left:0;bottom:0;width:100%;height:100%}
@keyframes gsl{0%,100%{opacity:.35}50%{opacity:1}}.gsl{animation:gsl 1.4s ease-in-out infinite;filter:drop-shadow(0 0 2px currentColor)}
@keyframes gsw{0%,100%{transform:rotate(-14deg)}50%{transform:rotate(22deg)}}@keyframes gsw2{0%,100%{transform:rotate(16deg)}50%{transform:rotate(-24deg)}}@keyframes gsn{0%,100%{transform:rotate(-7deg)}50%{transform:rotate(7deg)}}
.gsl-l{animation:gsw 1.3s ease-in-out infinite}.gsl-r{animation:gsw2 1.1s ease-in-out infinite}.gsh{animation:gsn 2.2s ease-in-out infinite}
.gs-band-deco{position:absolute;right:max(3vw,10px);bottom:clamp(4px,1vw,12px);width:clamp(140px,18vw,240px);height:clamp(64px,8.2vw,110px);z-index:3;pointer-events:none}.gs-band-deco svg{width:100%;height:100%;display:block}
#gs-snow{position:fixed;inset:0;width:100vw;height:100vh;pointer-events:none;z-index:60}`;
    const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

    // Footer: snowy border with fir trees, a snowman and a gold star, sitting on the noir footer
    const foot = document.querySelector('footer');
    if (foot) {
      const tree = (x, h) => { const w = h * .62; let s = `<rect x="${x - h * .04}" y="${100 - h * .14}" width="${h * .08}" height="${h * .14}" fill="#0B0A0A"/>`;
        for (let i = 0; i < 3; i++) { const y0 = 100 - h * .12 - i * h * .26, ww = w * (1 - i * .24); s += `<path d="M${x - ww / 2} ${y0}L${x} ${y0 - h * .42}L${x + ww / 2} ${y0}Z" fill="#0B0A0A"/><path d="M${x - ww / 2} ${y0}Q${x - ww * .25} ${y0 - h * .06} ${x} ${y0 - h * .02}Q${x + ww * .25} ${y0 - h * .07} ${x + ww / 2} ${y0}Z" fill="#fff"/>`; }
        const LC = ['#3b7bff', '#e3263b', '#ffffff', '#e8c779']; for (let i = 0; i < 3; i++) { const y0 = 100 - h * .12 - i * h * .26, ww = w * (1 - i * .24), hh = h * .42; for (let j = 0; j < 5 - i; j++) { const f = (j + .5) / (5 - i); s += `<circle class="gsl" style="animation-delay:-${((i * 7 + j * 3) % 10) / 10 * 1.6}s;animation-duration:${1.1 + ((i + j) % 4) * .35}s" cx="${x - ww / 2 * .82 + f * ww * .82}" cy="${y0 - hh * .18 - Math.abs(f - .5) * hh * .28 - ((j % 2) ? hh * .18 : 0)}" r="${Math.max(1.4, h * .03)}" fill="${LC[(i * 7 + j * 3 + x) % 4]}"/>`; } }
        const ty = 100 - h * .12 - 2 * h * .26 - h * .42; s += `<path d="M${x} ${ty - 6}l1.8 3.8 4.2.6-3 2.9.7 4.1-3.7-2-3.7 2 .7-4.1-3-2.9 4.2-.6z" fill="#B89A62"/>`; return s; };
      const man = (x, h) => { const r1 = h * .27, r2 = h * .2, r3 = h * .15, b = 100; const hy = b - 2 * r1 - 2 * r2 - r3 + 6, ay = b - 2 * r1 - r2 + 3;
        return `<g filter="url(#gsSh)"><circle cx="${x}" cy="${b - r1}" r="${r1}" fill="#fff"/><circle cx="${x}" cy="${ay}" r="${r2}" fill="#fff"/></g>
<g class="gsa gsl-l" style="transform-origin:${x - r2 * .85}px ${ay}px"><path d="M${x - r2 * .85} ${ay}L${x - r2 * 2} ${ay - r2 * .5}M${x - r2 * 1.7} ${ay - r2 * .4}L${x - r2 * 2.1} ${ay - r2 * .8}" stroke="#0B0A0A" stroke-width="1.4" stroke-linecap="round" fill="none"/></g>
<g class="gsa gsl-r" style="transform-origin:${x + r2 * .85}px ${ay}px"><path d="M${x + r2 * .85} ${ay}L${x + r2 * 2} ${ay - r2 * .5}M${x + r2 * 1.7} ${ay - r2 * .4}L${x + r2 * 2.1} ${ay - r2 * .8}" stroke="#0B0A0A" stroke-width="1.4" stroke-linecap="round" fill="none"/></g>
<rect x="${x - r2 * .85}" y="${ay - r2 * .55}" width="${r2 * 1.7}" height="${h * .05}" fill="#B89A62"/>
<g class="gsh" style="transform-origin:${x}px ${hy + r3}px"><circle cx="${x}" cy="${hy}" r="${r3}" fill="#fff" filter="url(#gsSh)"/><rect x="${x - r3 * .95}" y="${hy - r3 - 1.5}" width="${r3 * 1.9}" height="2" fill="#0B0A0A"/><rect x="${x - r3 * .6}" y="${hy - r3 - r3 * 1.1}" width="${r3 * 1.2}" height="${r3 * 1.1}" fill="#0B0A0A"/>
<circle cx="${x - r3 * .35}" cy="${hy - r3 * .15}" r="1.1" fill="#0B0A0A"/><circle cx="${x + r3 * .35}" cy="${hy - r3 * .15}" r="1.1" fill="#0B0A0A"/><path d="M${x} ${hy + r3 * .1}l${r3 * .75} ${r3 * .12}l${-r3 * .75} ${r3 * .1}z" fill="#B89A62"/></g>`; };
      const div = document.createElement('div'); div.className = 'gs-xmas'; div.setAttribute('aria-hidden', 'true');
      div.innerHTML = `<svg viewBox="0 0 1200 100" preserveAspectRatio="xMidYMax slice"><defs><filter id="gsSh"><feDropShadow dx="0" dy="1" stdDeviation="1.5" flood-color="#0B0A0A" flood-opacity=".3"/></filter></defs>
<path d="M0 100V78C80 70 160 84 260 76S420 64 520 74 700 88 800 78 980 66 1080 74 1170 80 1200 76V100Z" fill="#0B0A0A"/>
${tree(70, 74)}${tree(118, 52)}${man(160, 40)}${tree(1040, 52)}${man(1090, 36)}${tree(1136, 74)}
<path d="M0 100V86C90 80 200 92 320 86S560 78 680 86 900 94 1020 86 1160 82 1200 85V100Z" fill="#0B0A0A"/></svg>`;
      foot.parentNode.insertBefore(div, foot);
      // The same trees and snowmen on the snow drift of every photo band (right-hand side, clear of the captions)
      const sets = [[tree(40, 74), man(92, 40), tree(140, 56), tree(186, 80)], [tree(36, 58), tree(80, 82), man(130, 42), tree(176, 60)]];
      document.querySelectorAll('.band').forEach((b, bi) => { const d = document.createElement('div'); d.className = 'gs-band-deco'; d.setAttribute('aria-hidden', 'true');
        d.innerHTML = `<svg viewBox="0 0 220 100" preserveAspectRatio="xMaxYMax meet">${sets[bi % 2].join('')}</svg>`; b.appendChild(d); });
    }

    // Snowfall across the whole page while it is open and scrolled
    if (!RM) {
      const c = document.createElement('canvas'); c.id = 'gs-snow'; c.setAttribute('aria-hidden', 'true'); document.body.appendChild(c);
      const x = c.getContext('2d'); let W, H, D = Math.min(devicePixelRatio || 1, 2), fl = [], lastY = scrollY;
      const mk = (y0) => { const d = Math.random(); const near = d > .8; return { x: Math.random() * W, y: y0 ?? Math.random() * H, r: near ? 2.4 + Math.random() * 1.8 : .8 + Math.random() * 1.5, v: near ? 1 + Math.random() * .5 : .35 + Math.random() * .45, a: near ? .75 : .55 + Math.random() * .3, ph: Math.random() * 6.28, near }; };
      const size = () => { W = innerWidth; H = innerHeight; c.width = W * D; c.height = H * D; x.setTransform(D, 0, 0, D, 0, 0); fl = Array.from({ length: Math.round(Math.min(90, W * H / 14000)) }, () => mk()); };
      let last = 0;
      const tick = t => { if (document.hidden) { last = 0; return requestAnimationFrame(tick); } const dt = Math.min(50, t - (last || t)) / 16.7; last = t;
        const sy = scrollY, ds = (sy - lastY) * .15; lastY = sy; const wind = Math.sin(t / 7000) * .3 + Math.sin(t / 2300) * .12;
        x.clearRect(0, 0, W, H); x.shadowColor = 'rgba(11,10,10,.22)'; x.shadowBlur = 3;
        for (const f of fl) { f.y += f.v * dt - ds * (f.near ? 1 : .5); f.x += (wind + Math.sin(t / 1600 + f.ph) * .3) * dt;
          if (f.y > H + 6) Object.assign(f, mk(-6)); if (f.y < -8) Object.assign(f, mk(H + 4)); if (f.x < -6) f.x += W + 12; if (f.x > W + 6) f.x -= W + 12;
          x.fillStyle = `rgba(255,255,255,${f.a})`; x.beginPath(); x.arc(f.x, f.y, f.r, 0, 6.28); x.fill(); }
        requestAnimationFrame(tick); };
      addEventListener('resize', size, { passive: true }); size(); requestAnimationFrame(tick);
    }
  }
})();
