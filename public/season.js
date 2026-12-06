/* Gold Souk seasonal layer, shared by every page.
   Each season has a date window (MM-DD, inclusive, may wrap the year end). ?season=winter previews it.
   Winter (owner's decision, 6 December 2026): real six-armed snowflakes falling over the whole page at
   half the density of the home carousel, and Santa's sleigh, led by Rudolph, crossing the screen once a minute
   on every page. It starts after the page has loaded, pauses in background tabs, and is off for visitors who
   ask for reduced motion. */
(() => {
  const SEASONS = [{ name: 'winter', from: '12-01', to: '01-15' }];
  const now = new Date(), md = String(now.getMonth() + 1).padStart(2, '0') + '-' + String(now.getDate()).padStart(2, '0');
  const inWin = (f, t) => f <= t ? (md >= f && md <= t) : (md >= f || md <= t);
  const q = new URLSearchParams(location.search).get('season');
  const S = q ? SEASONS.find(z => z.name === q) : SEASONS.find(z => inWin(z.from, z.to));
  if (!S) return;
  document.documentElement.classList.add('season-' + S.name);
  if (S.name !== 'winter' || matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  const start = () => {
    const c = document.createElement('canvas'); c.id = 'gs-snow'; c.setAttribute('aria-hidden', 'true');
    c.style.cssText = 'position:fixed;inset:0;width:100vw;height:100vh;pointer-events:none;z-index:60';
    document.body.appendChild(c);
    const x = c.getContext('2d'); let W, H, D = Math.min(devicePixelRatio || 1, 2), fl = [];

    // snowflake sprites: six arms with side branches, five designs
    const SPR = [0, 1, 2, 3, 4].map(k => {
      const Z = 96, cv = document.createElement('canvas'); cv.width = cv.height = Z; const g = cv.getContext('2d'); g.translate(Z / 2, Z / 2);
      const R = Z * .42; g.lineCap = 'round'; g.shadowColor = 'rgba(11,10,10,.45)'; g.shadowBlur = 3; g.strokeStyle = '#fff'; g.fillStyle = '#fff';
      const br = [[[.35, .3], [.62, .24], [.82, .14]], [[.5, .42], [.78, .2]], [[.28, .2], [.48, .3], [.68, .22], [.86, .12]], [[.55, .36]], [[.4, .26], [.7, .3]]][k];
      for (let i = 0; i < 6; i++) {
        g.save(); g.rotate(i * Math.PI / 3); g.lineWidth = Z * .045; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -R); g.stroke(); g.lineWidth = Z * .032;
        for (const [p, l] of br) for (const sd of [-1, 1]) { g.beginPath(); g.moveTo(0, -R * p); g.lineTo(sd * R * l * .86, -R * p - R * l * .5); g.stroke(); }
        g.restore();
      }
      g.beginPath(); for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3 + Math.PI / 6; g[i ? 'lineTo' : 'moveTo'](Math.cos(a) * R * .16, Math.sin(a) * R * .16); } g.closePath(); g.fill(); return cv;
    });
    // light touch: smaller, softer flakes, so reading is never interrupted
    const SZ = [{ r: 1.8, v: .3, a: .5, w: .3 }, { r: 2.6, v: .4, a: .58, w: .27 }, { r: 3.6, v: .5, a: .65, w: .2 }, { r: 4.6, v: .62, a: .7, w: .13 }, { r: 5.8, v: .75, a: .72, w: .07 }, { r: 7, v: .9, a: .75, w: .03 }];
    const mk = y0 => { let u = Math.random(), i = 0; while (i < SZ.length - 1 && u > SZ[i].w) { u -= SZ[i].w; i++; } const z = SZ[i];
      return { x: Math.random() * W, y: y0 ?? Math.random() * H, r: z.r * (.85 + Math.random() * .3), v: z.v * (.85 + Math.random() * .3), a: z.a, spr: SPR[(Math.random() * SPR.length) | 0], rot: Math.random() * 6.28, spin: (Math.random() - .5) * .02, ph: Math.random() * 6.28, sw: .4 + Math.random() * .9, depth: i < 2 ? 0 : i < 4 ? 1 : 2 }; };
    // half the density of the home carousel (which uses one flake per 5,200 px², up to 170)
    const size = () => { W = innerWidth; H = innerHeight; c.width = W * D; c.height = H * D; x.setTransform(D, 0, 0, D, 0, 0); fl = Array.from({ length: Math.round(Math.min(55, W * H / 16000)) }, () => mk()); };

    // Santa's sleigh: a ten-frame galloping loop with Rudolph in front; his nose glows
    const GAL = new Image(); GAL.decoding = 'async'; GAL.src = '/images/santa-gallop-10.webp'; const GC = 2, GR = 5, GN = 10;
    const P = 60000, t0 = performance.now() - 52000; // first pass about 8 s after the snow starts
    const sleigh = t => {
      if (!(GAL.complete && GAL.naturalWidth)) return;
      const n = Math.floor((t - t0) / P), u = ((t - t0) % P) / P; if (u > .2) return; const k = u / .2, m = W < 700;
      const fw = GAL.naturalWidth / GC, fh = GAL.naturalHeight / GR, w = Math.min(W * (m ? .9 : .45), 820), h = w * fh / fw;
      // each pass flies at a different height (a third of the way up, two thirds up, then half way)
      // and alternates direction: right to left, then left to right
      const lvl = [2 / 3, 1 / 3, 1 / 2][((n % 3) + 3) % 3], ltr = ((n % 2) + 2) % 2 === 1;
      const X = ltr ? -w - 20 + k * (W + w + 40) : W + 20 - k * (W + w + 40), Y = H * lvl - h / 2 - Math.sin(k * Math.PI) * H * .04 + Math.sin(t / 520) * 4;
      if (ltr) { x.save(); x.translate(2 * X + w, 0); x.scale(-1, 1); }
      x.save(); x.globalAlpha = Math.min(1, k * 14, (1 - k) * 14);
      for (let j = 0; j < 14; j++) { const tx = X + w * .97 + j * 13 + Math.sin(t / 90 + j * 7) * 4, ty = Y + h * .62 + j * 1.6 + Math.sin(t / 230 + j) * 3;
        x.fillStyle = `rgba(255,244,214,${(.75 - j * .05) * x.globalAlpha})`; x.beginPath(); x.arc(tx, ty, Math.max(.4, 2.2 - j * .14), 0, 6.28); x.fill(); }
      const fi = Math.floor(t / 83.4) % GN; x.drawImage(GAL, (fi % GC) * fw, Math.floor(fi / GC) * fh, fw, fh, X, Y, w, h);
      const nx = X + w * .0142, ny = Y + h * .286, pu = .55 + .45 * Math.max(Math.sin(t / 180), Math.sin(t / 180 + 2.1) * .6), rr = Math.max(5, w * .014) * (1.4 + pu * 1.6);
      const ng = x.createRadialGradient(nx, ny, 0, nx, ny, rr); ng.addColorStop(0, `rgba(255,235,225,${.95 * pu})`); ng.addColorStop(.22, `rgba(255,40,30,${.9 * pu})`); ng.addColorStop(1, 'rgba(255,0,0,0)');
      x.globalCompositeOperation = 'lighter'; x.fillStyle = ng; x.beginPath(); x.arc(nx, ny, rr, 0, 6.28); x.fill(); x.restore();
      if (ltr) x.restore();
    };

    let last = 0;
    const tick = t => {
      if (document.hidden) { last = 0; return requestAnimationFrame(tick); }
      const dt = Math.min(50, t - (last || t)) / 16.7; last = t; x.clearRect(0, 0, W, H);
      const wind = Math.sin(t / 7000) * .35 + Math.sin(t / 2300) * .15;
      for (const f of fl) {
        f.y += f.v * dt; f.x += (wind * (.5 + f.depth * .5) + Math.sin(t / 1600 * f.sw + f.ph) * .35) * dt;
        if (f.x < -10) f.x += W + 20; if (f.x > W + 10) f.x -= W + 20; if (f.y > H + 10) Object.assign(f, mk(-10));
        f.rot += f.spin; const d = f.r * 2.4; x.save(); x.globalAlpha = f.a; x.translate(f.x, f.y); x.rotate(f.rot); x.drawImage(f.spr, -d / 2, -d / 2, d, d); x.restore();
      }
      sleigh(t); requestAnimationFrame(tick);
    };
    addEventListener('resize', size, { passive: true }); size(); requestAnimationFrame(tick);
  };
  const go = () => setTimeout(start, 1500);
  document.readyState === 'complete' ? go() : addEventListener('load', go, { once: true });
})();
