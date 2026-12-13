(() => {
  const menu = document.getElementById('mobileToggle');
  const panel = document.getElementById('mobileMenu');
  menu.setAttribute('aria-controls', panel.id);
  menu.setAttribute('aria-expanded', 'false');
  menu.addEventListener('click', () => {
    const open = !panel.classList.contains('hidden');
    menu.setAttribute('aria-expanded', String(open));
    menu.querySelector('.sr-only').textContent = open ? 'Close menu' : 'Open menu';
  });

  const slides = [...document.querySelectorAll('.slide')];
  if (slides.length) {
    const thumbs = [...document.querySelectorAll('.thumb')];
    const art = document.querySelector('.haze');
    let index = 0;
    function show(i) {
      index = (i + slides.length) % slides.length;
      slides.forEach((s, j) => {
        s.hidden = j !== index;
        thumbs[j].setAttribute('aria-pressed', String(j === index));
      });
      art.style.backgroundImage = 'url("' + slides[index].querySelector('img').src + '")';
    }
    thumbs.forEach((button, i) => button.onclick = () => show(i));
    document.querySelector('#prev').onclick = () => show(index - 1);
    document.querySelector('#next').onclick = () => show(index + 1);
    document.querySelector('.controls').hidden = false;
    // Keep vertical scrolling, pinch zoom and ordinary taps native.
    slides.forEach(slide => {
      const cover = slide.querySelector('.art');
      let start;
      cover.addEventListener('touchstart', event => {
        start = event.touches.length === 1 ? event.touches[0] : null;
      }, { passive: true });
      cover.addEventListener('touchcancel', () => { start = null; });
      cover.addEventListener('touchend', event => {
        const first = start;
        start = null;
        if (!first || event.touches.length) return;
        const end = event.changedTouches[0];
        const dx = end.clientX - first.clientX;
        const dy = end.clientY - first.clientY;
        if (Math.abs(dx) < 40 || Math.abs(dx) < 1.5 * Math.abs(dy)) return;
        event.preventDefault();
        show(index + (dx < 0 ? 1 : -1));
      }, { passive: false });
    });
    show(0);
  }

  const search = document.querySelector('#find');
  if (!search) return;
  const records = [...document.querySelectorAll('.record')];
  const filters = [...document.querySelectorAll('[data-filter]')];
  const reset = document.querySelector('.reset');
  const normalize = s => s.toLowerCase().replace(/[^a-z0-9]/g, '');
  let category = 'all';
  function update() {
    const query = normalize(search.value);
    let count = 0;
    records.forEach(card => {
      const match = category === 'all' || card.dataset.type === category;
      card.hidden = !match || !normalize(card.querySelector('h2').textContent).includes(query);
      if (!card.hidden) count++;
    });
    filters.forEach(btn => btn.setAttribute('aria-pressed', String(btn.dataset.filter === category)));
    document.querySelector('.count').textContent = count ? count + (count === 1 ? ' result' : ' results') : 'No matches. Try another title or clear the filters.';
    reset.hidden = count > 0;
  }
  filters.forEach(btn => btn.onclick = () => { category = btn.dataset.filter; update(); });
  search.addEventListener('input', update);
  reset.onclick = () => { search.value = ''; category = 'all'; update(); search.focus(); };
  document.querySelector('.tools').hidden = false;
  update();
})();
