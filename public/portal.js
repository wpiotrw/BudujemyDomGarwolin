// Zachowanie portalu: motyw, okna, wyszukiwarka, powiększanie obrazów, warianty domu, spis treści.
(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], R = document.documentElement;
  const plynnie = f => document.startViewTransition && !matchMedia('(prefers-reduced-motion:reduce)').matches ? document.startViewTransition(f) : f();
  let lupa = [], ktory = 0, baza = null;
  const pokazLupe = i => { ktory = (i + lupa.length) % lupa.length; const b = lupa[ktory], im = $('img', b); $('#lupai').src = b.dataset.src; $('#lupai').alt = im.alt; $('#lupai').className = ''; $('#lupat').textContent = im.alt; };
  // „Wróć”: poprzednia strona portalu (pomija skoki do sekcji); bez historii działa zwykły link do działu
  const wstecz = e => { const n = window.navigation; if (!n?.entries || e.ctrlKey || e.metaKey || e.shiftKey) return; const l = n.entries(), i = n.currentEntry?.index ?? -1; for (let j = i - 1; j >= 0; j--) if (l[j].url && new URL(l[j].url).pathname !== location.pathname) { e.preventDefault(); history.go(j - i); return; } };
  document.addEventListener('click', e => {
    if (e.target.closest('[data-wroc]')) return wstecz(e);
    const t = e.target, b = t.closest('button');
    if (t.closest('dialog a')) t.closest('dialog').close();
    if (t.tagName === 'DIALOG') return t.close();
    if (t.id === 'lupai') return t.classList.toggle('duzy');
    if (!b) return;
    if (b.dataset.zamknij !== undefined) b.closest('dialog').close();
    if (b.dataset.motyw !== undefined) { const n = R.dataset.theme === 'dark' ? 'light' : 'dark'; R.dataset.theme = n; try { localStorage.setItem('dg-theme', n); } catch {} }
    if (b.dataset.wiecej !== undefined) $('#wiecej').showModal();
    if (b.dataset.szukaj !== undefined) { $('#szukaj').showModal(); $('#q').focus(); wczytaj(); }
    if (b.classList.contains('zoom')) { lupa = $$('.zoom').filter(x => x.offsetParent && getComputedStyle(x).visibility !== 'hidden'); pokazLupe(lupa.indexOf(b)); $('#lupa').showModal(); }
    if (b.dataset.lp) pokazLupe(ktory + +b.dataset.lp);
    if (b.dataset.war || b.dataset.uj) { $$('button', b.closest('.seg')).forEach(x => x.setAttribute('aria-pressed', x === b)); const w = $('[data-war][aria-pressed=true]').dataset.war + $('[data-uj][aria-pressed=true]').dataset.uj; $$('[data-scena] figure').forEach(f => f.classList.toggle('on', f.dataset.w === w)); }
    if (b.closest('[data-rzut]') && b.dataset.p) wskaz(b.closest('[data-rzut]'), b.dataset.p, true);
    if (b.closest('.vt')) { const p = b.closest('.hpanel'); plynnie(() => { $$('.vt button', p).forEach(x => x.setAttribute('aria-pressed', x === b)); $$('.vpanel', p).forEach(v => v.hidden = v.dataset.vp !== b.dataset.v); }); }
  });
  const wskaz = (z, p, stale) => { $$('.pok,.rzsvg text[data-p],.rzlista button', z).forEach(x => { x.classList.toggle('tu', x.dataset.p === p); if (stale && x.tagName === 'BUTTON') x.setAttribute('aria-pressed', x.dataset.p === p); }); if (stale) z.dataset.wyb = p; const b = $(`.rzlista button[data-p="${p}"]`, z); if (b) { const i = $('.rzinfo', z); $('b', i).textContent = $('span', b).textContent + ' – ' + $('b', b).textContent; $('span', i).textContent = b.dataset.st; } };
  $$('[data-rzut]').forEach(z => { z.addEventListener('click', e => { const g = e.target.closest('.pok'); if (g) wskaz(z, g.dataset.p, true); }); z.addEventListener('pointerover', e => { const g = e.target.closest('.pok,.rzlista button'); if (g && e.pointerType === 'mouse') wskaz(z, g.dataset.p); }); z.addEventListener('pointerleave', () => z.dataset.wyb && wskaz(z, z.dataset.wyb)); });
  document.addEventListener('keydown', e => { if ($('#lupa').open && /Arrow(Left|Right)/.test(e.key)) pokazLupe(ktory + (e.key === 'ArrowRight' ? 1 : -1)); if (e.key === '/' && !/INPUT|TEXTAREA/.test(e.target.tagName)) { e.preventDefault(); $('[data-szukaj]').click(); } });
  const bez = s => s.toLowerCase().replace(/ł/g, 'l').normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  async function wczytaj() { if (!baza) { baza = (await (await fetch(window.SZUKAJ || '/szukaj.json')).json()).map(x => ({ ...x, n: bez(x.h + ' ' + x.t), hn: bez(x.h) })); szukaj(); } }
  function szukaj() {
    const q = bez($('#q').value.trim()), w = $('#wyniki'); if (!baza || q.length < 2) { w.textContent = ''; return; }
    const sl = q.split(/\s+/), r = baza.filter(x => sl.every(s => x.n.includes(s))).map(x => ({ x, p: sl.filter(s => x.hn.includes(s)).length })).sort((a, b) => b.p - a.p).slice(0, 25);
    w.innerHTML = r.length ? r.map(({ x }) => { const i = Math.max(0, bez(x.t).indexOf(sl[0]) - 50), f = x.t.slice(i, i + 170), k = bez(f).indexOf(sl[0]); return `<a href="${x.u}"><b>${esc(x.h || x.s)}</b> · ${esc(x.s)}<span>${i ? '…' : ''}${k < 0 ? esc(f) : esc(f.slice(0, k)) + '<mark>' + esc(f.slice(k, k + sl[0].length)) + '</mark>' + esc(f.slice(k + sl[0].length))}…</span></a>`; }).join('') : '<p>Brak wyników. Spróbujcie krótszego słowa.</p>';
  }
  $('#q').addEventListener('input', szukaj);
  window.portalStrona = () => { const l = $$('.spis a').filter(a => a.offsetParent); if (!l.length) return; const m = new Map(l.map(a => [document.getElementById(a.hash.slice(1).split('--').pop()), a]));
    const io = new IntersectionObserver(es => { for (const e of es) if (e.isIntersecting) { l.forEach(a => a.classList.remove('tu')); const a = m.get(e.target); a.classList.add('tu'); if (innerWidth <= 1020) a.parentNode.scrollTo({ left: a.offsetLeft - 60 }); } }, { rootMargin: '-140px 0px -65% 0px' }); m.forEach((_, s) => s && io.observe(s)); };
  portalStrona();
})();
// tabele szersze niż ekran: podpowiedź o przesuwaniu i zamrożona pierwsza kolumna (telefon.css)
(() => { const f = () => document.querySelectorAll('.tw').forEach(t => { t.classList.remove('szeroka'); t.classList.toggle('szeroka', t.scrollWidth > t.clientWidth + 4); }); addEventListener('load', f); addEventListener('resize', f); })();
