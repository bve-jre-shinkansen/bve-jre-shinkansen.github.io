/* Vertical profile hover: shows km / height / gradient at the pointer. */
{
  for (const fig of document.querySelectorAll('[data-profile]')) {
    const svg = fig.querySelector('svg');
    const D = JSON.parse(fig.querySelector('.pf-data').textContent);
    const G = JSON.parse(fig.querySelector('.pf-geo').textContent);
    const hov = fig.querySelector('.pf-hover'), cross = hov.querySelector('line'), dot = hov.querySelector('circle');
    const tip = fig.querySelector('.pf-tip');
    const ja = G.lang === 'ja';
    const show = (e) => {
      const r = svg.getBoundingClientRect();
      const vx = ((e.clientX - r.left) / r.width) * G.W;
      const km = ((vx - G.L) / (G.W - G.L - G.R)) * G.kmMax;
      if (km < 0 || km > G.kmMax) return hide();
      let s = D[0];
      for (const d of D) { if (Math.abs(d[0] - km) < Math.abs(s[0] - km)) s = d; }
      const X = G.L + (s[0] / G.kmMax) * (G.W - G.L - G.R);
      const Y = G.top + G.H1 - (s[1] / G.zMax) * G.H1;
      cross.setAttribute('x1', X); cross.setAttribute('x2', X);
      dot.setAttribute('cx', X); dot.setAttribute('cy', Y);
      hov.removeAttribute('hidden');
      const g = s[2] > 0 ? '+' + s[2] : String(s[2]);
      tip.textContent = ja ? `${s[0].toFixed(1)} km　高低差 ${s[1]} m　勾配 ${g}‰` : `${s[0].toFixed(1)} km  height ${s[1]} m  gradient ${g}‰`;
      tip.hidden = false;
      tip.style.left = Math.min(Math.max(0, (X / G.W) * r.width - 90), r.width - 200) + 'px';
    };
    const hide = () => { hov.setAttribute('hidden', ''); tip.hidden = true; };
    svg.addEventListener('pointermove', show);
    svg.addEventListener('pointerdown', show);
    svg.addEventListener('pointerleave', hide);
  }
}
