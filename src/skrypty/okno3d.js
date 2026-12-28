// Okno 3D na stronie domu: obracanie, warianty A–D, data i godzina, cień liczony z położenia słońca w Garwolinie.
import {
  WebGLRenderer, Scene, PerspectiveCamera, Color, Fog, Group, Mesh, InstancedMesh, Matrix4, Vector3, Quaternion, Object3D,
  MeshStandardMaterial, MeshBasicMaterial, PlaneGeometry, ConeGeometry, IcosahedronGeometry, CanvasTexture, RepeatWrapping,
  SRGBColorSpace, DirectionalLight, HemisphereLight, PointLight, PCFShadowMap, ACESFilmicToneMapping, DoubleSide, MathUtils,
} from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { slonce, hhmm } from './slonce.js';

const PW = 30.5, PD = 36;
// Osie sceny: X w prawo i Y w głąb działki, patrząc z ulicy. Azymut osi Y: 150° (Brzozowa, A i B) lub 330° (Świerkowa, C i D).
const OSY = { A: 150, B: 150, C: 330, D: 330 };

function plotno(w, h, rysuj, naMetr) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; rysuj(c.getContext('2d'), w, h);
  const t = new CanvasTexture(c); t.wrapS = t.wrapT = RepeatWrapping; t.colorSpace = SRGBColorSpace; t.anisotropy = 8; t.repeat.set(1 / naMetr[0], 1 / naMetr[1]); return t;
}
const los = (() => { let s = 7; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();
const cegly = (kol, fuga, nx, ny) => (g, w, h) => {
  g.fillStyle = fuga; g.fillRect(0, 0, w, h); const a = w / nx, b = h / ny;
  for (let j = 0; j < ny; j++) for (let i = -1; i < nx; i++) { g.fillStyle = kol[Math.floor(los() * kol.length)]; const x = (i + (j % 2) / 2) * a; g.fillRect(x + 1, j * b + 1, a - 2, b - 2); if (i < 0) g.fillRect(x + w + 1, j * b + 1, a - 2, b - 2); }
};
function materialy() {
  const m = (color, roughness = .85, o = {}) => new MeshStandardMaterial({ color, roughness, ...o });
  const dach = plotno(256, 256, (g, w, h) => { for (let x = 0; x < w; x++) { const f = Math.cos(x / w * Math.PI * 8); const v = Math.round(66 + 13 * f); g.fillStyle = `rgb(${v},${v + 2},${v + 7})`; g.fillRect(x, 0, 1, h); } g.fillStyle = 'rgba(10,10,14,.55)'; for (let j = 0; j < 4; j++) g.fillRect(0, j * h / 4, w, 5); }, [1.2, 1.44]);
  const deski = plotno(256, 256, (g, w, h) => { for (let j = 0; j < 8; j++) { const v = los() * 22; g.fillStyle = `rgb(${150 + v},${104 + v},${70 + v * .7})`; g.fillRect(0, j * h / 8, w, h / 8); g.fillStyle = 'rgba(40,22,10,.6)'; g.fillRect(0, j * h / 8, w, 2); } }, [2, 1.12]);
  return {
    roof: m('#fff', .75, { map: dach, side: DoubleSide }), deck: m('#fff', .8, { map: deski }), wood: m('#c49468', .75),
    pave2: m('#fff', .9, { map: plotno(256, 256, cegly(['#8c8983', '#97938c', '#827f7a', '#a09c95'], '#6a6762', 8, 12), [1.92, 1.92]) }),
    path2: m('#fff', .9, { map: plotno(256, 256, cegly(['#b3aca0', '#bdb6aa', '#a9a297'], '#8b8579', 6, 12), [1.92, 1.92]) }),
    plaster: m('#efece4', .95), plinth: m('#6a6d72'), dark: m('#33373d', .5), frame: m('#2d3035', .5), door: m('#6d4a30', .6), garage: m('#4a4f56', .5),
    wood2: m('#fff', .8, { map: deski }), beton: m('#b9b8b4', .9), stone: m('#cbc5b9', .9), graf: m('#4b4e54', .85), szary: m('#8d8984', .85), beige: m('#c9b79c', .9), braz: m('#6b4f3d', .8), ramad: m('#8a5a35', .6), doorw: m('#9a6a42', .6), dark2: m('#2a2f36', .3),
    post: m('#d8d3c9'), cap: m('#5a5c60'), soil: m('#4a3728', 1), bark: m('#6e4f38', 1), conc: m('#b4b4b0'), white: m('#eceded', .5), lid: m('#3a6fb5', .6), log: m('#b08a5c'), trunk: m('#6f553d', 1),
    glass: new MeshStandardMaterial({ color: '#4d6274', roughness: .08, metalness: .2, transparent: true, opacity: .55 }),
    gh: new MeshStandardMaterial({ color: '#dff0f4', roughness: .1, transparent: true, opacity: .28, side: DoubleSide, depthWrite: false }),
    room: m('#d9c3a0', 1, { emissive: '#ffb765', emissiveIntensity: 0 }), curtain: m('#e9e2d4', 1, { emissive: '#ffc787', emissiveIntensity: 0 }), lamp: m('#fff2dc', .6, { emissive: '#ffc27a', emissiveIntensity: 0 }),
  };
}
const ZIELEN = { t: ['#3f6b35', '#4c7a3e', '#375f30'], sg: ['#4f8238'], sl: ['#9db648'], sy: ['#b99a35'], sp: ['#b0567a'], sv: ['#7d68ad'], sw: ['#d8dccb'], sr: ['#8e3439'], cg: ['#5b8f3c'], cg2: ['#86a848'], cp: ['#e2a3b8'], cr: ['#8f2f38'] };
function bryla(ksztalt) { // nieregularna bryła rośliny z trójkątów
  const g = ksztalt === 'stozek' ? new ConeGeometry(.5, 1, 9, 5) : new IcosahedronGeometry(.5, 3); const p = g.attributes.position;
  if (ksztalt === 'stozek') { g.rotateX(Math.PI / 2); g.translate(0, 0, .5); }
  const h = (x, y, z) => { const s = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5; return s - Math.floor(s); };
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = .86 + .28 * h(Math.round(x * 50), Math.round(y * 50), Math.round(z * 50)); p.setXYZ(i, x * k, y * k, ksztalt === 'stozek' ? z : z * (.92 + .1 * k)); }
  g.computeVertexNormals(); return g;
}
function korona() { // korona drzewa z kilkunastu mniejszych brył
  const cz = [new IcosahedronGeometry(.36, 1)];
  for (let i = 0; i < 26; i++) { const z = 1 - 1.55 * (i + .5) / 26, a = i * 2.39996, q = Math.sqrt(1 - z * z), g = new IcosahedronGeometry(.13 + .07 * los(), 1); g.rotateZ(a); g.translate(.34 * q * Math.cos(a), .34 * q * Math.sin(a), .33 * z); cz.push(g); }
  return mergeGeometries(cz);
}

export async function otworz(el, dom, stan, zmiana) {
  const r = new WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
  r.setPixelRatio(Math.min(devicePixelRatio, 2)); r.shadowMap.enabled = true; r.shadowMap.type = PCFShadowMap; r.shadowMap.autoUpdate = false; r.toneMapping = ACESFilmicToneMapping;
  const s = new Scene(), kam = new PerspectiveCamera(38, 1, .5, 900); kam.up.set(0, 0, 1); s.fog = new Fog('#cfdbe4', 110, 420);
  el.append(r.domElement); r.domElement.setAttribute('aria-hidden', 'true');
  const st = new OrbitControls(kam, r.domElement); st.enableDamping = false; st.minDistance = 14; st.maxDistance = 95; st.maxPolarAngle = Math.PI * .485; st.enablePan = false; st.zoomSpeed = .7;
  r.domElement.style.touchAction = 'pan-y'; // przewijanie strony palcem w pionie zostaje, obrót działa w poziomie i dwoma palcami

  const mat = materialy(), lad = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), stozek = bryla('stozek'), kula = bryla('kula'), kor3 = korona();
  const slo = new DirectionalLight('#fff', 3), nieb = new HemisphereLight('#cfe0f2', '#8d8f6a', 1.2);
  slo.castShadow = true; const rozm = matchMedia('(max-width:700px)').matches ? 2048 : 4096; slo.shadow.mapSize.set(rozm, rozm); Object.assign(slo.shadow.camera, { left: -30, right: 30, top: 30, bottom: -30, near: 1, far: 190 }); slo.shadow.bias = -.0006; slo.shadow.normalBias = .04;
  slo.target.position.set(PW / 2, PD / 2, 0); s.add(slo, slo.target, nieb);
  const plask = (x0, x1, y0, y1, z, m) => { const q = new Mesh(new PlaneGeometry(x1 - x0, y1 - y0), m); q.position.set((x0 + x1) / 2, (y0 + y1) / 2, z); q.receiveShadow = true; s.add(q); return q; };
  const trawa = plotno(512, 512, (g, w, h) => { g.fillStyle = '#7ca54d'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(255,255,210,.13)'; for (let i = 0; i < 8; i += 2) g.fillRect(i * w / 8, 0, w / 8, h); for (let i = 0; i < 9000; i++) { g.fillStyle = los() > .5 ? 'rgba(40,80,20,.13)' : 'rgba(220,240,140,.10)'; g.fillRect(los() * w, los() * h, 2, 4); } }, [1, 1]); trawa.repeat.set(PW / 8.8, PD / 8.8);
  const pole = plotno(512, 512, (g, w, h) => { g.fillStyle = '#98a273'; g.fillRect(0, 0, w, h); for (let i = 0; i < 5000; i++) { g.fillStyle = los() > .5 ? 'rgba(90,96,50,.10)' : 'rgba(225,215,165,.12)'; const q = 3 + los() * 16; g.beginPath(); g.ellipse(los() * w, los() * h, q, q * .6, los() * 3, 0, 7); g.fill(); } }, [1, 1]); pole.repeat.set(870 / 24, 870 / 24);
  plask(-420, 450, -420, 450, -.06, new MeshStandardMaterial({ map: pole, roughness: 1 })); plask(0, PW, 0, PD, 0, new MeshStandardMaterial({ map: trawa, roughness: 1 }));
  plask(-420, 450, -8, -2.5, -.03, new MeshStandardMaterial({ color: '#b9b2a4', roughness: 1 }));
  const napis = plotno(1024, 128, () => {}, [1, 1]); const tab = new Mesh(new PlaneGeometry(14, 1.75), new MeshBasicMaterial({ map: napis, transparent: true })); tab.position.set(PW / 2, -5.2, .02); s.add(tab);
  const ulica = n => { const g = napis.image.getContext('2d'); g.clearRect(0, 0, 1024, 128); g.fillStyle = '#4c473d'; g.font = '600 78px "IBM Plex Sans", sans-serif'; g.textAlign = 'center'; g.fillText(n, 512, 90); napis.needsUpdate = true; };

  const pobierz = async n => { const { scene } = await lad.loadAsync(`/3d/${n}.glb`); scene.traverse(o => { if (!o.isMesh) return; const k = `${o.name}|${o.parent?.name}`.match(/x_([a-z0-9]+)/)?.[1]; o.material = mat[k] || mat.conc; o.castShadow = !/^(gh|glass|room|curtain|lid|path2|pave2)$/.test(k); o.receiveShadow = !/^(gh|glass|room)$/.test(k); }); return scene; };
  const pam = new Map(), raz = (k, f) => { if (!pam.has(k)) pam.set(k, f()); return pam.get(k); };
  const domP = raz('dom', () => pobierz(`dom_${dom}`));
  const rosliny = l => { const G = new Group(), wg = {}; for (const p of l) (wg[p[0]] ??= []).push(p);
    for (const [k, ps] of Object.entries(wg)) { const im = new InstancedMesh(k === 't' ? stozek : k[0] === 'c' ? kor3 : kula, new MeshStandardMaterial({ roughness: 1, flatShading: true }), ps.length), M = new Matrix4(), q = new Quaternion(), c = new Color();
      ps.forEach(([, x, y, z, sx, sz], i) => { const kor = k[0] === 'c', d = kor ? sx * 3.1 : sx; q.setFromAxisAngle(new Vector3(0, 0, 1), i * 2.4); M.compose(new Vector3(x, y, k === 't' ? z : kor ? z : z + d * .4), q, new Vector3(d, d, k === 't' ? sz : d)); im.setMatrixAt(i, M); const zl = ZIELEN[k] || ZIELEN.sg; im.setColorAt(i, c.set(zl[i % zl.length]).multiplyScalar(.92 + .16 * ((i * .618) % 1))); });
      im.castShadow = im.receiveShadow = true; im.frustumCulled = false; G.add(im); } return G; };
  let akt = null, nr = 0; const swiatla = [];
  const rys = () => { r.render(s, kam); const a = Math.atan2(st.target.x - kam.position.x, st.target.y - kam.position.y); zmiana?.({ kompas: MathUtils.radToDeg(a) + OSY[stan.w] }); };
  st.addEventListener('change', rys);

  function kamera() { const f = kam.aspect < 1.4 ? Math.min(1.4 / kam.aspect, 1.7) : 1; st.target.set(PW / 2, 14, 0); const bok = dom === 'p14' ? -9 : 24; /* P.14: widok na otwarty szczyt */ const p = { A: stan.odb ? [bok, -23, 19] : [PW - bok, -23, 19], B: [-7, -18, 19], C: stan.odb ? [bok, -23, 19] : [PW - bok, -23, 19], D: [37.5, -18, 19] }[stan.w]; kam.position.set(PW / 2 + (p[0] - PW / 2) * f, 15 + (p[1] - 15) * f, p[2] * f); st.update(); }
  function swiatlo() {
    const { az, el } = slonce(stan.d, stan.t), k = MathUtils.degToRad(az - OSY[stan.w]), e = MathUtils.degToRad(Math.max(el, 1.5));
    slo.position.set(PW / 2 + Math.sin(k) * Math.cos(e) * 90, PD / 2 + Math.cos(k) * Math.cos(e) * 90, Math.sin(e) * 90);
    const dz = MathUtils.smoothstep(el, -1, 14), zm = MathUtils.smoothstep(-el, -4, 6);
    slo.intensity = el <= -.5 ? 0 : .6 + 2.9 * dz; slo.color.set('#ff9a55').lerp(new Color('#fff3e2'), MathUtils.smoothstep(el, 0, 24));
    nieb.intensity = .95 + .65 * MathUtils.smoothstep(el, -6, 18); nieb.color.set('#8fa3d6').lerp(new Color('#dbe8f5'), dz); nieb.groundColor.set('#50525f').lerp(new Color('#b7b5a8'), dz);
    const tlo = new Color('#1d2740').lerp(new Color('#e7b48c'), MathUtils.smoothstep(el, -7, 2)).lerp(new Color('#cfdfec'), MathUtils.smoothstep(el, 2, 16)); s.background = tlo; s.fog.color.copy(tlo);
    mat.room.emissiveIntensity = 1.3 * zm; mat.curtain.emissiveIntensity = .8 * zm; mat.lamp.emissiveIntensity = 2.5 * zm; swiatla.forEach(l => l.intensity = l.userData.moc * zm);
    r.toneMappingExposure = 1.02; r.shadowMap.needsUpdate = true; rys(); zmiana?.({ slonce: el, az });
  }
  async function wariant(w, zKamera = true) {
    const moj = ++nr, uk = w === 'C' ? 'A' : w; zmiana?.({ laduje: true });
    const [d, t, j] = await Promise.all([domP, raz('t' + uk, () => pobierz(`teren_${dom}_${uk}`)), raz('j' + uk, async () => (await fetch(`/3d/${dom}_${uk}.json`)).json())]);
    if (moj !== nr) return; if (akt) s.remove(akt); swiatla.length = 0; stan.w = w;
    akt = new Group(); const D = new Group(); D.matrixAutoUpdate = false; D.matrix.set(...j.m.flat()); D.add(d); akt.add(D, t, raz('r' + uk, () => rosliny(j.p)));
    j.l.concat(j.k.slice(0, 3)).slice(0, 7).forEach((p, i) => { const l = new PointLight('#ffb468', 0, i < j.l.length ? 11 : 6, 1.7); l.position.set(p[0], p[1], p[2]); l.userData.moc = i < j.l.length ? 16 : 7; swiatla.push(l); akt.add(l); });
    if (uk === 'A' && !stan.odb) { akt.scale.x = -1; akt.position.x = PW; } /* model A z Blendera jest odbity; bez odbicia pokazujemy dom jak na rzucie */ s.add(akt); ulica(w === 'A' || w === 'B' ? 'ul. Brzozowa' : 'ul. Świerkowa'); if (zKamera) kamera(); swiatlo(); zmiana?.({ laduje: false });
  }
  const wymiar = () => { const { clientWidth: w, clientHeight: h } = el; if (!w || !h) return; r.setSize(w, h, false); const stary = kam.aspect; kam.aspect = w / h; kam.updateProjectionMatrix(); if (akt) { if (Math.abs(stary / kam.aspect - 1) > .15) kamera(); else rys(); } };
  new ResizeObserver(wymiar).observe(el); wymiar(); await wariant(stan.w);
  return { wariant, swiatlo, kamera, obrot(dx) { const v = kam.position.clone().sub(st.target).applyAxisAngle(new Vector3(0, 0, 1), dx); kam.position.copy(st.target).add(v); st.update(); }, zblizenie(f) { const v = kam.position.clone().sub(st.target); v.setLength(MathUtils.clamp(v.length() * f, st.minDistance, st.maxDistance)); kam.position.copy(st.target).add(v); st.update(); } };
}
export { slonce, hhmm };
