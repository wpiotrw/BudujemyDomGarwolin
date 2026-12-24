// Widok 3D symulatora: przekrój domu, prawdziwe światło przez okna (mapa cieni), łuk słońca i róża wiatrów. Osie świata: X wschód, Y północ, Z w górę.
import { WebGLRenderer, Scene, PerspectiveCamera, Color, Group, Mesh, Shape, ShapeGeometry, BoxGeometry, CircleGeometry, RingGeometry, SphereGeometry, PlaneGeometry, TubeGeometry, CatmullRomCurve3, BufferGeometry, Float32BufferAttribute, MeshLambertMaterial, MeshBasicMaterial, SpriteMaterial, Sprite, CanvasTexture, SRGBColorSpace, DirectionalLight, HemisphereLight, PCFShadowMap, NeutralToneMapping, DoubleSide, MathUtils, Vector3, Raycaster, Vector2 } from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { slonce, wschodZachod, DNI3, USTAWIENIA } from './naslonecznienie.js';
const R = Math.PI / 180, PR = 19, CIECIE = 1.5;
const KOL = { d: '#ffe7ad', n: '#cfe2fa', l: '#bfeaea', k: '#f0eee8', g: '#f0e0c6', t: '#fbd2a6', gar: '#dcdfe0' };
const naKuli = (az, el, r = PR) => new Vector3(Math.sin(az * R) * Math.cos(el * R) * r, Math.cos(az * R) * Math.cos(el * R) * r, Math.sin(el * R) * r);
function tekst(t, { rozm = 44, kol = '#17211e', tlo = null, wys = 1, gr = 600 } = {}) {
  const c = document.createElement('canvas'), g = c.getContext('2d'), f = `${gr} ${rozm}px "IBM Plex Sans", sans-serif`, w = t.split('\n'); g.font = f; const sz = Math.max(...w.map(x => g.measureText(x).width)) + 28, h = w.length * rozm * 1.2 + 14; c.width = sz; c.height = h;
  g.font = f; g.textAlign = 'center'; g.textBaseline = 'middle'; if (tlo) { g.fillStyle = tlo; g.beginPath(); g.roundRect(0, 0, sz, h, 16); g.fill(); }
  w.forEach((x, i) => { const y = 7 + rozm * 1.2 * (i + .5); if (!tlo) { g.lineWidth = 7; g.strokeStyle = 'rgba(255,255,255,.85)'; g.lineJoin = 'round'; g.strokeText(x, sz / 2, y); } g.fillStyle = kol; g.fillText(x, sz / 2, y); });
  const m = new CanvasTexture(c); m.colorSpace = SRGBColorSpace; const s = new Sprite(new SpriteMaterial({ map: m, transparent: true, depthTest: false, toneMapped: false })); s.scale.set(sz / rozm * wys * .8, h / rozm * wys * .8, 1); s.renderOrder = 9; return s;
}
const zwolnij = o => o.traverse(q => { q.geometry?.dispose(); if (q.material?.map && q.isSprite) q.material.map.dispose(); });

export function utworz(el, { klikPokoj } = {}) {
  const r = new WebGLRenderer({ antialias: true, powerPreference: 'high-performance' }), maly = matchMedia('(max-width:700px)').matches;
  r.setPixelRatio(Math.min(devicePixelRatio, 2)); r.shadowMap.enabled = true; r.shadowMap.type = PCFShadowMap; r.shadowMap.autoUpdate = false; r.toneMapping = NeutralToneMapping; el.append(r.domElement);
  const s = new Scene(), kam = new PerspectiveCamera(34, 1, 1, 400); kam.up.set(0, 0, 1); const st = new OrbitControls(kam, r.domElement); st.enablePan = false; st.minDistance = 22; st.maxDistance = 110; st.maxPolarAngle = Math.PI * .47; st.enableDamping = false;
  r.domElement.style.touchAction = 'pan-y'; r.domElement.setAttribute('aria-hidden', 'true');
  el.addEventListener('wheel', e => { if (!e.ctrlKey && !document.fullscreenElement) e.stopPropagation(); }, { capture: true, passive: true });
  const L = (color, o = {}) => new MeshLambertMaterial({ color, side: DoubleSide, ...o });
  const M = { sciana: L('#f4f1ea'), ciecie: L('#2c3a37'), wew: L('#fbfaf7'), rama: L('#2d3338'), dach: L('#4b5058'), taras: L('#cdb193'), zadasz: L('#3d5a52', { transparent: true }), slup: L('#efeee9'), drzwi: L('#7b5336'), brama: L('#5a6168'), ukryty: new MeshBasicMaterial({ colorWrite: false, depthWrite: false, side: DoubleSide }), trawa: L('#b9cf9f'), grunt: L('#e4e9df'), ulica: L('#cbc6bb'), ciecie2: L('#7b8a84') };
  M.ukryty.shadowSide = DoubleSide; for (const k in M) M[k].shadowSide = DoubleSide;
  const slo = new DirectionalLight('#fff', 3), nieb = new HemisphereLight('#f0f4f7', '#c9c6ba', 1.6), sc = slo.shadow.camera; slo.castShadow = true; slo.shadow.mapSize.set(maly ? 2048 : 4096, maly ? 2048 : 4096); Object.assign(sc, { left: -21, right: 21, top: 21, bottom: -21, near: 1, far: 160 }); slo.shadow.bias = -.0004; slo.shadow.normalBias = .015; s.add(slo, slo.target, nieb);

  // --- otoczenie: podłoże, róża kierunków, łuki słońca
  const cien = (g, m, z) => { const q = new Mesh(g, m); q.position.z = z; q.receiveShadow = true; return q; };
  s.add(cien(new CircleGeometry(PR + 1.6, 96), M.grunt, -.06)); const pier = new Mesh(new RingGeometry(PR - .06, PR + .1, 128), new MeshBasicMaterial({ color: '#6d7a74' })); pier.position.z = .02; s.add(pier);
  for (let a = 0; a < 360; a += 15) { const k = new Mesh(new PlaneGeometry(.1, a % 45 ? .6 : 1.2), new MeshBasicMaterial({ color: '#6d7a74' })); k.position.copy(naKuli(a, 0, PR + .4)); k.position.z = .03; k.rotation.z = -a * R; s.add(k); }
  [['Północ', 0], ['Wschód', 90], ['Południe', 180], ['Zachód', 270]].forEach(([n, a]) => { const t = tekst(n, { wys: 1.15, kol: '#fff', tlo: a ? '#143a33' : '#b8401a' }); t.position.copy(naKuli(a, 0, PR + 2)); t.position.z = .8; s.add(t); });
  const luk = (dn, kol, gr, op) => { const [a, b] = wschodZachod(dn), p = []; for (let i = 0; i <= 60; i++) { const q = slonce(dn, a + (b - a) * i / 60); p.push(naKuli(q.az, Math.max(q.el, 0))); } return new Mesh(new TubeGeometry(new CatmullRomCurve3(p), 90, gr, 6), new MeshBasicMaterial({ color: kol, transparent: true, opacity: op, toneMapped: false })); };
  for (const [dn, k] of [[DNI3.l, '#e0912f'], [DNI3.r, '#7c9c4a'], [DNI3.z, '#4b86c2']]) s.add(luk(dn, k, .045, .5));
  let lukDnia = null, godziny = new Group(); s.add(godziny);
  const kula = new Mesh(new SphereGeometry(.85, 32, 20), new MeshBasicMaterial({ color: '#ffd257', toneMapped: false })), bl = document.createElement('canvas'); bl.width = bl.height = 256; { const g = bl.getContext('2d'), q = g.createRadialGradient(128, 128, 10, 128, 128, 128); q.addColorStop(0, 'rgba(255,214,110,.95)'); q.addColorStop(.3, 'rgba(255,186,70,.35)'); q.addColorStop(1, 'rgba(255,170,50,0)'); g.fillStyle = q; g.fillRect(0, 0, 256, 256); }
  const blask = new Sprite(new SpriteMaterial({ map: new CanvasTexture(bl), transparent: true, depthWrite: false, toneMapped: false })); blask.scale.set(7.5, 7.5, 1); kula.add(blask); s.add(kula);
  const prom = new Mesh(new BufferGeometry(), new MeshBasicMaterial({ color: '#ffb42e', transparent: true, opacity: .16, side: DoubleSide, depthWrite: false, toneMapped: false })); s.add(prom);

  // --- działka i dom
  const dzG = new Group(), dom = new Group(); s.add(dzG, dom); let H = null, okna = [], podlogi = [], dachy = [], zadaszenia = [], widoczne = [], etyk = [], stan = {};
  const bryla = (g, m, rzuca = true, przyj = true) => { const q = new Mesh(g, m); q.castShadow = rzuca; q.receiveShadow = przyj; return q; };
  // pudełko w układzie rzutu: x0,x1,y0,y1 (y w stronę frontu), z0,z1
  const pud = (x0, x1, y0, y1, z0, z1, m, rz = true, gr = dom) => { const q = bryla(new BoxGeometry(Math.abs(x1 - x0), Math.abs(y1 - y0), z1 - z0), m, rz, m !== M.ukryty); q.position.set((x0 + x1) / 2 - H.W / 2, H.D / 2 - (y0 + y1) / 2, (z0 + z1) / 2); gr.add(q); return q; };
  function mur(ax, ay, bx, by, h, otw, gr, m, wewn) { // ściana wzdłuż osi, z otworami [od, do, z0, z1]; widoczna do cięcia, wyżej tylko rzuca cień
    const poz = Math.abs(ay - by) < 1e-6, a = poz ? Math.min(ax, bx) : Math.min(ay, by), b = poz ? Math.max(ax, bx) : Math.max(ay, by), v = poz ? ay : ax, [g0, g1] = gr;
    const kl = (p, q, z0, z1) => { if (q - p < .01 || z1 - z0 < .01) return; const B = (u, w, mm, rz) => poz ? pud(p, q, v + g0, v + g1, u, w, mm, rz) : pud(v + g0, v + g1, p, q, u, w, mm, rz); const zc = Math.min(z1, CIECIE); if (z0 < CIECIE) { const x = B(z0, zc, m, true); x.userData.dol = 1; if (z1 > CIECIE) { const c = B(zc - .03, zc + .012, wewn ? M.ciecie2 : M.ciecie, false); c.userData.cz = 1; } } if (z1 > CIECIE) { const x = B(Math.max(z0, CIECIE), z1, M.ukryty, true); x.userData.gora = m; widoczne.push(x); } };
    let p = a; for (const [q0, q1, z0, z1] of otw.sort((x, y) => x[0] - y[0])) { kl(p, q0, 0, h); kl(q0, q1, 0, z0); kl(q0, q1, z1, h); p = q1; } kl(p, b, 0, h);
  }
  function polac([x0, y0, x1, y1, z, p, ov, typ]) { // dach dwuspadowy (typ x lub y) albo płaski (f)
    const a = x0 - ov, b = y0 - ov, c = x1 + ov, d = y1 + ov, P = (x, y, q) => [x - H.W / 2, H.D / 2 - y, q], g = new BufferGeometry(), tr = [], w = (A, B, C, D) => tr.push(A, B, C, A, C, D), ds = [P(a, b, z), P(c, b, z), P(c, d, z), P(a, d, z)];
    if (typ === 'f') { const q = z + p, u = [P(a, b, q), P(c, b, q), P(c, d, q), P(a, d, q)]; w(...ds); w(...u); for (let i = 0; i < 4; i++) w(ds[i], ds[(i + 1) % 4], u[(i + 1) % 4], u[i]); }
    else { const X = typ === 'x', q = z + Math.tan(p * R) * (X ? d - b : c - a) / 2, r1 = X ? P(a, (b + d) / 2, q) : P((a + c) / 2, b, q), r2 = X ? P(c, (b + d) / 2, q) : P((a + c) / 2, d, q); w(...ds); if (X) { w(ds[0], ds[1], r2, r1); w(ds[3], ds[2], r2, r1); tr.push(ds[0], ds[3], r1, ds[1], ds[2], r2); } else { w(ds[0], ds[3], r2, r1); w(ds[1], ds[2], r2, r1); tr.push(ds[0], ds[1], r1, ds[3], ds[2], r2); } }
    g.setAttribute('position', new Float32BufferAttribute(tr.flat(), 3)); g.computeVertexNormals(); return g;
  }
  function czterospad([x0, y0, x1, y1, z, p, ov]) {
    const a = x0 - ov, b = y0 - ov, c = x1 + ov, d = y1 + ov, k = Math.tan(p * R), w = Math.min(c - a, d - b) / 2, t = z + k * w, P = (x, y, q) => [x - H.W / 2, H.D / 2 - y, q], sz = c - a >= d - b, r1 = sz ? P(a + w, (b + d) / 2, t) : P((a + c) / 2, b + w, t), r2 = sz ? P(c - w, (b + d) / 2, t) : P((a + c) / 2, d - w, t), A = P(a, b, z), B = P(c, b, z), C = P(c, d, z), D = P(a, d, z);
    const tr = sz ? [A, B, r2, A, r2, r1, D, r1, r2, D, r2, C, A, r1, D, B, C, r2] : [A, r1, B, A, D, r2, A, r2, r1, B, r1, r2, B, r2, C, D, C, r2]; tr.push(A, B, C, A, C, D); const g = new BufferGeometry(); g.setAttribute('position', new Float32BufferAttribute(tr.flat(), 3)); g.computeVertexNormals(); return g;
  }
  function wstawDom(dane) {
    H = dane; zwolnij(dom); dom.clear(); okna = []; podlogi = []; dachy = []; zadaszenia = []; widoczne = []; etyk = [];
    const nor = o => o[0] === 'y' ? [0, o[7]] : [o[7], 0];
    for (const [h, p] of H.s) { const sh = new Shape(p.map(([x, y]) => new Vector2(x - H.W / 2, H.D / 2 - y))), f = bryla(new ShapeGeometry(sh), M.wew, false); f.position.z = .05; dom.add(f); }
    H.p.forEach((q, i) => { const m = L(KOL[q.z] || '#eee'); m.emissive.set(KOL[q.z] || '#eee').multiplyScalar(.3); m.userData.e = m.emissive.clone(); for (const [a, b, c, d] of q.r) { const f = bryla(new PlaneGeometry(c - a, d - b), m, false); f.position.set((a + c) / 2 - H.W / 2, H.D / 2 - (b + d) / 2, .07); f.userData.pok = i; dom.add(f); podlogi.push(f); } });
    for (const [h, p] of H.s) p.forEach(([ax, ay], i) => { const [bx, by] = p[(i + 1) % p.length], poz = ay === by, v = poz ? ay : ax, a = poz ? Math.min(ax, bx) : Math.min(ay, by), b = poz ? Math.max(ax, bx) : Math.max(ay, by); const na = H.o.filter(o => o[0] === (poz ? 'y' : 'x') && Math.abs(o[1] - v) < .01 && o[2] >= a - .01 && o[3] <= b + .01);
      let pole = 0; for (let k = 0; k < p.length; k++) { const [x, y] = p[k], [u, w] = p[(k + 1) % p.length]; pole += x * w - u * y; } const zn = pole > 0 ? 1 : -1, nx = -(by - ay) * zn, ny = (bx - ax) * zn, wn = Math.sign(poz ? ny : nx) * .32; mur(ax, ay, bx, by, h, na.map(o => [o[2], o[3], o[4], o[4] + o[5]]), [Math.min(0, wn), Math.max(0, wn)], M.sciana, false); });
    // ścianki działowe: krawędzie pokoi, które nie są ścianą zewnętrzną ani granicą kuchnia–salon
    const ks = new Map(); H.p.forEach((q, i) => q.r.forEach(([a, b, c, d]) => [['y', b, a, c], ['y', d, a, c], ['x', a, b, d], ['x', c, b, d]].forEach(([o, v, p, k]) => { const id = o + v.toFixed(2); if (!ks.has(id)) ks.set(id, { o, v, od: [] }); ks.get(id).od.push([p, k, i]); })));
    const zew = (o, v, m) => H.s.some(([, p]) => p.some(([ax, ay], i) => { const [bx, by] = p[(i + 1) % p.length]; return o === 'y' ? ay === by && Math.abs(ay - v) < .06 && m > Math.min(ax, bx) && m < Math.max(ax, bx) : ax === bx && Math.abs(ax - v) < .06 && m > Math.min(ay, by) && m < Math.max(ay, by); }));
    const gdzie = (x, y) => H.p.findIndex(q => q.r.some(([a, b, c, d]) => x > a && x < c && y > b && y < d));
    for (const { o, v, od } of ks.values()) { const pk = [...new Set(od.flatMap(([a, b]) => [a, b]))].sort((a, b) => a - b); for (let i = 0; i + 1 < pk.length; i++) { const m = (pk[i] + pk[i + 1]) / 2; if (!od.some(([a, b]) => m > a && m < b) || zew(o, v, m)) continue; const p = o === 'y' ? gdzie(m, v - .06) : gdzie(v - .06, m), q = o === 'y' ? gdzie(m, v + .06) : gdzie(v + .06, m); if (p === q || (H.p[p]?.z === 'd' && H.p[q]?.z === 'd')) continue; o === 'y' ? mur(pk[i], v, pk[i + 1], v, 2.7, [], [-.06, .06], M.wew, true) : mur(v, pk[i], v, pk[i + 1], 2.7, [], [-.06, .06], M.wew, true); } }
    for (const o of H.o) { const [f, v, a, b, z, h, k] = o, [nx, ny] = nor(o), g = k === 'door' || k === 'garage', m = g ? (k === 'door' ? M.drzwi : M.brama) : new MeshBasicMaterial({ color: '#4aa3df', transparent: true, opacity: .75, toneMapped: false }), n = f === 'y' ? ny : nx, q0 = v - n * .06, q1 = v - n * .13, zz = g ? z + h : Math.min(z + h, CIECIE - .02), bx = f === 'y' ? pud(a, b, q0, q1, z, zz, m, g) : pud(q0, q1, a, b, z, zz, m, g);
      if (g) { const u = f === 'y' ? pud(a, b, q0, q1, z, Math.min(z + h, CIECIE), m, false) : null; bx.material = M.ukryty; bx.userData.gora = m; widoczne.push(bx); if (!u) pud(q0, q1, a, b, z, Math.min(z + h, CIECIE), m, false); } else { bx.receiveShadow = false; okna.push({ o, m }); const li = f === 'y' ? pud(a - .04, b + .04, v + n * .02, v + n * .16, Math.max(0, z - .07), Math.max(.05, z), M.rama, false) : pud(v + n * .02, v + n * .16, a - .04, b + .04, Math.max(0, z - .07), Math.max(.05, z), M.rama, false); } }
    for (const [a, b, c, d] of H.t) { const q = pud(a, c, b, d, -.02, .04 + (a < 0 ? .004 : 0), M.taras, false); q.userData.pok = 'taras'; podlogi.push(q); const p = pud(a, c, b, d, 2.75, 2.87, M.zadasz, true); zadaszenia.push(p); for (const [x, y] of [[a, b], [c, b], [a, d], [c, d]]) if (!H.s.some(([, w]) => w.some(([u, t]) => Math.hypot(u - x, t - y) < .6))) zadaszenia.push(pud(x - .07, x + .07, y - .07, y + .07, 0, 2.75, M.slup, true)); }
    for (const [x, y] of H.n) pud(x, x + .24, y, y + .24, 0, H.d[0][4], M.slup, true);
    for (const d of H.d) { const q = bryla((d[7] ? polac : czterospad)(d), M.ukryty); dom.add(q); dachy.push(q); }
    H.p.forEach((q, i) => { const [a, b, c, d] = q.r.reduce((x, y) => (y[2] - y[0]) * (y[3] - y[1]) > (x[2] - x[0]) * (x[3] - x[1]) ? y : x), duzy = 'dn'.includes(q.z), t = tekst(duzy ? `${q.n.replace('Pokój dzienny z jadalnią', 'Salon z jadalnią').replace('Salon + jadalnia', 'Salon z jadalnią')}\n${q.m2} m²` : q.nr.replace(/^[01]\./, ''), { wys: duzy ? .72 : .58, rozm: 44 }); t.position.set((a + c) / 2 - H.W / 2, H.D / 2 - (b + d) / 2, 1.5); dom.add(t); etyk.push(t); });
    const we = tekst('Wejście', { wys: .72, kol: '#fff', tlo: '#0c7a55' }); we.position.set(H.w[0] - H.W / 2, H.D / 2 - H.w[1] - 1.6, .6); dom.add(we);
    trybDachu();
  }
  function trybDachu() { const d = !!stan.dach; for (const x of widoczne) x.material = d ? x.userData.gora : M.ukryty; for (const x of dachy) { x.material = d ? M.dach : M.ukryty; } for (const x of zadaszenia) { x.visible = !!stan.zadaszenie; } M.zadasz.opacity = d ? 1 : .3; for (const e of etyk) e.visible = !d; for (const { m } of okna) m.opacity = d ? .9 : .75; r.shadowMap.needsUpdate = true; }
  function dzialka(u, mj) { // działka 30,5 × 36 m i ulica względem środka domu
    zwolnij(dzG); dzG.clear(); const PW = 30.5, PD = 36, bz = u < 'C', ay = bz ? 150 : 330, ax = bz ? 240 : 60, ey = new Vector3(Math.sin(ay * R), Math.cos(ay * R), 0), ex = new Vector3(Math.sin(ax * R), Math.cos(ax * R), 0), o = ex.clone().multiplyScalar(PW / 2 - mj.x).addScaledVector(ey, PD / 2 - mj.y);
    const p = cien(new PlaneGeometry(PW, PD), M.trawa, 0); p.position.x = o.x; p.position.y = o.y; p.rotation.z = -ay * R; dzG.add(p); dzG.userData = { o, ex, ey };
    for (const [w, h, dx, dy] of [[PW, .14, 0, -PD / 2], [PW, .14, 0, PD / 2], [.14, PD, -PW / 2, 0], [.14, PD, PW / 2, 0]]) { const q = new Mesh(new PlaneGeometry(w, h), new MeshBasicMaterial({ color: '#33564a' })); q.position.copy(o).addScaledVector(ex, dx).addScaledVector(ey, dy); q.position.z = .03; q.rotation.z = -ay * R; dzG.add(q); }
    const ul = cien(new PlaneGeometry(PW + 6, 4.5), M.ulica, -.02); ul.position.copy(o).addScaledVector(ey, -PD / 2 - 2.6); ul.position.z = -.02; ul.rotation.z = -ay * R; dzG.add(ul); const t = tekst(bz ? 'ul. Brzozowa' : 'ul. Świerkowa', { wys: 1, kol: '#3e3a32' }); t.position.copy(ul.position); t.position.z = .5; dzG.add(t);
    const n = tekst('działka ' + USTAWIENIA[u].n, { wys: .95, kol: '#1f3d22' }); n.position.copy(o).addScaledVector(ey, bz ? PD / 2 - 2 : PD / 2 - 2).addScaledVector(ex, -PW / 2 + 5); n.position.z = .4; dzG.add(n);
  }
  const rys = () => { const d = kam.position.distanceTo(st.target) > 38; if (lukDnia) lukDnia.visible = d; godziny.visible = d; prom.visible = d && kula.visible; r.render(s, kam); }; st.addEventListener('change', rys);
  let dnOst = 0;
  function dzien(dn) { if (dn === dnOst) return; dnOst = dn; if (lukDnia) { s.remove(lukDnia); lukDnia.geometry.dispose(); } lukDnia = luk(dn, '#ff9d1e', .13, 1); s.add(lukDnia); zwolnij(godziny); godziny.clear(); const [a, b] = wschodZachod(dn);
    for (let h = Math.ceil(a); h <= b; h++) { const q = slonce(dn, h), p = naKuli(q.az, Math.max(q.el, 0)), k = new Mesh(new SphereGeometry(h % 3 ? .2 : .3, 12, 8), new MeshBasicMaterial({ color: '#c96a00', toneMapped: false })); k.position.copy(p); godziny.add(k); if (h % 3 === 0) { const t = tekst(h + ':00', { wys: .85, kol: '#7a3d00' }); t.position.copy(naKuli(q.az, Math.max(q.el, 0), PR + 1.4)); t.position.z += .7; godziny.add(t); } } }
  function odswiez({ dn, t, f, l, lit, wyb }) { // f – azymut frontu, l – odbicie, lit – udział słońca w oknach
    dzien(dn); dom.rotation.z = (180 - f) * R; dom.scale.x = l ? -1 : 1; const { az, el } = slonce(dn, t), p = naKuli(az, el), widac = el > -1.2;
    kula.visible = widac; kula.position.copy(p); const n0 = naKuli(az, 0, 10.5), bok = new Vector3(Math.cos(az * R), -Math.sin(az * R), 0).multiplyScalar(4); prom.geometry.setAttribute('position', new Float32BufferAttribute([...p.toArray(), n0.x + bok.x, n0.y + bok.y, .2, n0.x - bok.x, n0.y - bok.y, .2], 3)); prom.geometry.attributes.position.needsUpdate = true; prom.geometry.computeBoundingSphere();
    slo.position.copy(naKuli(az, Math.max(el, .6), 80)); const j = MathUtils.smoothstep(el, -.5, 12); slo.intensity = el <= 0 ? 0 : 1.3 + 2.7 * j; slo.color.set('#ff9146').lerp(new Color('#ffe9bd'), MathUtils.smoothstep(el, 0, 26));
    nieb.intensity = 1 + .8 * MathUtils.smoothstep(el, -8, 14); nieb.color.set('#8fa6d8').lerp(new Color('#e6eef7'), MathUtils.smoothstep(el, -6, 12)); nieb.groundColor.set('#5a5f70').lerp(new Color('#c6c2b2'), MathUtils.smoothstep(el, -6, 12));
    s.background = new Color('#17332d').lerp(new Color('#f4d2b3'), MathUtils.smoothstep(el, -8, 1)).lerp(new Color('#f1f5f2'), MathUtils.smoothstep(el, 1, 14));
    okna.forEach(({ o, m }) => { const u = lit?.get(o) || 0; m.color.set(u >= .25 ? '#ff9a1a' : u > 0 ? '#ffd08a' : '#5aa9dc'); }); podlogi.forEach(q => { if (q.userData.pok !== 'taras') q.material.emissive.copy(q.userData.pok === wyb ? new Color('#b8501a') : q.material.userData.e); });
    r.shadowMap.needsUpdate = true; rys();
  }
  let trybK = 'skos';
  function kamera(tryb) { trybK = tryb; const k = kam.aspect < 1.45 ? Math.min(1.45 / kam.aspect, 1.75) : 1; st.target.set(0, tryb === 'gora' ? -2 : tryb === 'blisko' ? 0 : .5, tryb === 'gora' ? 0 : tryb === 'blisko' ? .5 : 2.6); kam.position.set(...(tryb === 'gora' ? [0, -2.6, 80 * k] : tryb === 'blisko' ? [5 * k, -20 * k, 27 * k] : [11 * k, -39 * k, 36 * k])); st.update(); rys(); }
  const wym = () => { const w = el.clientWidth, h = el.clientHeight; if (!w || !h) return; r.setSize(w, h, false); const stary = kam.aspect; kam.aspect = w / h; kam.updateProjectionMatrix(); if (Math.abs(stary / kam.aspect - 1) > .15) kamera(trybK); else rys(); }; new ResizeObserver(wym).observe(el); wym();
  const rc = new Raycaster(); let dol = null; r.domElement.addEventListener('pointerdown', e => dol = [e.clientX, e.clientY]); r.domElement.addEventListener('pointerup', e => { if (!dol || Math.hypot(e.clientX - dol[0], e.clientY - dol[1]) > 6) return; const q = r.domElement.getBoundingClientRect(); rc.setFromCamera(new Vector2((e.clientX - q.left) / q.width * 2 - 1, 1 - (e.clientY - q.top) / q.height * 2), kam); const t = rc.intersectObjects(podlogi)[0]; if (t) klikPokoj?.(t.object.userData.pok); });
  return { wstawDom, dzialka, odswiez, kamera, opcje(o) { Object.assign(stan, o); trybDachu(); }, obrot(d) { const v = kam.position.clone().sub(st.target).applyAxisAngle(new Vector3(0, 0, 1), d); kam.position.copy(st.target).add(v); st.update(); }, zblizenie(f) { const v = kam.position.clone().sub(st.target); v.setLength(MathUtils.clamp(v.length() * f, st.minDistance, st.maxDistance)); kam.position.copy(st.target).add(v); st.update(); } };
}
