import { parse } from 'node-html-parser';
import { readFileSync } from 'node:fs';
import { GDZIE, DOMY } from '../data/portal.js';
const pliki = import.meta.glob('../tresc/*.html', { query: '?raw', import: 'default', eager: true });
const wym = JSON.parse(readFileSync('src/data/obrazy.json', 'utf8'));
export const surowe = n => { const t = pliki[`../tresc/${n}.html`]; if (t === undefined) throw new Error('Brak fragmentu: ' + n); return t; };
const ODS = { 'Przyłącza wg GESUT': 'gesut', 'Moc i bezpiecznik': 'moc', 'Wniosek do PGE online': 'pge-form', 'Wysokości, droga, podsypka': 'k-teren', 'Wnioski o warunki': 'k-wnioski', 'Dojazd i zjazd': 'k-drogi', 'Koszty i kredyt': 'f-energia', 'Technologia': 'tech' };
/** Znacznik obrazu z wersjami AVIF/WebP w dwóch szerokościach. */
export function obraz(plik, alt, { sizes = '(min-width:1100px) 800px, 100vw', lazy = true, cls = '' } = {}) {
  const n = plik.replace(/^img\//, '').replace(/\.\w+$/, ''), d = wym[n]; if (!d) throw new Error('Brak obrazu: ' + n);
  const set = e => d.s.map(w => `/img/${n}-${w}.${e} ${w}w`).join(', ');
  return `<picture><source type="image/avif" srcset="${set('avif')}" sizes="${sizes}"><img${cls ? ` class="${cls}"` : ''} src="/img/${n}-${d.s.at(-1)}.webp" srcset="${set('webp')}" sizes="${sizes}" width="${d.w}" height="${d.h}" alt="${alt}"${lazy ? ' loading="lazy" decoding="async"' : ' fetchpriority="high"'}></picture>`;
}
export const pelny = plik => { const n = plik.replace(/^img\//, '').replace(/\.\w+$/, ''); return `/img/${n}-${wym[n].s.at(-1)}.webp`; };
export function przerob(html, { historia = false } = {}) {
  if (!historia) for (const [k, id] of Object.entries(ODS)) html = html.replaceAll(`„${k}”`, `<a href="#${id}">„${k}”</a>`);
  const r = parse(html, { comment: true });
  for (const i of r.querySelectorAll('img')) { const src = i.getAttribute('src'); if (src?.startsWith('img/')) i.replaceWith(parse(obraz(src, i.getAttribute('alt') || ''))); }
  for (const b of r.querySelectorAll('[data-src]')) b.setAttribute('data-src', pelny(b.getAttribute('data-src')));
  for (const a of r.querySelectorAll('a')) { const h = a.getAttribute('href') || ''; if (h.startsWith('#')) { const g = GDZIE[h.slice(1)]; if (!g) throw new Error('Odsyłacz donikąd: ' + h); a.setAttribute('href', g); a.removeAttribute('data-jump'); } }
  for (const t of r.querySelectorAll('table')) { // podpisy komórek dla widoku kart na telefonie
    const gl = t.querySelectorAll('thead tr'); if (gl.length !== 1) continue;
    const n = gl[0].querySelectorAll('th,td').map(x => x.text.trim()); if (n.length < 3) { t.classList.add('wask'); continue; }
    if (t.querySelectorAll('tbody [colspan], tbody [rowspan]').length) continue;
    t.classList.add('karty');
    for (const w of t.querySelectorAll('tbody tr')) w.childNodes.filter(c => c.tagName).forEach((c, i) => { if (n[i] && c.tagName === 'TD') c.setAttribute('data-l', n[i]); });
  }
  return r.toString();
}
export const fragment = (n, o) => przerob(surowe(n), o);
/** Kolumna jednego domu z tabeli porównawczej → [nazwa, treść, uwaga]. */
export function kolumna(plik, k) {
  const r = parse(przerob(surowe(plik))), t = r.querySelector('table');
  return t.querySelectorAll('tbody tr').map(w => { const c = w.childNodes.filter(x => x.tagName); let v = c[k].innerHTML; if (/>jw\.</.test(v)) { let j = k; while (/>jw\.</.test(c[j].innerHTML)) j--; v = v.replace('>jw.<', '>' + c[j].text.trim().replace(/^[✔✘!]\s*/, '') + '<'); } return [c[0].innerHTML, v]; });
}
export function wizytowka(i) { return parse(surowe('tech-wniosek')).querySelectorAll('.verdict > div')[i].innerHTML; }
export { DOMY };
