// Silnik nasłonecznienia: układ rzutu (x w prawo, y w stronę frontu, z w górę, metry).
// Promień z punktu okna lub tarasu do słońca sprawdzamy ze ścianami (wielokąt o wysokości h) i dachem czterospadowym z okapem.
const R = Math.PI / 180, SZ = 51.8808, DL = 21.6331;
export const USTAWIENIA = { A: { f: 330, l: false, n: '2221' }, B: { f: 60, l: false, n: '2221' }, C: { f: 150, l: false, n: '2224' }, D: { f: 60, l: false, n: '2224' } };
// raport liczył wariant A dla odbicia lustrzanego projektu
export const RAPORT = { ...USTAWIENIA, A: { f: 330, l: true, n: '2221' } };
export const letni = dn => dn >= 87 && dn < 304; // 28 marca – 30 października 2027
export const dzienRoku = (m, d) => Math.round((Date.UTC(2027, m - 1, d) - Date.UTC(2027, 0, 0)) / 864e5);
export const dataDnia = dn => new Date(Date.UTC(2027, 0, dn));
export function slonce(dn, godz) {
  const utc = letni(dn) ? 2 : 1, jd = Date.UTC(2027, 0, dn) / 864e5 + 2440587.5 + (godz - utc) / 24, T = (jd - 2451545) / 36525;
  const L = (280.46646 + T * 36000.76983) % 360, M = (357.52911 + T * 35999.05029) * R, e = .016708634 - T * .000042037;
  const C = Math.sin(M) * (1.914602 - T * .004817) + Math.sin(2 * M) * .019993 + Math.sin(3 * M) * .000289, om = (125.04 - 1934.136 * T) * R, l = (L + C - .00569 - .00478 * Math.sin(om)) * R;
  const ob = (23.439291 - T * .0130042 + .00256 * Math.cos(om)) * R, dek = Math.asin(Math.sin(ob) * Math.sin(l)), y = Math.tan(ob / 2) ** 2, L0 = L * R;
  const rc = 4 / R * (y * Math.sin(2 * L0) - 2 * e * Math.sin(M) + 4 * e * y * Math.sin(M) * Math.cos(2 * L0) - .5 * y * y * Math.sin(4 * L0) - 1.25 * e * e * Math.sin(2 * M));
  const h = (((godz - utc) * 60 + rc + 4 * DL) / 4 - 180) * R, f = SZ * R, el = Math.asin(Math.sin(f) * Math.sin(dek) + Math.cos(f) * Math.cos(dek) * Math.cos(h));
  return { az: (Math.atan2(Math.sin(h), Math.cos(h) * Math.sin(f) - Math.tan(dek) * Math.cos(f)) / R + 540) % 360, el: el / R };
}
export function wschodZachod(dn) { let a = null, b = null; for (let t = 2; t < 23; t += 1 / 60) { const e = slonce(dn, t).el > -.833; if (e && a === null) a = t; if (!e && a !== null && b === null) b = t; } return [a, b]; }
// kierunek do słońca w układzie rzutu; f – azymut frontu (+y), l – odbicie lustrzane
export function kierunek({ az, el }, f, l) { const c = Math.cos(el * R); return [Math.cos((az - (l ? f + 90 : f - 90)) * R) * c, Math.cos((az - f) * R) * c, Math.sin(el * R)]; }

export function przygotuj(H, opcje = {}) {
  const sc = H.s.map(([h, p]) => ({ h, e: p.map((a, i) => [a, p[(i + 1) % p.length]]) }));
  const da = opcje.bezDachu ? [] : H.d.map(([x0, y0, x1, y1, z, p, ov, typ = 'h']) => ({ x0: x0 - ov, y0: y0 - ov, x1: x1 + ov, y1: y1 + ov, z, typ, gora: z + p, k: typ === 'f' ? 0 : Math.tan(p * R) })) /* typ: h – czterospadowy, x/y – dwuspadowy z kalenicą wzdłuż osi, f – płaski (p = grubość) */;
  const pl = opcje.zadaszenie ? H.t.map(([a, b, c, d]) => [a, b, c, d, 2.75]) : [];
  return { sc, da, pl };
}
export function zasloniete(g, x, y, z, [dx, dy, dz]) {
  if (dz <= .02) return true;
  for (const { h, e } of g.sc) for (const [[ax, ay], [bx, by]] of e) {
    const ex = bx - ax, ey = by - ay, m = dx * ey - dy * ex; if (Math.abs(m) < 1e-9) continue;
    const t = ((ax - x) * ey - (ay - y) * ex) / m, u = ((ax - x) * dy - (ay - y) * dx) / m; if (t > .004 && u >= 0 && u <= 1 && z + t * dz < h) return true;
  }
  for (const d of g.da) { // bryła wypukła: spód na wysokości okapu i cztery połacie
    let a = 0, b = 1e9; const cl = (p, q) => { if (Math.abs(q) < 1e-9) { if (p < 0) b = -1; } else if (q > 0) a = Math.max(a, -p / q); else b = Math.min(b, -p / q); }; // p + q·t >= 0
    cl(z - d.z, dz);
    if (d.typ === 'h' || d.typ === 'y') { cl(d.z + d.k * (x - d.x0) - z, d.k * dx - dz); cl(d.z + d.k * (d.x1 - x) - z, -d.k * dx - dz); } else { cl(x - d.x0, dx); cl(d.x1 - x, -dx); }
    if (d.typ === 'h' || d.typ === 'x') { cl(d.z + d.k * (y - d.y0) - z, d.k * dy - dz); cl(d.z + d.k * (d.y1 - y) - z, -d.k * dy - dz); } else { cl(y - d.y0, dy); cl(d.y1 - y, -dy); }
    if (d.typ === 'f') cl(d.gora - z, -dz);
    if (b > a + 1e-4) return true;
  }
  for (const [x0, y0, x1, y1, h] of g.pl) if (z < h) { const t = (h - z) / dz, q = x + t * dx, w = y + t * dy; if (q >= x0 && q <= x1 && w >= y0 && w <= y1) return true; }
  return false;
}
const normalna = o => o[0] === 'y' ? [0, o[7]] : [o[7], 0];
// udział szyby w słońcu, 0–1; kąt padania na ścianę co najmniej 5°, słońce wyżej niż 3°
export function okno(g, o, s, el) {
  const [nx, ny] = normalna(o), c = s[0] * nx + s[1] * ny; if (el < 3 || c < .0872) return 0;
  const [f, v, a, b, z, h] = o; let n = 0, k = 0;
  for (let i = 0; i < 6; i++) for (let j = 0; j < 4; j++) { const q = a + (b - a) * (i + .5) / 6, w = z + h * (j + .5) / 4; k++; if (!zasloniete(g, (f === 'y' ? q : v) + nx * .02, (f === 'y' ? v : q) + ny * .02, w, s)) n++; }
  return n / k;
}
const wPok = (p, x, y) => p.r.some(([a, b, c, d]) => x > a && x < c && y > b && y < d);
export function pokojeZOknami(H) {
  return H.p.map((p, i) => ({ i, p, o: p.z === 'gar' ? [] : H.o.filter(o => { if (o[6] === 'garage' || o[6] === 'door') return false; const [nx, ny] = normalna(o), q = (o[2] + o[3]) / 2; const w = g => H.p.findIndex(r => wPok(r, (o[0] === 'y' ? q : o[1]) - nx * g, (o[0] === 'y' ? o[1] : q) - ny * g)), k = w(.3); return (k < 0 ? w(1.3) : k) === i; }) })).filter(q => q.o.length);
}
export function taras(g, H, s, el) { if (el < 3) return 0; let n = 0, k = 0; for (const [a, b, c, d] of H.t) for (let i = 0; i < 6; i++) for (let j = 0; j < 6; j++) { k++; if (!zasloniete(g, a + (c - a) * (i + .5) / 6, b + (d - b) * (j + .5) / 6, .3, s)) n++; } return n / k; }
// przebieg dnia: co 10 minut udział najlepiej oświetlonego okna w każdym pokoju i nasłoneczniona część tarasu
const KROK = 1 / 6;
export function dzien(H, dn, f, l, opcje, g = przygotuj(H, opcje), pok = pokojeZOknami(H), krok = KROK) {
  const t = [], w = pok.map(() => []), ta = [];
  for (let q = 4; q <= 21.5; q += krok) { const p = slonce(dn, q), s = kierunek(p, f, l); t.push(q); pok.forEach((r, i) => w[i].push(p.el < 3 ? 0 : Math.max(...r.o.map(o => okno(g, o, s, p.el))))); ta.push(taras(g, H, s, p.el)); }
  return { t, w, ta, krok };
}
const PD = (() => { const [a, b] = wschodZachod(80); return (a + b) / 2; })(); // górowanie słońca 21 marca
const PROG = .25, godz = (d, v, a = 0, b = 24, pr = PROG) => v.reduce((s, u, i) => s + (u >= pr && d.t[i] >= a && d.t[i] < b ? d.krok : 0), 0);
export const ROLE = { salon: 'Salon', kuchnia: 'Kuchnia', dzieci: 'Pokój dziecka', sypialnia: 'Sypialnia', inne: '' };
export function rola(p, H) { if (/gościnn/i.test(p.n)) return 'inne'; if (p.z === 'd') return /kuchnia/i.test(p.n) ? 'kuchnia' : 'salon'; if (p.z !== 'n') return 'inne'; if (/sypialnia/i.test(p.n)) return 'sypialnia'; const n = H.p.filter(q => q.z === 'n'), m = q => parseFloat(q.m2.replace(',', '.')); return n.some(q => /sypialnia/i.test(q.n)) || m(p) < Math.max(...n.map(m)) || n.find(q => m(q) === m(p)) !== p ? 'dzieci' : 'sypialnia'; }
const WAGA = { salon: 3, kuchnia: 1, dzieci: 1.5, sypialnia: 1.5, taras: 2 }, o1 = x => Math.max(0, Math.min(1, x));
export const DNI3 = { r: dzienRoku(3, 21), l: dzienRoku(6, 21), z: dzienRoku(12, 21) };
export function ocen(H, f, l, opcje = {}, role = {}, krok = KROK) {
  const g = przygotuj(H, opcje), pok = pokojeZOknami(H), D = Object.fromEntries(Object.entries(DNI3).map(([k, dn]) => [k, dzien(H, dn, f, l, opcje, g, pok, krok)])); let su = 0, wa = 0;
  const pokoje = pok.map((r, i) => { const ro = role[r.i] || rola(r.p, H), G = { r: godz(D.r, D.r.w[i]), l: godz(D.l, D.l.w[i]), z: godz(D.z, D.z.w[i]), rano: godz(D.r, D.r.w[i], 0, 11), wiecz: godz(D.l, D.l.w[i], 15), norma: godz(D.r, D.r.w[i], PD - 5, PD + 5) }; let q = null;
    if (ro === 'salon') q = .5 * o1(G.z / 4) + .5 * o1(G.r / 5) - .25 * o1(G.wiecz / 5); if (ro === 'kuchnia') q = .3 + .7 * o1(G.rano / 2.5) - .3 * o1(G.wiecz / 5); if (ro === 'dzieci') q = .8 * o1(G.r / 3) + .2 * o1(G.z / 2) - .3 * o1(G.wiecz / 4); if (ro === 'sypialnia') q = .6 * o1(G.rano / 2) + .4 * o1(G.r / 3) - .4 * o1(G.wiecz / 4);
    if (q !== null) { q = o1(q); su += q * WAGA[ro]; wa += WAGA[ro]; } return { i: r.i, p: r.p, ro, G, q }; });
  const T = { r: godz(D.r, D.r.ta, 0, 24, .5), l: godz(D.l, D.l.ta, 0, 24, .5), z: godz(D.z, D.z.ta, 0, 24, .5), wiecz: godz(D.l, D.l.ta, 15, 24, .5) }, qt = o1(.6 * o1(T.r / 5) + .4 * o1(T.wiecz / 3)); su += qt * WAGA.taras; wa += WAGA.taras;
  return { pokoje, taras: { G: T, q: qt }, suma: Math.round(100 * su / wa) };
}
export const STRONY = [['N', 330, 'północy'], ['E', 60, 'wschodu'], ['S', 150, 'południa'], ['W', 240, 'zachodu']]; // ściany równoległe do granic działek
// środek domu w układzie działki: X wzdłuż ulicy, Y w głąb (0 = granica od ulicy); działka 30,5 × 36 m
export function miejsce(H, baza, f, l) {
  const PW = 30.5, PD = 36, bz = baza < 'C', ax = bz ? 240 : 60, ay = bz ? 150 : 330, q = USTAWIENIA[baza], bok = baza === 'B' || baza === 'D', fo = Math.min(7.5, 26.5 - H.D);
  let x = bok ? (baza === 'B' ? fo + H.D / 2 : PW - fo - H.D / 2) : l ? (H.mx ?? 4) + H.W / 2 : PW - (H.mx ?? 4) - H.W / 2, y = 6 + (bok ? H.W : H.D) / 2; const nr = [];
  for (const [, p] of H.s) for (const [px, py] of p) { const dx = px - H.W / 2, dy = py - H.D / 2, ex = (l ? f + 90 : f - 90) * R, ey = f * R, e = dx * Math.sin(ex) + dy * Math.sin(ey), n = dx * Math.cos(ex) + dy * Math.cos(ey); nr.push([e * Math.sin(ax * R) + n * Math.cos(ax * R), e * Math.sin(ay * R) + n * Math.cos(ay * R)]); }
  const a = Math.min(...nr.map(p => p[0])), b = Math.max(...nr.map(p => p[0])), c = Math.min(...nr.map(p => p[1])), d = Math.max(...nr.map(p => p[1]));
  if (q.f !== f || q.l !== l) { x = b - a > PW - 8 ? PW / 2 - (a + b) / 2 : Math.min(PW - 4 - b, Math.max(4 - a, x)); y = d - c > PD - 10 ? PD / 2 - (c + d) / 2 : Math.max(6 - c, Math.min(y, PD - 4 - d)); }
  return { x, y, bok: Math.min(x + a, PW - x - b), tyl: PD - y - d, ulica: y + c };
}
// plamy światła na podłodze (układ rzutu): lista czworokątów dla oświetlonych części okna
export function plamy(g, o, s, el) {
  const [nx, ny] = normalna(o), c = s[0] * nx + s[1] * ny, w = []; if (el < 3 || c < .0872) return w; const [f, v, a, b, z, h] = o, kx = -s[0] / s[2], ky = -s[1] / s[2];
  for (let i = 0; i < 6; i++) for (let j = 0; j < 4; j++) { const q0 = a + (b - a) * i / 6, q1 = a + (b - a) * (i + 1) / 6, z0 = z + h * j / 4, z1 = z + h * (j + 1) / 4, q = (q0 + q1) / 2, m = (z0 + z1) / 2; if (zasloniete(g, (f === 'y' ? q : v) + nx * .02, (f === 'y' ? v : q) + ny * .02, m, s)) continue; w.push([[q0, z0], [q1, z0], [q1, z1], [q0, z1]].map(([t, u]) => [(f === 'y' ? t : v) + kx * u, (f === 'y' ? v : t) + ky * u])); }
  return w;
}
// lepsza z dwóch wersji projektu (zwykła lub odbita) dla podanej strony wejścia
export function strona(H, f, opcje, role) { const a = ocen(H, f, false, opcje, role), b = ocen(H, f, true, opcje, role); const sa = o => o.pokoje.filter(q => q.ro === 'salon').reduce((x, q) => x + q.G.r, 0); return b.suma > a.suma || (b.suma === a.suma && sa(b) > sa(a)) ? { ...b, l: true } : { ...a, l: false }; }
// --- rekomendacje: miary dla jednego ustawienia, potem ocena według wybranych priorytetów
const GRILL = [16, 20];
function cienTarasu(g, r, f, l) { let c = 0, k = 0; const [a, b, x, y] = r; for (let t = GRILL[0]; t <= GRILL[1]; t += .5) { const p = slonce(DNI3.l, t), s = kierunek(p, f, l); for (let i = 0; i < 6; i++) for (let j = 0; j < 6; j++) { k++; if (p.el < 3 || zasloniete(g, a + (x - a) * (i + .5) / 6, b + (y - b) * (j + .5) / 6, .9, s)) c++; } } return c / k; }
export function miary(H, f, l) {
  const o = ocen(H, f, l, {}, {}, 1 / 3), g = przygotuj(H), gz = przygotuj(H, { zadaszenie: true }), azT = ([a, , c]) => { const s = (a + c) / 2, k = l ? 90 : -90; return (s < 0 ? f - k : s > Math.max(...H.s[0][1].map(p => p[0])) ? f + k : f + 180) + 360; };
  return { f, l, pok: o.pokoje, tar: H.t.map((r, i) => ({ az: azT(r) % 360, n: H.tn?.[i], cien: cienTarasu(g, r, f, l), zad: cienTarasu(gz, r, f, l) })) };
}
export const PRIORYTETY = { dzieci: 'Jasne pokoje dzieci', grill: 'Cień na popołudniowego grilla', salon: 'Słońce w salonie zimą', kuchnia: 'Słońce w kuchni rano', sypialnia: 'Chłodna sypialnia latem' };
const oDz = G => o1(.8 * o1(G.r / 3) + .2 * o1(G.z / 2) - .3 * o1(G.wiecz / 4)), oSy = G => o1(1 - G.wiecz / 5), sred = v => v.reduce((a, b) => a + b, 0) / Math.max(1, v.length);
export function dopasuj(m, pri) {
  const n = m.pok.filter(q => q.p.z === 'n' && !/gościnn/i.test(q.p.n)), S = m.pok.filter(q => q.p.z === 'd' && !/kuchnia/i.test(q.p.n)), K0 = m.pok.filter(q => /kuchnia/i.test(q.p.n)), K = K0.length ? K0 : S; // bez osobnej kuchni liczy się pokój dzienny z aneksem
  let sy = n[0], mx = -1;
  for (const q of n) { const v = (pri.includes('dzieci') ? sred(n.filter(x => x !== q).map(x => oDz(x.G))) : 0) + (pri.includes('sypialnia') ? oSy(q.G) : 0) - (1 - oSy(q.G)) * .01; if (v > mx) { mx = v; sy = q; } }
  const dz = n.filter(q => q !== sy).sort((a, b) => oDz(b.G) - oDz(a.G)), gr = [...m.tar].sort((a, b) => b.cien - a.cien)[0];
  const c = { dzieci: sred(dz.map(q => oDz(q.G))), grill: o1(gr.cien / .8), salon: o1(sred(S.map(q => q.G.z)) / 4), kuchnia: o1(sred(K.map(q => q.G.rano)) / 2.5), sypialnia: oSy(sy.G) };
  return { m, c, sy, dz, gr, salon: S, kuchnia: K, suma: Math.round(100 * sred(pri.map(k => c[k]))) };
}
// strony wejścia bez objeżdżania domu: od ulicy albo z boku działki
export const DOJAZD = { 2221: [330, 60, 240], 2224: [150, 60, 240] };
