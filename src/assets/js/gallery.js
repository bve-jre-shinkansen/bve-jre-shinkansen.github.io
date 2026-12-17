/* Gallery filter: shows figures whose data-tags contain the selected tag. */
{
  const bar = document.querySelector('[data-gallery-filters]');
  const items = [...document.querySelectorAll('[data-gallery] figure')];
  const empty = document.querySelector('[data-gallery-empty]');
  if (bar && items.length) {
    bar.hidden = false;
    const apply = (tag) => {
      let n = 0;
      for (const f of items) {
        const show = !tag || f.dataset.tags.split(' ').includes(tag);
        f.hidden = !show; if (show) n++;
      }
      if (empty) empty.hidden = n > 0;
      for (const b of bar.querySelectorAll('button')) b.setAttribute('aria-pressed', String(b.dataset.tag === tag));
    };
    bar.addEventListener('click', (e) => {
      const b = e.target.closest('button'); if (b) apply(b.dataset.tag);
    });
  }
}
