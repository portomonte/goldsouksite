/* Gold Souk seasonal layer, shared by every page.
   Each season has a date window (MM-DD, inclusive, may wrap the year end).
   It only marks the page with the season's class; the festive scene itself lives in the home-page carousel.
   ?season=winter previews it. */
(() => {
  const SEASONS = [{ name: 'winter', from: '12-01', to: '01-15' }];
  const now = new Date(), md = String(now.getMonth() + 1).padStart(2, '0') + '-' + String(now.getDate()).padStart(2, '0');
  const inWin = (f, t) => f <= t ? (md >= f && md <= t) : (md >= f || md <= t);
  const q = new URLSearchParams(location.search).get('season');
  const S = q ? SEASONS.find(z => z.name === q) : SEASONS.find(z => inWin(z.from, z.to));
  if (!S) return;
  document.documentElement.classList.add('season-' + S.name);
  const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Festive animation (snow, snowmen, trees, Santa) runs only in the top carousel on the home page.
  // The rest of the site stays as normal, by the owner's decision of 6 December 2026.
})();
