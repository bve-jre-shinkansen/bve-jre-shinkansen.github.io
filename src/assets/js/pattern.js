/* Pattern figure hover: shows what each step or mark is. */
{
  for (const fig of document.querySelectorAll('[data-pattern]')) {
    const svg = fig.querySelector('svg'), tip = fig.querySelector('.pf-tip');
    const show = (e) => {
      const t = e.target.closest('[data-tip]');
      if (!t) { tip.hidden = true; return; }
      tip.textContent = t.dataset.tip; tip.hidden = false;
      const r = fig.getBoundingClientRect();
      tip.style.left = Math.min(Math.max(0, e.clientX - r.left - 100), r.width - 260) + 'px';
    };
    svg.addEventListener('pointermove', show);
    svg.addEventListener('pointerdown', show);
    svg.addEventListener('pointerleave', () => { tip.hidden = true; });
  }
}
