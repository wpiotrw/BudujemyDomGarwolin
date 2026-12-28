"""Samochód rodzinny kombi: gładka bryła z pola odległości (marching cubes), własny projekt bez znaków marki.
Gabaryt jak Škoda Octavia Combi: 4,70 x 1,83 x 1,47 m, rozstaw osi 2,686 m.
Użycie: python3 auto.py podglad KATALOG | python3 auto.py glb plik.glb ; w scenie: auto.zbuduj(kolor) -> obiekt nadrzędny.
Układ: przód w stronę -y, środek w (0, 0), koła na z = 0."""
import bpy, bmesh, math, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.interpolate import PchipInterpolator as PI, CubicSpline, RegularGridInterpolator as RGI
from scipy.ndimage import distance_transform_edt as edt
L, B, H, OP, OT, RK = 4.698, 1.829, 1.468, .914, 3.600, .327
def pole2d(pts):  # znakowana odleglosc od wieloboku w plaszczyznie x-z (siatka 5 mm)
    from skimage.draw import polygon
    h = .005; X = np.arange(-.4, 5.1, h); Z = np.arange(-.3, 1.9, h); p = np.array(pts); m = np.zeros((len(X), len(Z)), bool)
    rr, cc = polygon((p[:, 0] + .4) / h, (p[:, 1] + .3) / h, m.shape); m[rr, cc] = 1
    from scipy.ndimage import gaussian_filter; from scipy.spatial import cKDTree; from scipy.interpolate import RectBivariateSpline
    q = np.vstack([p, p[:1]]); g = np.vstack([q[i] + (q[i + 1] - q[i]) * np.linspace(0, 1, 40)[:-1, None] for i in range(len(p))]); d = cKDTree(g).query(np.stack(np.meshgrid(X, Z, indexing='ij'), -1).reshape(-1, 2), workers=2)[0].reshape(m.shape)
    S = RectBivariateSpline(X, Z, gaussian_filter(np.where(m, -d, d), 2.5)); return lambda P: S.ev(np.clip(P[..., 0], X[0], X[-1]), np.clip(P[..., 1], Z[0], Z[-1]))
def gladka(P, n=24):  # Catmull-Rom przez punkty
    P = [np.array(q, float) for q in P]; o = []; N = len(P)
    for i in range(N):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % N], P[(i + 2) % N]
        for k in range(n): t = k / n; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o
DOL = pole2d(gladka([(.10, .20), (.03, .34), (.0, .50), (.015, .62), (.065, .745), (.21, .845), (.55, .915), (.95, .965), (1.35, 1.0), (2.2, 1.0), (3.2, 1.015), (4.0, 1.03), (4.45, 1.02), (4.60, .95), (4.645, .80), (4.685, .62), (4.695, .48), (4.655, .33), (4.55, .22), (3.6, .17), (2.2, .165), (.9, .17)]))
KAB = pole2d(gladka([(1.12, .90), (1.40, 1.075), (1.72, 1.265), (2.02, 1.405), (2.35, 1.456), (2.8, 1.468), (3.4, 1.455), (3.95, 1.415), (4.27, 1.365), (4.38, 1.27), (4.50, 1.08), (4.58, .90), (3.8, .7), (2.0, .7)]))
WZ = PI([-.3, .15, .24, .42, .60, .74, .82, .92, 1.0, 1.1, 1.9], [.80, .83, .868, .893, .905, .9145, .907, .878, .835, .78, .5])
WG = PI([.6, .9, 1.0, 1.2, 1.36, 1.44, 1.9], [.80, .795, .772, .688, .612, .57, .40])
PX = PI([-.4, 0, .04, .12, .28, .55, .9, 1.6, 3.2, 3.9, 4.3, 4.5, 4.62, 4.70, 5.1], [-.9, -.40, -.27, -.165, -.082, -.030, -.010, 0, 0, -.014, -.045, -.090, -.165, -.32, -.9])
PG = PI([.8, 1.1, 1.6, 2.2, 3.2, 4.0, 4.4, 4.7], [-.05, -.03, -.006, 0, -.005, -.045, -.09, -.16])
smax = lambda a, b, k: np.maximum(a, b) + np.maximum(k - np.abs(a - b), 0) ** 2 / (4 * k)
smin = lambda a, b, k: np.minimum(a, b) - np.maximum(k - np.abs(a - b), 0) ** 2 / (4 * k)
def f(x, y, z):
    y = np.abs(y); q = lambda F, a, b: F(np.stack([a, b], -1))
    r1 = np.hypot(x - OP, z - RK); r2 = np.hypot(x - OT, z - RK); rr = np.minimum(r1, r2)
    w = WZ(z) + PX(x) + .017 * np.exp(-((rr - .375) / .055) ** 2) * (z > .1)
    s = np.clip((x - .75) / .5, 0, 1) * np.clip((4.45 - x) / .4, 0, 1)
    w = w - .020 * s * np.exp(-((z - .40 - .02 * (x - 2.3)) / .10) ** 2) + .009 * s * np.exp(-(np.abs(z - .775 - .018 * (x - 2.3)) / .022) ** 1.3)
    zg = z + .045 * (y / .8) ** 2 * np.clip((1.5 - x) / .4, 0, 1)
    dol = smax(q(DOL, x, zg), (y - w) * .97, .075)
    dol = dol - .010 * np.exp(-((y - .52 - .10 * x) / .03) ** 2) * np.clip((1.15 - x) / .2, 0, 1) * np.clip((x - .15) / .2, 0, 1) * (z > .7)  # przetloczenia maski
    xg = x - .16 * (y / .62) ** 2 * np.clip((2.3 - x) / .6, 0, 1) + .10 * (y / .62) ** 2 * np.clip((x - 3.9) / .4, 0, 1)
    kab = smax(q(KAB, xg, z + .040 * (y / .6) ** 2), (y - WG(z) - PG(x)) * .93, .10)
    d = smin(dol, kab, .035)
    for r in (r1, r2): d = np.maximum(d, -np.maximum(r - .366, .60 - y))
    return d
def nor(P, e=.002):
    x, y, z = P.T; g = np.stack([f(x + e, y, z) - f(x - e, y, z), f(x, y + e, z) - f(x, y - e, z), f(x, y, z + e) - f(x, y, z - e)], -1); return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)
def zaokr(P, r=.03, n=5):  # wielobok wypukly z zaokraglonymi rogami
    o = []; N = len(P)
    for i in range(N):
        a, b, c = (np.array(P[k % N], float) for k in (i - 1, i, i + 1)); u = a - b; v = c - b; q = min(r, .45 * np.linalg.norm(u), .45 * np.linalg.norm(v)); u = b + u / np.linalg.norm(u) * q; v = b + v / np.linalg.norm(v) * q
        for k in range(n + 1): t = k / n; o.append((1 - t) ** 2 * u + 2 * t * (1 - t) * b + t * t * v)
    return o
def mat(n, c, r=.4, m=0, **k):
    if 'auto_' + n in bpy.data.materials: return bpy.data.materials['auto_' + n]
    M = bpy.data.materials.new('auto_' + n); M.use_nodes = True; b = M.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = m
    for a, v in k.items(): b.inputs[a.replace('_', ' ')].default_value = v
    return M
def zbuduj(kolor=(.045, .085, .13), h=.016, nazwa='auto'):
    from skimage.measure import marching_cubes
    X = np.arange(-.06, L + .06, h); Y = np.arange(-.98, .981, h); Z = np.arange(.12, H + .06, h); V = np.empty((len(X), len(Y), len(Z)), np.float32)
    for i in range(0, len(X), 40): V[i:i + 40] = f(*np.meshgrid(X[i:i + 40], Y, Z, indexing='ij'))
    v, t, _, _ = marching_cubes(V, 0, spacing=(h,) * 3); v = v + [X[0], Y[0], Z[0]]
    for _ in range(2): d = f(*v.T); n = nor(v); v = v - n * np.clip(d, -.01, .01)[:, None]
    MT = [mat('lakier', kolor, .28, .55, Coat_Weight=1., Coat_Roughness=.03), mat('szyba', (.012, .014, .016), .04, 0, Coat_Weight=1.), mat('czarny', (.02, .02, .021), .55), mat('swiatlo', (.75, .78, .80), .08, .6, Coat_Weight=1.), mat('tyl', (.42, .008, .010), .10, 0, Coat_Weight=1.), mat('chrom', (.75, .76, .77), .16, 1), mat('guma', (.022, .022, .023), .8), mat('felga', (.52, .53, .55), .26, .95), mat('led', (1, 1, 1), .3, 0, Emission_Color=(1, .97, .92, 1), Emission_Strength=1.2), mat('tablica', (.85, .85, .83), .5)]
    bm = bmesh.new(); W = [bm.verts.new(p) for p in v]
    for a in t:
        try: bm.faces.new([W[i] for i in a])
        except ValueError: pass
    bm.normal_update(); mi = {m.name[5:]: i for i, m in enumerate(MT)}
    def tnij(P, os, war, na):  # os: funkcja punkt -> (a, b); wektory plaszczyzny w 3D
        A, C = os; P = np.array(P); 
        if sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))) < 0: P = P[::-1]
        lo, hi = P.min(0) - .03, P.max(0) + .03; A, C = Vector(A), Vector(C); PL = []
        F = [q for q in bm.faces if war(q.calc_center_median(), q.normal) and lo[0] < q.calc_center_median().dot(A) < hi[0] and lo[1] < q.calc_center_median().dot(C) < hi[1]]
        AA = A / A.length_squared; CC = C / C.length_squared
        for i in range(len(P)):
            p, q = P[i], P[(i + 1) % len(P)]; e = q - p
            if np.hypot(*e) < 1e-6: continue
            no = (A * e[1] - C * e[0]); co = AA * p[0] + CC * p[1]; g = set(F)
            for q_ in F: g.update(q_.edges); g.update(q_.verts)
            bmesh.ops.bisect_plane(bm, geom=list(g), dist=1e-5, plane_co=co, plane_no=no)
            PL.append((co, no)); S = set(); [S.update(w.link_faces) for q_ in F if q_.is_valid for w in q_.verts]
            F = [q_ for q_ in S if q_.is_valid and all((q_.calc_center_median() - c_).dot(n_) < 1e-7 for c_, n_ in PL) and war(q_.calc_center_median(), q_.normal) and lo[0] < q_.calc_center_median().dot(A) < hi[0] and lo[1] < q_.calc_center_median().dot(C) < hi[1]]
        for q_ in F: q_.material_index = mi[na]
        return F
    x_, z_ = (1, 0, 0), (0, 0, 1)
    OK = [(1.47, .985), (1.60, 1.07), (1.88, 1.235), (2.10, 1.335), (2.35, 1.378), (2.8, 1.392), (3.4, 1.380), (3.86, 1.335), (4.06, 1.24), (4.22, 1.045), (4.10, 1.022), (2.8, .985)]
    for s in (1, -1):
        bok = lambda p, n, s=s: p.y * s > .3 and n.y * s > .35
        tnij(zaokr([(x + (.016 if x < 2 else -.012 if x > 3.8 else 0) * -1, z + (.014 if z > 1.1 else -.014)) for x, z in OK], .05), (x_, z_), bok, 'czarny'); tnij(zaokr(OK, .05), (x_, z_), bok, 'szyba')
        for a, b in ((2.52, 2.62), (3.50, 3.58)): tnij([(a + .02, .9), (b + .02, .9), (b - .03, 1.42), (a - .03, 1.42)], (x_, z_), lambda p, n, bok=bok: bok(p, n) and p.z > 1.0 - .015 and p.z < 1.385 and 1.5 < p.x < 4.2 and p.z > .985 + .0285 * max(0, p.x - 2.8), 'czarny')
        # lampy: rzut po skosie naroznika
        tnij(zaokr([(.60, .675), (.62, .760), (1.02, .805), (1.38, .815), (1.31, .755), (1.02, .69)], .02), ((1, s, 0), z_), lambda p, n, s=s: p.y * s > .3 and p.x < .75 and n.z < .75, 'swiatlo')
        tnij(zaokr([(.42, .815), (.40, .915), (.85, .955), (1.32, .955), (1.24, .865), (.86, .80)], .025), ((-1, s, 0), z_), lambda p, n: False, 'tyl')
        tnij([(a - 4.698, b) for a, b in zaokr([(.42, .815), (.40, .915), (.85, .955), (1.32, .955), (1.24, .865), (.86, .80)], .025)], ((-1, s, 0), z_), lambda p, n, s=s: p.y * s > .3 and p.x > 3.95 and n.z < .75, 'tyl')
    y_ = (0, 1, 0)
    tnij(zaokr([(-.655, 1.02), (.655, 1.02), (.535, 1.375), (-.535, 1.375)], .07), (y_, z_), lambda p, n: n.x < -.25 and 1.15 < p.x < 2.3 and p.z > 1.0, 'szyba')
    tnij(zaokr([(-.60, 1.035), (.60, 1.035), (.50, 1.318), (-.50, 1.318)], .06), (y_, z_), lambda p, n: n.x > .3 and p.x > 4.2, 'szyba')
    przod = lambda p, n: n.x < -.2 and p.x < .5
    tnij(zaokr([(-.50, .585), (.50, .585), (.545, .725), (-.545, .725)], .03), (y_, z_), przod, 'czarny'); tnij(zaokr([(-.60, .275), (.60, .275), (.50, .41), (-.50, .41)], .03), (y_, z_), przod, 'czarny')
    for s in (1, -1): tnij(zaokr([(s * .67, .30), (s * .79, .33), (s * .79, .47), (s * .69, .44)], .02), (y_, z_), przod, 'czarny')
    tnij(zaokr([(-.66, .235), (.66, .235), (.56, .355), (-.56, .355)], .03), (y_, z_), lambda p, n: n.x > .1 and p.x > 4.3, 'czarny')
    for q in bm.faces:
        c = q.calc_center_median()
        if c.z < .23 or (min(math.hypot(c.x - OP, c.z - RK), math.hypot(c.x - OT, c.z - RK)) < .3675): q.material_index = mi['czarny']
    me = bpy.data.meshes.new(nazwa); bmesh.ops.triangulate(bm, faces=[q for q in bm.faces if len(q.verts) > 4]); bm.to_mesh(me); bm.free()
    [me.materials.append(m) for m in MT]; me.shade_smooth(); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    o = bpy.data.objects.new(nazwa + '_bryla', me); bpy.context.scene.collection.objects.link(o); N = nor(co)
    zag = np.minimum(np.hypot(co[:, 0] - OP, co[:, 2] - RK), np.hypot(co[:, 0] - OT, co[:, 2] - RK)) < .375
    if zag.any(): me.normals_split_custom_set_from_vertices([tuple(w) if not z else (0, 0, 0) for w, z in zip(N, zag)])
    tree = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()); ob = [o]
    def dodaj(m, n, k): m.materials.append(MT[mi[k]]); q = bpy.data.objects.new(nazwa + '_' + n, m); bpy.context.scene.collection.objects.link(q); ob.append(q); return q
    def rura(P, r, k, n='linia', zam=False):
        c = bpy.data.curves.new(n, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 2; s = c.splines.new('POLY'); s.points.add(len(P) - 1); [setattr(s.points[i], 'co', (*p, 1)) for i, p in enumerate(P)]; s.use_cyclic_u = zam; c.use_fill_caps = True; return dodaj(c, n, k)
    def bryla(P, k, s, r=.4, n='det'):  # zaokraglona kostka
        b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=s, verts=b.verts); bmesh.ops.bevel(b, geom=b.edges[:], offset=min(s) * r, segments=4, profile=.5, affect='EDGES'); m = bpy.data.meshes.new(n); b.to_mesh(m); b.free(); m.shade_smooth(); q = dodaj(m, n, k); q.location = P; return q
    def bokP(x, z, s): h_ = tree.ray_cast(Vector((x, s * 1.5, z)), Vector((0, -s, 0))); return h_[0]
    def lin(pts, s, m=26):
        o_ = []; 
        for a, b in zip(pts, pts[1:]):
            for i in range(m): t = i / m; q = bokP(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, s); q and o_.append(q)
        q = bokP(*pts[-1], s); q and o_.append(q); return o_
    for s in (1, -1):
        rura(lin([(1.44, .97), (1.36, .80), (1.345, .55), (1.42, .27)], s), .0032, 'czarny'); rura(lin([(2.555, .99), (2.55, .7), (2.53, .25)], s), .0032, 'czarny'); rura(lin([(3.545, 1.01), (3.53, .82), (3.36, .66), (3.22, .52), (3.15, .25)], s), .0032, 'czarny')
        rura(lin([(1.42, .262), (3.16, .262)], s, 60), .003, 'czarny'); rura(lin([(x, z - .012) for x, z in ((1.49, .985), (2.8, .985), (4.10, 1.022), (4.20, 1.04))], s, 50), .0045, 'chrom', 'listwa')
        for x in (2.36, 3.36): p = bokP(x, .865, s); q = bryla(p + Vector((0, s * .012, 0)), 'lakier', (.20, .028, .026), .45, 'klamka')
        p = bokP(1.70, 1.02, s); q = bryla(Vector((1.66, s * .985, 1.045)), 'lakier', (.13, .20, .135), .42, 'lusterko'); q.rotation_euler = (0, 0, s * .12); q = bryla(Vector((1.728, s * .985, 1.045)), 'szyba', (.012, .165, .10), .4, 'lustro'); q.rotation_euler = (0, 0, s * .12); bryla(Vector((1.69, s * .865, .99)), 'czarny', (.07, .13, .035), .4, 'ramie')
        P = []; 
        for i in range(41):
            x = 2.12 + i / 40 * 1.95; h_ = tree.ray_cast(Vector((x, s * (.555 - .02 * max(0, x - 3.2)), 2)), Vector((0, 0, -1)))[0]; e = min(i, 40 - i) / 3; P.append(h_ + Vector((0, 0, .032 * min(1, e))))
        rura(P, .013, 'chrom', 'reling')
        # klosz: pasek swiatla dziennego
        P = []
        for i in range(30):
            t = .64 + i / 29 * .62; z = .692 + .066 * (i / 29) ** 1.4; h_ = tree.ray_cast(Vector((t - 1.2, s * 1.2, z)), Vector((1, -s, 0)).normalized())[0] if 0 else tree.ray_cast(Vector((-1 + t / 2, s * (1 + t / 2), z)), Vector((1, -s, 0)).normalized())[0]; h_ and P.append(h_)
        rura(P, .0065, 'led', 'dzienne')
        P = []
        for i in range(30):
            t = .46 + i / 29 * .76; z = .845 + .055 * (i / 29); h_ = tree.ray_cast(Vector((L + 1 - t / 2, s * (1 + t / 2), z)), Vector((-1, -s, 0)).normalized())[0]; h_ and P.append(h_)
        rura(P, .006, 'tyl', 'tylpas')
    def czolo(y, z, d=1): return tree.ray_cast(Vector((-1 if d > 0 else 6, y, z)), Vector((d, 0, 0)))[0]
    for z, w in ((.612, .49), (.636, .50), (.660, .51), (.684, .515), (.706, .52), (.30, .56), (.33, .54), (.36, .52), (.385, .50)): rura([czolo(-w + 2 * w * i / 40, z) for i in range(41)], .0045, 'grafit' if 0 else 'czarny', 'zebro')
    rura([czolo(-.545 + 1.09 * i / 50, .733) + Vector((-.003, 0, 0)) for i in range(51)], .006, 'chrom', 'listwa'); rura([czolo(-.60 + 1.2 * i / 50, .262) + Vector((-.003, 0, 0)) for i in range(51)], .005, 'chrom', 'listwa')
    # maska, klapa
    dach = lambda x, y: tree.ray_cast(Vector((x, y, 2)), Vector((0, 0, -1)))[0]
    for s in (1, -1): rura([dach(.30 + .82 * i / 30, s * (.70 + .085 * min(1, i / 14))) for i in range(31)], .003, 'czarny'); rura([czolo(s * (.70 - .02 * i / 14), 1.0 - .46 * i / 14, -1) for i in range(15)], .003, 'czarny')
    rura([czolo(-.68 + 1.36 * i / 30, .545, -1) for i in range(31)], .003, 'czarny'); rura([dach(.13 + .17 * abs(-1 + 2 * i / 40) ** 3, -.70 + 1.4 * i / 40) for i in range(41)], .003, 'czarny')
    p = czolo(0, .49); bryla(p + Vector((-.004, 0, 0)), 'tablica', (.012, .52, .112), .3, 'tablica'); p = czolo(0, .70, -1); q = bryla(p + Vector((.002, 0, 0)), 'tablica', (.012, .52, .112), .3, 'tablica'); q.rotation_euler = (0, -.10, 0)
    q = bryla(Vector((4.285, 0, 1.362)), 'lakier', (.15, 1.0, .020), .45, 'spojler'); q.rotation_euler = (0, .16, 0); bryla(dach(3.98, 0) + Vector((0, 0, .02)), 'czarny', (.15, .035, .05), .45, 'antena')
    # kola
    def tok(pr, n, k, nn): 
        m = bpy.data.meshes.new(nn); V_ = [(r * math.cos(2 * math.pi * i / n), y, r * math.sin(2 * math.pi * i / n)) for r, y in pr for i in range(n)]; F_ = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(pr) - 1) for i in range(n)]; m.from_pydata(V_, [], F_); m.shade_smooth(); m.materials.append(MT[mi[k]]); return m
    G = tok([(.225, .085), (.232, .104), (.262, .113), (.295, .108), (.315, .092), (.326, .06), (.327, 0), (.326, -.06), (.315, -.092), (.262, -.113), (.225, -.09)], 56, 'guma', 'opona'); O_ = tok([(.226, .102), (.231, .104), (.227, .108), (.215, .100), (.207, .06), (.205, -.09)], 56, 'felga', 'obrecz'); T_ = tok([(.0, .015), (.15, .015), (.152, -.01)], 40, 'chrom', 'tarcza'); C_ = tok([(.0, .088), (.028, .088), (.036, .080), (.040, .04)], 24, 'felga', 'piasta')
    b = bmesh.new()
    for k in range(5):
        for s in (-1, 1):
            a0 = 2 * math.pi * k / 5; P = []
            for r, w, off, y in ((.028, .017, .020, .075), (.11, .0135, .032, .083), (.17, .0125, .047, .092), (.216, .015, .062, .094)):
                for (dw, dy) in ((-w, 0), (-w * .55, .010), (w * .55, .010), (w, 0), (w, -.028), (-w, -.028)):
                    t = s * off + dw; P.append(b.verts.new((r * math.cos(a0) - t * math.sin(a0), y + dy, r * math.sin(a0) + t * math.cos(a0))))
            for j in range(3):
                for i in range(6): b.faces.new((P[j * 6 + i], P[j * 6 + (i + 1) % 6], P[(j + 1) * 6 + (i + 1) % 6], P[(j + 1) * 6 + i]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces); S_ = bpy.data.meshes.new('szprychy'); b.to_mesh(S_); b.free(); S_.materials.append(MT[mi['felga']])
    for x in (OP, OT):
        for s in (1, -1):
            for m in (G, O_, T_, C_, S_): q = bpy.data.objects.new(nazwa + '_kolo', m); bpy.context.scene.collection.objects.link(q); q.location = (x, s * .772, RK); q.rotation_euler = (0, .3 + x, 0 if s > 0 else math.pi); ob.append(q)
    e = bpy.data.objects.new(nazwa, None); bpy.context.scene.collection.objects.link(e)
    s_ = bpy.data.objects.new(nazwa + '_s', None); bpy.context.scene.collection.objects.link(s_); s_.parent = e; s_.rotation_euler = (0, 0, math.pi / 2); s_.location = (0, -L / 2, 0)
    for q in ob: q.parent = s_
    return e
def podglad(kat):
    S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.samples = 24; S.cycles.use_denoising = True; S.render.resolution_x = 900; S.render.resolution_y = 520; S.view_settings.view_transform = 'AgX'
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .58, .62, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
    bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(mat('podl', (.35, .35, .34), .5))
    for p, e, sz in (((-3, -3, 5), 350, 4), ((4, 2, 5), 300, 5), ((0, 0, 5), 160, 3)): l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = sz; q = bpy.data.objects.new('a', l); S.collection.objects.link(q); q.location = p; q.rotation_euler = (Vector((0, 0, .5)) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    c = bpy.data.cameras.new('c'); c.lens = 50; k = bpy.data.objects.new('c', c); S.collection.objects.link(k); S.camera = k
    for n, p in (('a', (-4.2, -5.6, 1.6)), ('b', (7.4, 0, 1.0)), ('c', (4.6, 5.6, 1.9)), ('d', (0, -7.2, 1.1))): k.location = p; k.rotation_euler = (Vector((0, 0, .68)) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = f'{kat}/auto_{n}.png'; bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); import time; t0 = time.time(); zbuduj(); print('bryla', time.time() - t0); bpy.ops.wm.save_as_mainfile(filepath='/home/claude/r3d/mod/auto.blend'); podglad(sys.argv[2])
