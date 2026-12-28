// Eksport wnetrza do Blendera: node tools/spacer/eksport.mjs KATALOG [dom ...] -> <dom>.json (sciany, meble osobno, czapy scian)
import fs from 'fs'; import { zbuduj } from '../../src/skrypty/wnetrze/scena.js'; import { Bud, M, ciag, reset } from '../../src/skrypty/wnetrze/meble.js'; import { Dom, HS } from '../../src/skrypty/wnetrze/bryla.js';
const D = JSON.parse(fs.readFileSync('src/data/slonce-domy.json')), U = JSON.parse(fs.readFileSync('src/data/wnetrza.json')), [kat, ...id0] = process.argv.slice(2), ID = id0.length ? id0 : Object.keys(D), f = v => +v.toFixed(4);
const siat = g => Object.fromEntries(Object.entries(g).filter(([, q]) => q.i.length).map(([k, q]) => [k, { p: q.p.map(f), n: q.n.map(f), u: q.u.map(f), c: q.c.map(f), i: q.i }]));
for (const id of ID) {
  const u = U[id], sz = new Set(['ciag']), kop = {}; for (const k in M) { kop[k] = M[k].r; M[k].r = () => {}; }
  const s = zbuduj(id, D[id], { ...u, m: u.m.filter(m => !sz.has(m.k)), z: [], k: [], l: [] }); for (const k in M) M[k].r = kop[k];
  const dom = new Dom(id, D[id]), { xs, ys, zs, nx, ny, nz, C } = dom, cz = z => { let k = 0; while (k < nz - 1 && zs[k + 1] <= z) k++; const o = []; for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) if (C[(k * ny + j) * nx + i] === 1) o.push([i, j]); return o; };
  reset(id.length * 31 + 5);
  const meble = u.m.map(m => { const b = new Bud(); b.ust(0, 0, 'F'); m.k === 'ciag' ? ciag(b, m.o.mod, m.o.okna, m.o.wyspa) : M[m.k].r(b, { ...m.o }); const r = { k: m.k, x: m.x, y: m.y, z: m.z, o: m.o, p: m.p, g: siat(b.g) };
    if (['tv', 'lozko', 'stol'].includes(m.k)) { const os = m.z === 'P' || m.z === 'L', n = m.z, q = dom.sciany(m.p).filter(w => w.n === n && Math.abs(w.v - (os ? m.x : m.y)) < .1 && w.a <= (os ? m.y : m.x) && w.b >= (os ? m.y : m.x))[0]; if (q) r.sc = [q.a, q.b, q.okna.map(o => o.slice(0, 3))]; } return r; });
  fs.writeFileSync(`${kat}/${id}.json`, JSON.stringify({ id, t: dom.t, hs: HS, xs: xs.map(f), ys: ys.map(f), czapy: cz(1.5), skorupa: siat(s.g), okna: s.okna, okna0: dom.okna, meble, zaslony: u.z, lampy: u.l, pok: dom.pok.map(p => ({ nr: p.nr, n: p.nazwa, z: p.z, rola: p.rola, r: p.r, m2: p.m2 })) }));
  console.log(id, meble.length, Object.keys(s.g).join(' '));
}
