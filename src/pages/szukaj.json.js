import { STRONY, DOMY, GDZIE } from '../data/portal.js';
import { surowe } from '../lib/tresc.js';
import { parse } from 'node-html-parser';
export function GET() {
  const out = [];
  const dodaj = (html, u, st) => { let h = '', t = []; const zap = () => { const x = t.join(' ').replace(/\s+/g, ' ').trim(); if (x) out.push({ u, s: st, h, t: x }); t = []; };
    const idz = n => { for (const c of n.childNodes) { if (!c.tagName) continue; if (/^H[234]$/.test(c.tagName)) { zap(); h = c.text.trim(); } else if (/^(P|LI|TR|DD|FIGCAPTION|STRONG)$/.test(c.tagName)) t.push(c.structuredText.replace(/\n/g, ' ')); else idz(c); } }; idz(parse(html)); zap(); };
  for (const [slug, p] of Object.entries(STRONY)) for (const [f, id] of p.s) if (f !== 'historia' && GDZIE[id].startsWith(`/${slug}/#`)) dodaj(surowe(f), GDZIE[id], p.t);
  for (const d of DOMY.filter(d => d.tab)) out.push({ u: `/domy/${d.slug}/`, s: d.nazwa, h: `${d.firma} ${d.nazwa}`, t: `${d.firma} ${d.nazwa} ${d.nazwa.replace('.', '')} – ${d.haslo}. Powierzchnia ${d.metraz}, obrys ${d.obrys}, garaż: ${d.garaz}, dach ${d.dach}, cena ${d.cena} (${d.cenaOpis}). ${d.plusy.join(' ')} ${d.ryzyka.join(' ')}` });
  for (const d of DOMY.filter(d => !d.tab)) for (const p of ['2221', '2224']) dodaj(surowe(`dom-${d.id}-${p}`), `/domy/${d.slug}/#dz${p}`, d.nazwa);
  out.push({ u: '/slonce/', s: 'Słońce w domu', h: 'Symulator nasłonecznienia', t: 'Symulator nasłonecznienia: godziny słońca w kuchni, salonie, sypialni, pokoju dziecka i na tarasie, pory roku, obrót domu, cień, ocena ustawień A, B, C i D.' });
  for (const d of DOMY) out.push({ u: `/spacer/?dom=${d.id}`, s: 'Spacer po domu', h: `Spacer po domu ${d.nazwa}`, t: `Wirtualny spacer po domu ${d.firma} ${d.nazwa}: umeblowane wnętrza, meble, salon, kuchnia, spiżarnia, garderoba, sypialnia, pokoje dzieci, łazienki, pomieszczenie techniczne i garaż, dzień i wieczór.` });
  return new Response(JSON.stringify(out));
}
