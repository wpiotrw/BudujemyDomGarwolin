// Sciany, podlogi, sufity i otwory z danych domu (siatka komorek). Swiat: X = x, Y = wysokosc, Z = y (front ku widzowi).
import { WN, ROLE } from './dane.js';
export const HS = 2.62, HI = .06;
const uniq = (a, e = .004) => { a = [...a].sort((p, q) => p - q); const o = []; for (const v of a) if (!o.length || v - o[o.length - 1] > e) o.push(v); return o; };
const gesto = (a, m) => { const o = []; for (let i = 0; i < a.length - 1; i++) { const n = Math.max(1, Math.ceil((a[i + 1] - a[i]) / m - 1e-6)); for (let k = 0; k < n; k++) o.push(a[i] + (a[i + 1] - a[i]) * k / n); } o.push(a[a.length - 1]); return o; };
export class Dom {
  constructor(id, H) {
    this.id = id; this.H = H; const w = this.w = WN[id]; this.t = w.t;
    this.pok = H.p.map((p, i) => ({ i, nr: p.nr, n: p.n, m2: p.m2, z: p.z, rola: p.z === 'n' ? w.role[p.nr] || 'g' : null, r: [...p.r, ...(w.dod?.[p.nr] || [])] }));
    if (id === 'flix') this.pok[13].nr = '2b';
    for (const p of this.pok) { p.nazwa = p.rola ? ROLE[p.rola] : p.n; }
    const ot = new Set(w.otw.flatMap(([a, b]) => [a + '|' + b, b + '|' + a])); this.otwarte = (a, b) => ot.has(this.pok[a].nr + '|' + this.pok[b].nr);
    this.drzwi = w.d.map(([os, v, c, s, o]) => { const P = d => os === 'x' ? this.pokoj(v + d, c) : this.pokoj(c, v + d); return { os, v, c, s, otw: o === 'o', a: P(-.2), b: P(.2), x: os === 'x' ? v : c, y: os === 'x' ? c : v }; });
    this.okna = H.o.map(([os, v, a, b, z, h, k, out]) => ({ os, v, a, b, z, h, k, out }));
    this.siatka();
  }
  pokoj(x, y) { for (const p of this.pok) for (const r of p.r) if (x >= r[0] && x < r[2] && y >= r[1] && y < r[3]) return p.i; return -1; }
  pelne(x, y) { // czy punkt lezy w scianie
    const r = this.pokoj(x, y); if (r < 0) return false; const t = this.t;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) {
      if (this.pokoj(x + dx * (t - .001), y + dy * (t - .001)) < 0 || this.pokoj(x + dx * t * .5, y + dy * t * .5) < 0) return true;
      const q = this.pokoj(x + dx * (HI - .001), y + dy * (HI - .001)); if (q !== r && q >= 0 && !this.otwarte(q, r)) return true;
    } return false;
  }
  siatka() {
    const { t } = this, X = [], Y = [], Z = [0, 2.05, HS]; const L = (A, v) => A.push(v, v - HI, v + HI, v - t, v + t, v - t * .5, v + t * .5);
    for (const p of this.pok) for (const r of p.r) { L(X, r[0]); L(X, r[2]); L(Y, r[1]); L(Y, r[3]); }
    for (const d of this.drzwi) (d.os === 'x' ? Y : X).push(d.c - d.s / 2, d.c + d.s / 2);
    for (const o of this.okna) { (o.os === 'x' ? Y : X).push(o.a, o.b); Z.push(o.z, Math.min(o.z + o.h, 2.45)); }
    const xs = this.xs = gesto(uniq(X), .17), ys = this.ys = gesto(uniq(Y), .17), zs = this.zs = gesto(uniq(Z), .3), nx = xs.length - 1, ny = ys.length - 1, nz = zs.length - 1;
    // 0 = na zewnatrz, 1 = sciana, 2 = powietrze
    const C = this.C = new Uint8Array(nx * ny * nz), R = this.R = new Int16Array(nx * ny).fill(-1); this.nx = nx; this.ny = ny; this.nz = nz;
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
      const x = (xs[i] + xs[i + 1]) / 2, y = (ys[j] + ys[j + 1]) / 2, r = this.pokoj(x, y); R[j * nx + i] = r; if (r < 0) continue; const s = this.pelne(x, y);
      for (let k = 0; k < nz; k++) { let c = s ? 1 : 2; if (s) { const z = (zs[k] + zs[k + 1]) / 2;
        for (const d of this.drzwi) if (z < 2.05) { const u = d.os === 'x' ? x : y, v = d.os === 'x' ? y : x; if (Math.abs(u - d.v) < HI + .06 && Math.abs(v - d.c) < d.s / 2) c = 2; }
        for (const o of this.okna) if (z > o.z && z < Math.min(o.z + o.h, 2.45)) { const u = o.os === 'x' ? x : y, v = o.os === 'x' ? y : x; if (Math.abs(u - o.v) < t + .01 && v > o.a && v < o.b) c = 2; } }
        C[(k * ny + j) * nx + i] = c; }
    }
  }
  komorka(x, y) { const f = (a, v) => { let l = 0, h = a.length - 1; if (v < a[0] || v >= a[h]) return -1; while (h - l > 1) { const m = (l + h) >> 1; a[m] <= v ? l = m : h = m; } return l; }; return [f(this.xs, x), f(this.ys, y)]; }
  stan(x, y, z = .1) { const [i, j] = this.komorka(x, y); if (i < 0 || j < 0) return 0; let k = 0; while (k < this.nz - 1 && this.zs[k + 1] <= z) k++; return this.C[(k * this.ny + j) * this.nx + i]; }
  // swiatlo netto pomieszczenia: [x0, y0, x1, y1] dla prostokata
  netto(r) { const c = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2], sk = (dx, dy, m) => { let d = 0; while (d < m && this.stan(c[0] + dx * (d + .01), c[1] + dy * (d + .01), 1.2) === 2 && this.pokoj(c[0] + dx * d, c[1] + dy * d) === this.pokoj(...c)) d += .01; return d; }; return [c[0] - sk(-1, 0, 20), c[1] - sk(0, -1, 20), c[0] + sk(1, 0, 20), c[1] + sk(0, 1, 20)]; }
  powierzchnia(i) { let s = 0; for (let b = 0; b < this.ny; b++) for (let a = 0; a < this.nx; a++) if (this.R[b * this.nx + a] === i && !this.pelne((this.xs[a] + this.xs[a + 1]) / 2, (this.ys[b] + this.ys[b + 1]) / 2)) s += (this.xs[a + 1] - this.xs[a]) * (this.ys[b + 1] - this.ys[b]); return s; }
  // odcinki scian pokoju: {n: zwrot do wnetrza, v: linia, a, b, okna: [[a, b, parapet]]}
  sciany(i) {
    const { xs, ys, nx, ny, C, R } = this, S = [], K = z => { let k = 0; while (k < this.nz - 1 && this.zs[k + 1] <= z) k++; return k; }, kd = K(.1), ks = K(1.3);
    const g = (x, y, k) => x < 0 || y < 0 || x >= nx || y >= ny ? 0 : C[(k * ny + y) * nx + x];
    for (const [n, dx, dy] of [['P', -1, 0], ['L', 1, 0], ['F', 0, -1], ['T', 0, 1]]) for (let u = 0; u < (dx ? nx : ny); u++) { let ak = null;
      for (let q = 0; q <= (dx ? ny : nx); q++) { const x = dx ? u : q, y = dx ? q : u, jest = q < (dx ? ny : nx) && R[y * nx + x] === i && g(x, y, kd) === 2 && !this.pelne((xs[x] + xs[x + 1]) / 2, (ys[y] + ys[y + 1]) / 2) && (g(x + dx, y + dy, kd) === 1 || (g(x + dx, y + dy, ks) === 2 && this.pelne((xs[x + dx] + xs[x + dx + 1]) / 2, (ys[y + dy] + ys[y + dy + 1]) / 2) && this.okna.some(o => { const cx = (xs[x] + xs[x + 1]) / 2, cy = (ys[y] + ys[y + 1]) / 2; return o.os === (dx ? 'x' : 'y') && Math.abs((dx ? cx : cy) - o.v) < this.t + .4 && (dx ? cy : cx) > o.a && (dx ? cy : cx) < o.b; })));
        const A = dx ? ys : xs; if (jest) { if (!ak) S.push(ak = { n, v: dx ? xs[u + (dx > 0 ? 1 : 0)] : ys[u + (dy > 0 ? 1 : 0)], a: A[q], b: A[q + 1], okna: [] }); ak.b = A[q + 1]; } else ak = null; } }
    for (const s of S) for (const o of this.okna) { const os = s.n === 'P' || s.n === 'L' ? 'x' : 'y'; if (o.os === os && Math.abs(o.v - s.v) < this.t + .05 && o.b > s.a && o.a < s.b) s.okna.push([Math.max(o.a, s.a), Math.min(o.b, s.b), o.z, o]); }
    return S.filter(s => s.b - s.a > .15);
  }
}
