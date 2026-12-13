(() => {
  const box = document.querySelector('.locale');
  const current = document.documentElement.lang.split('-')[0];
  const options = [...box.querySelectorAll('a')];
  const key = 'tcm-language';
  const save = lang => { try { localStorage.setItem(key,lang); } catch {} };
  const lookup = lang => options.find(a => a.dataset.lang === lang);
  const preferred = (navigator.languages || [navigator.language])
    .map(lang => lang.split('-')[0]).find(lang => lookup(lang));
  let saved;
  try { saved = localStorage.getItem(key); } catch {}
  for (const link of options) {
    const target = new URL(link.href);
    target.search = location.search;
    target.hash = location.hash;
    link.href = target.href;
  }
  // An explicit shared URL wins. Suggest a language on the English landing page.
  const choice = lookup(saved) || lookup(preferred);
  const hint = document.getElementById('suggestion');
  if (hint && choice && choice.dataset.lang !== current) {
    const link = choice.cloneNode(true);
    link.textContent = choice.dataset.offer;
    hint.prepend(link);
    hint.hidden = false;
    hint.querySelector('button').onclick = () => { hint.hidden = true; save(current); };
  }
  document.addEventListener('click', event => {
    const link = event.target.closest('a[data-lang]');
    if (link && !event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey) {
      save(link.dataset.lang);
      const slide = [...document.querySelectorAll('.thumb')].findIndex(x => x.getAttribute('aria-pressed') === 'true');
      const filter = document.querySelector('#songFilter')?.value;
      const type = document.querySelector('[data-filter][aria-pressed=true]')?.dataset.filter;
      const url = new URL(link.href);
      for (const key of ['slide','song','type','q']) url.searchParams.delete(key);
      if (slide > 0) url.searchParams.set('slide',slide);
      if (filter && filter !== 'all') url.searchParams.set('song',filter);
      if (type && (type !== 'all' || document.querySelector('#find').value)) {
        url.searchParams.set('type',type);
        url.searchParams.set('q',document.querySelector('#find').value);
      }
      link.href = url.href;
    }
    if (!box.contains(event.target)) box.open = false;
  });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && box.open) { box.open = false; box.querySelector('summary').focus(); }
  });
  box.addEventListener('toggle', () => {
    const nav = document.getElementById('mobileToggle');
    if (box.open && nav && document.getElementById('mobileMenu')?.offsetHeight) nav.click();
  });
  const params = new URLSearchParams(location.search);
  const slide = params.get('slide');
  if (slide && /^\d+$/.test(slide)) document.querySelectorAll('.thumb')[Number(slide)]?.click();
  const select = document.querySelector('#songFilter');
  if (select && [...select.options].some(o => o.value === params.get('song'))) {
    select.value = params.get('song');
    select.dispatchEvent(new Event('change'));
  }
  const input = document.getElementById('find');
  if (input && params.has('type')) {
    [...document.querySelectorAll('[data-filter]')].find(b => b.dataset.filter === params.get('type'))?.click();
    input.value = params.get('q') || '';
    input.dispatchEvent(new Event('input'));
  }
})();
