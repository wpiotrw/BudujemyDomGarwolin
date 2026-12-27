// Sklada geometrie wnetrza: sciany, podlogi, okna, drzwi, meble. Ten sam kod dziala w przegladarce i przy liczeniu swiatla.
import { Dom, HS, HI } from './bryla.js';
import { Bud, M, K, ciag, lampaW, reset } from './meble.js';
const PODL = p => p.z === 'gar' ? 'bet' : p.z === 'l' || p.z === 't' || /Wiatro|Przeds|Spi/.test(p.n) ? 'plyt' : 'dabp';
const SC = { r: [.62, .67, .60], u: [.55, .63, .68], m: [.86, .74, .70], g: [.80, .75, .66], b: [.36, .44, .39] };
export function zbuduj(id, H, uk) {
  const dom = new Dom(id, H), b = new Bud(), { xs, ys, zs, nx, ny, nz, C, R } = dom; reset(id.length * 31 + id.charCodeAt(id.length - 1));
  const akc = {}; for (const m of uk.m) if ((m.k === 'lozko' || m.k === 'jedyn' || m.k === 'maluch' || (m.k === 'biurko' && dom.pok[m.p]?.rola === 'b')) && akc[m.p] === undefined) akc[m.p] = m.z; // sciana za lozkiem
  const tvS = uk.m.find(m => m.k === 'tv');
  // --- sciany, podlogi, sufity
  const W = {}, c3 = (i, j, k) => i < 0 || j < 0 || i >= nx || j >= ny ? 0 : k < 0 || k >= nz ? 1 : C[(k * ny + j) * nx + i];
  const DIR = [['P', -1, 0, 0], ['L', 1, 0, 0], ['F', 0, -1, 0], ['T', 0, 1, 0], ['pod', 0, 0, -1], ['suf', 0, 0, 1]], P3 = [xs, ys, zs];
  const dod = (mat, col, d, i, j, k) => { // sciana komorki (i,j,k) w kierunku d, normalna do wnetrza komorki
    const [, dx, dy, dz] = d, g = b.gr(mat), key = mat + d[0] + col.join(), w = W[key] ||= new Map(), n = [-dx, -dy, -dz], ax = dx ? 0 : dy ? 1 : 2, st = [i, j, k][ax] + ((dx || dy || dz) > 0 ? 1 : 0), [a, e] = [0, 1, 2].filter(q => q !== ax), Q = [];
    for (const [p, q] of [[0, 0], [1, 0], [1, 1], [0, 1]]) { const id3 = [i, j, k]; id3[ax] = st; id3[a] += p; id3[e] += q; const kk = id3[0] + id3[1] * 1000 + id3[2] * 1e6; let v = w.get(kk); if (v === undefined) { v = g.p.length / 3; w.set(kk, v); const x = P3[0][id3[0]], y = P3[1][id3[1]], z = P3[2][id3[2]]; g.p.push(x, z, y); g.n.push(n[0], n[2], n[1]); g.u.push(ax === 0 ? y : x, ax === 2 ? y : z); g.c.push(...col); } Q.push(v); }
    const A = [Q[0], Q[1], Q[2]].map(v => [g.p[v * 3], g.p[v * 3 + 1], g.p[v * 3 + 2]]), u = A[1].map((v, q) => v - A[0][q]), t = A[2].map((v, q) => v - A[0][q]), s = (u[1] * t[2] - u[2] * t[1]) * n[0] + (u[2] * t[0] - u[0] * t[2]) * n[2] + (u[0] * t[1] - u[1] * t[0]) * n[1];
    s > 0 ? g.i.push(Q[0], Q[1], Q[2], Q[0], Q[2], Q[3]) : g.i.push(Q[0], Q[2], Q[1], Q[0], Q[3], Q[2]);
  };
  const biel = [.93, .92, .89];
  for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const c = c3(i, j, k);
    if (c === 2) { const p = dom.pok[R[j * nx + i]]; for (const d of DIR) if (c3(i + d[1], j + d[2], k + d[3]) === 1) {
      if (d[0] === 'pod' && k === 0) { const f = PODL(p); dod(f, f === 'dabp' ? [.74, .60, .44] : f === 'plyt' ? [.70, .69, .66] : [.60, .60, .58], d, i, j, k); }
      else if (d[0] === 'suf' && k === nz - 1) dod('tynk', [.96, .96, .95], d, i, j, k);
      else if (d[3]) dod('tynk', biel, d, i, j, k);
      else { const wn = !dom.pelne((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2); if (p.z === 'l' && wn) dod('plsc', [.86, .83, .77], d, i, j, k); else if (wn && p.rola && akc[p.i] === d[0]) dod('tynk', SC[p.rola], d, i, j, k); else if (wn && tvS && p.i === tvS.p && d[0] === tvS.z && Math.abs((d[1] ? xs[i + (d[1] > 0 ? 1 : 0)] : ys[j + (d[2] > 0 ? 1 : 0)]) - (d[1] ? tvS.x : tvS.y)) < .06) dod('tynk', [.36, .45, .38], d, i, j, k); else dod('tynk', p.z === 'gar' ? [.82, .82, .80] : biel, d, i, j, k); } } }
    else if (c === 1) for (const d of DIR.slice(0, 4)) if (c3(i + d[1], j + d[2], k) === 0) dod('elew', [.92, .91, .88], [d[0], -d[1], -d[2], 0], i + d[1], j + d[2], k); }
  // --- listwy
  b.ust(0, 0, 'F'); for (const p of dom.pok) if (p.z !== 'l' && p.z !== 'gar') for (const s of dom.sciany(p.i)) { const N = s.okna.filter(o => o[2] < .2); let a = s.a; for (const [o0, o1] of [...N, [s.b, s.b]]) { if (o0 - a > .05) { const e = .013, x0 = s.n === 'P' ? s.v : s.v - e; if (s.n === 'P' || s.n === 'L') b.pud('lak', K.biel, x0, a, 0, x0 + e, o0, .08, 0, { g: .6 }); else { const y0 = s.n === 'F' ? s.v : s.v - e; b.pud('lak', K.biel, a, y0, 0, o0, y0 + e, .08, 0, { g: .6 }); } } a = o1; } }
  // --- okna, drzwi zewnetrzne, brama
  const okna = []; for (const o of dom.okna) { const h1 = Math.min(o.z + o.h, 2.45), srod = (o.a + o.b) / 2, w = o.b - o.a, t = dom.t; b.ust(o.os === 'x' ? o.v : srod, o.os === 'x' ? srod : o.v, o.os === 'x' ? (o.out > 0 ? 'L' : 'P') : (o.out > 0 ? 'T' : 'F')); // y rosnie do wnetrza
    const R0 = -w / 2, R1 = w / 2, G = [.12, .13, .13];
    if (o.k === 'garage') { for (let i = 0; i < 4; i++) b.pud('lak', [.36, .37, .37], R0, t * .5, o.z + i * h1 / 4 + .004, R1, t * .5 + .04, o.z + (i + 1) * h1 / 4 - .004, .01, { g: .5 }); continue; }
    if (o.k === 'door') { b.pud('lak', G, R0, .06, 0, R1, .14, h1, 0); b.pud('drew', K.orzech, R0 + .05, .13, .01, R1 - .05, .16, h1 - .05, .004); b.pud('metal', K.chrom, R1 - .14, .16, .95, R1 - .12, .2, 1.15, .004); b.pud('metal', K.chrom, R1 - .26, .185, 1.08, R1 - .12, .2, 1.1, .004); continue; }
    const f = .07, y0 = .08, y1 = .15; b.pud('lak', G, R0, y0, o.z, R0 + f, y1, h1); b.pud('lak', G, R1 - f, y0, o.z, R1, y1, h1); b.pud('lak', G, R0, y0, o.z, R1, y1, o.z + f * (o.z ? 1 : .6)); b.pud('lak', G, R0, y0, h1 - f, R1, y1, h1);
    if (w > 1.35) { const n = w > 2.7 ? 2 : 2; for (let i = 1; i < n; i++) { const x = R0 + i * w / n; b.pud('lak', G, x - f * .7, y0, o.z, x + f * .7, y1, h1); } } if (o.z < .1) b.pud('metal', K.czern, .08, y1, .95, .1, y1 + .04, 1.15);
    b.pud('szyba', [.8, .9, .92], R0 + f, .11, o.z + f, R1 - f, .114, h1 - f, 0, { g: 9 }); if (o.z > .3) b.pud('kam', K.biel, R0 - .02, y1, o.z - .025, R1 + .02, t + .06, o.z + .004, .004);
    okna.push({ x: o.os === 'x' ? o.v : srod, y: o.os === 'x' ? srod : o.v, os: o.os, out: o.out, w, z0: o.z + f, z1: h1 - f }); }
  // --- drzwi wewnetrzne
  for (const d of dom.drzwi) { const gr = HI + .012; const P = i => dom.pok[i], h = 2.05; if (d.a < 0 || d.b < 0) continue; const zew = [0, 0]; // grubosc sciany po obu stronach
    for (const s of [0, 1]) { let q = 0; while (q < .5 && dom.pelne(d.os === 'x' ? d.v + (s ? q : -q) : d.x, d.os === 'x' ? d.y : d.v + (s ? q : -q))) q += .01; zew[s] = q; }
    b.ust(d.x, d.y, d.os === 'x' ? 'P' : 'F'); const w = d.s / 2; const O = d.otw ? K.biel : K.dab; for (const s of [-1, 1]) b.pud('drew', O, s * w, -zew[0] - .012, 0, s * (w - .025), zew[1] + .012, h - .0, .002); b.pud('drew', O, -w, -zew[0] - .012, h - .025, w, zew[1] + .012, h);
    for (const [y0, y1] of [[-zew[0] - .014, -zew[0]], [zew[1], zew[1] + .014]]) { for (const s of [-1, 1]) b.pud('drew', O, s * (w - .02), y0, 0, s * (w + .06), y1, h + .06); b.pud('drew', O, -w + .02, y0, h - .02, w - .02, y1, h + .06); }
    if (d.otw) continue; const wd = uk.d[dom.drzwi.indexOf(d)] || [1, 1], str = wd[0], zaw = wd[1]; // str: 1 otwierane do b, zaw: strona zawiasow
    const y = str > 0 ? zew[1] : -zew[0], x = zaw * (w - .045), l = d.s - .08; b.pud('lak', K.biel, x - .02, y, .008, x + .02, y + str * l, h - .03, .003, { g: .5 }); for (const e of [-1, 1]) b.walP('metal', K.czern, x + e * .02, x + e * .06, y + str * (l - .07), 1.02, .009, 8); for (const e of [-1, 1]) b.pud('metal', K.czern, x + e * .05, y + str * (l - .07), 1.01, x + e * .063, y + str * (l - .19), 1.03, .004); }
  // --- meble
  for (const m of uk.m) { b.ust(m.x, m.y, m.z); if (m.k === 'ciag') { ciag(b, m.o.mod, m.o.okna, m.o.wyspa); } else M[m.k].r(b, { ...m.o }); }
  // --- zaslony
  for (const z of uk.z) { b.ust(z.x, z.y, z.z); const c = z.c, V = [], I = [], n = 18, w = z.w; for (let i = 0; i <= n; i++) { const x = -w / 2 + w * i / n, a = i * 1.35, y = .09 + .032 * Math.sin(a), nx = -.032 * 1.35 * n / w * Math.cos(a), l = Math.hypot(nx, 1); for (let k = 0; k <= 5; k++) V.push([x, y, .02 + k * .5, nx / l, 1 / l, 0, x * 3, k * .5]); if (i < n) for (let k = 0; k < 5; k++) { const q = i * 6 + k; I.push(q, q + 1, q + 7, q, q + 7, q + 6); } } b.siat('zasl', c, V, I); }
  for (const z of uk.k) { b.ust(z.x, z.y, z.z); b.walP('metal', K.czern, -z.w / 2, z.w / 2, .09, 2.55, .011, 8); }
  // --- lampy
  b.ust(0, 0, 'F'); for (const l of uk.l) { if (l.t === 'w') { lampaW(b, l.x, l.y, HS, l.h, l.r, l.c === 1 ? K.ziel : l.c === 2 ? K.krem : K.czern); b.sw.push([l.x, l.y, HS - l.h - .17, l.i]); } else { b.tok('lak', K.czern, l.x, l.y, [[0, HS - .002], [l.r, HS - .002], [l.r, HS - .06], [l.r - .012, HS - .06]], 24); b.tok('zar', [1, .93, .82], l.x, l.y, [[l.r - .012, HS - .055], [0, HS - .062]], 24); b.sw.push([l.x, l.y, HS - .09, l.i]); } }
  return { dom, g: b.g, okna, sw: b.sw };
}
