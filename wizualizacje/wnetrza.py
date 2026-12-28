"""Fotorealistyczne wnetrza i rzuty 3D z gory (Blender/bpy, Cycles). Uklad scian, okien, drzwi i mebli z danych spaceru.
  node tools/spacer/eksport.mjs /home/claude/r3d/wn ; python3 get_wn.py /home/claude/r3d ; python3 auto.py podglad /tmp (tworzy mod/auto.blend)
  python3 wnetrza.py <dom> gora 1600 1100 48 plik.png
  python3 wnetrza.py <dom> x,y,z,cx,cy,cz,ogniskowa 1600 1067 96 plik.png   (kamera i cel w ukladzie domu)"""
import bpy, bmesh, json, math, sys, os, random, numpy as np
from mathutils import Vector, Matrix, noise, Euler
R3 = '/home/claude/r3d'; dom, widok, RX, RY, SPP, PLIK = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
GORA = widok == 'gora'; CIECIE = 1.5; LA = float(os.environ.get('LAMPY', .9))
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; COL = S.collection
D = json.load(open(f'{R3}/wn/{dom}.json')); random.seed(5)
# ---------- materialy ----------
def wezly(n, r=.5, met=0, **k):
    M = bpy.data.materials.new(n); M.use_nodes = True; T = M.node_tree; b = T.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = met
    for a, v in k.items(): b.inputs[a.replace('_', ' ')].default_value = v
    return M, T, b
def obraz(T, f, co, cs=True):
    n = T.nodes.new('ShaderNodeTexImage'); p = f'{R3}/tex/{f}'; n.image = bpy.data.images.load(p, check_existing=True); n.image.colorspace_settings.name = 'sRGB' if cs else 'Non-Color'; T.links.new(co, n.inputs[0]); return n
def srednia(f):
    from PIL import Image; a = np.asarray(Image.open(f'{R3}/tex/{f}').convert('RGB').resize((64, 64)), float) / 255; return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4).mean((0, 1))
def mat(n, tex=None, sk=1., kol=None, r=.5, bump=.3, sat=1., kontr=1., met=0, rot=0, szum=0, rmap=True, box=False, **k):
    """kolor z atrybutu 'kol' (albo stala kol); faktura znormalizowana do sredniej 1, wiec kolor zostaje zadany"""
    M, T, b = wezly(n, r, met, **k); L = T.links
    if kol is None: a = T.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'kol'; c = a.outputs['Color']
    else: a = T.nodes.new('ShaderNodeRGB'); a.outputs[0].default_value = (*kol, 1); c = a.outputs[0]
    if tex:
        tc = T.nodes.new('ShaderNodeTexCoord'); mp = T.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / sk,) * 3; mp.inputs['Rotation'].default_value = (0, 0, rot); L.new(tc.outputs['Object' if box else 'UV'], mp.inputs[0]); F = f'{tex}/{tex}_1K-JPG_'
        im = obraz(T, F + 'Color.jpg', mp.outputs[0]); sr = srednia(F + 'Color.jpg'); h = T.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; L.new(im.outputs[0], h.inputs['Color'])
        g = sr.mean(); sr = g + (sr - g) * sat; dz = T.nodes.new('ShaderNodeVectorMath'); dz.operation = 'DIVIDE'; dz.inputs[1].default_value = tuple(np.maximum(sr, .01)); L.new(h.outputs[0], dz.inputs[0])
        mk = T.nodes.new('ShaderNodeMix'); mk.data_type = 'VECTOR'; mk.inputs[0].default_value = kontr; mk.inputs[4].default_value = (1, 1, 1); L.new(dz.outputs[0], mk.inputs[5]); mm = T.nodes.new('ShaderNodeVectorMath'); mm.operation = 'MULTIPLY'; L.new(c, mm.inputs[0]); L.new(mk.outputs[1], mm.inputs[1]); c = mm.outputs[0]
        nm = obraz(T, F + 'NormalGL.jpg', mp.outputs[0], False); nn = T.nodes.new('ShaderNodeNormalMap'); nn.inputs[0].default_value = bump; L.new(nm.outputs[0], nn.inputs[1]); L.new(nn.outputs[0], b.inputs['Normal'])
        if box: 
            for q in (im, nm): q.projection = 'BOX'; q.projection_blend = .25
        if rmap and os.path.exists(f'{R3}/tex/{F}Roughness.jpg'): ro = obraz(T, F + 'Roughness.jpg', mp.outputs[0], False); m2 = T.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY_ADD'; m2.inputs[1].default_value = .5; m2.inputs[2].default_value = r - .25; L.new(ro.outputs[0], m2.inputs[0]); L.new(m2.outputs[0], b.inputs['Roughness'])
    if szum:
        tc = T.nodes.new('ShaderNodeTexCoord'); no = T.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = szum; no.inputs['Detail'].default_value = 3; L.new(tc.outputs['Object'], no.inputs[0]); bu = T.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = bump; bu.inputs['Distance'].default_value = .004; L.new(no.outputs[0], bu.inputs['Height'])
        if b.inputs['Normal'].is_linked: L.new(b.inputs['Normal'].links[0].from_socket, bu.inputs['Normal'])
        L.new(bu.outputs[0], b.inputs['Normal'])
    L.new(c, b.inputs['Base Color']); return M
def swiec(n, c, m): M, T, b = wezly(n); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = m; return M
def szklo():
    M = bpy.data.materials.new('szklo'); M.use_nodes = True; T = M.node_tree; T.nodes.clear(); o = T.nodes.new('ShaderNodeOutputMaterial'); t = T.nodes.new('ShaderNodeBsdfTransparent'); g = T.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .02; lw = T.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; pw = T.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 5; T.links.new(lw.outputs[1], pw.inputs[0]); f = T.nodes.new('ShaderNodeMath'); f.operation = 'MULTIPLY_ADD'; f.inputs[1].default_value = .6; f.inputs[2].default_value = .035; T.links.new(pw.outputs[0], f.inputs[0]); x = T.nodes.new('ShaderNodeMixShader'); T.links.new(f.outputs[0], x.inputs[0]); T.links.new(t.outputs[0], x.inputs[1]); T.links.new(g.outputs[0], x.inputs[2]); T.links.new(x.outputs[0], o.inputs[0]); return M
MA = dict(
    tynk=mat('tynk', 'Plaster001', 2.4, r=.85, bump=.12, sat=0, kontr=.35), dabp=mat('dabp', 'WoodFloor051', 2.6, r=.42, bump=.35, sat=1, rot=math.pi / 2), plyt=mat('plyt', 'Concrete034', 1.7, r=.35, bump=.15, sat=0, kontr=.5), bet=mat('bet', 'Concrete034', 3., r=.6, bump=.3, sat=0), plsc=mat('plsc', 'Marble012', 1.6, r=.25, bump=.05, sat=.15, kontr=.55),
    elew=mat('elew', r=.9), lak=mat('lak', r=.38), drew=mat('drew', 'Wood049', 1.0, r=.45, bump=.22, sat=.8, kontr=.6), kam=mat('kam', 'Marble012', 1.3, r=.18, bump=.04, sat=.15, kontr=.45), plk=mat('plk', 'Marble012', 1.3, r=.2, bump=.04, sat=.15, kontr=.8), metal=mat('metal', r=.28, met=1.), uchw=mat('uchw', r=.35, met=1.), czar=mat('czar', r=.12), cer=mat('cer', r=.16), mat=mat('mat', r=.75), guma=mat('guma', r=.8),
    tkan=mat('tkan', 'Fabric061', .28, r=.9, bump=.6, sat=0, kontr=.35, box=True, szum=9, Sheen_Weight=.25), boucle=mat('boucle', 'Fabric061', .22, r=.95, bump=.9, sat=0, kontr=.45, box=True, szum=120, Sheen_Weight=.35), len=mat('len', 'Fabric030', .35, r=.9, bump=.5, sat=0, kontr=.4, box=True, Sheen_Weight=.2), dyw=mat('dyw', 'Carpet013', .55, r=.95, bump=1., sat=0, kontr=.45, box=True, szum=60),
    lisc=mat('lisc', r=.45), woda=mat('woda', r=.05), lus=mat('lus', kol=(.9, .92, .92), r=.02, met=1.), szk=szklo(), szyba=None, ekr=mat('ekr', r=.08), zar=swiec('zar', (1, .74, .45), 9), zar2=swiec('zar2', (1, .72, .42), 14), led=swiec('led', (1, .70, .40), 16), ciem=mat('ciem', kol=(.012, .011, .010), r=.7),
    czapa=mat('czapa', kol=(.035, .034, .033), r=.7), skora=mat('skora', 'Leather026', .5, r=.45, bump=.5, sat=0, kontr=.3, box=True), trawa=mat('trawa', 'Grass004', 1.6, kol=(.075, .11, .03), r=.95, bump=.8, kontr=.8, box=True))
MA['szyba'] = MA['szk']; MA['zasl'] = MA['len']
_t = MA['zasl'].copy(); MA['zasl'] = _t; _b = _t.node_tree.nodes['Principled BSDF']; _b.inputs['Transmission Weight'].default_value = .0
DAB, ORZ, BIEL, KREM, GREJ, TAUP, OLIW, RUDY, CZ, MOS = (.41, .295, .19), (.185, .112, .066), (.83, .80, .75), (.74, .67, .57), (.56, .49, .40), (.30, .245, .195), (.17, .165, .115), (.42, .19, .09), (.018, .017, .016), (.62, .43, .20)
lin = lambda c: tuple(v ** 2.2 for v in c)
PAL = {(.70, .53, .36): DAB, (.42, .28, .18): ORZ, (.93, .92, .89): (.82, .79, .74), (.86, .81, .72): KREM, (.20, .33, .27): OLIW, (.58, .65, .56): (.36, .33, .25), (.33, .47, .60): (.19, .25, .30), (.83, .62, .58): (.55, .33, .26), (.86, .74, .70): (.66, .52, .44), (.36, .45, .38): GREJ, (.62, .67, .60): (.52, .44, .35), (.55, .63, .68): (.42, .45, .45), (.80, .75, .66): GREJ, (.36, .44, .39): GREJ, (.74, .60, .44): (.50, .355, .235), (.70, .69, .66): (.52, .475, .42), (.86, .83, .77): (.76, .71, .64), (.80, .78, .74): (.80, .76, .70)}
CIEMNE = False
def kol(c, k):
    c = tuple(round(v, 2) for v in c)
    if CIEMNE and k == 'drew' and c == (.70, .53, .36): return ORZ
    if k == 'plk': return (.80, .76, .70)
    if k == 'lak' and c == (.20, .33, .27): return ORZ
    if k == 'lak' and c == (.86, .81, .72): return (.60, .52, .43)
    return PAL.get(c) or lin(c)
# ---------- siatki ----------
def ob(n, me, m=None, M=None, gl=True):
    if m: me.materials.append(MA[m] if isinstance(m, str) else m)
    if gl and me.polygons: me.shade_smooth()
    o = bpy.data.objects.new(n, me); COL.objects.link(o)
    if M is not None: o.matrix_world = M
    return o
def farba(me, c): a = me.color_attributes.new('kol', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.tile((*c, 1), len(me.vertices)).astype(np.float32))
def zjs(n, g, k, M=None, bez=None):
    if not len(g['i']): return None
    p = np.array(g['p'], np.float32).reshape(-1, 3); p = np.stack([p[:, 0], p[:, 2], p[:, 1]], 1); i = np.array(g['i']).reshape(-1, 3); c = np.array(g['c']).reshape(-1, 3); nn = np.array(g['n']).reshape(-1, 3); nn = np.stack([nn[:, 0], nn[:, 2], nn[:, 1]], 1)
    if M is None: p[:, 1] *= -1; nn[:, 1] *= -1
    else: m_ = np.array(M); p = p @ m_[:3, :3].T + m_[:3, 3]; nn = nn @ m_[:3, :3].T; M = None  # od razu w ukladzie swiata: odbicie psuje normalne
    me = bpy.data.meshes.new(n); me.from_pydata(p.tolist(), [], i.tolist()); a = me.color_attributes.new('kol', 'FLOAT_COLOR', 'POINT'); cc = {}; q = np.array([cc.setdefault(tuple(v), (*kol(v, k), 1)) for v in c.tolist()], np.float32); a.data.foreach_set('color', q.ravel())
    uv = me.uv_layers.new(name='u'); u = np.array(g['u'], np.float32).reshape(-1, 2); uv.data.foreach_set('uv', u[i.ravel()].ravel()); me.shade_smooth(); me.normals_split_custom_set_from_vertices(nn.tolist()); return ob(n, me, k if k in MA else 'mat', M, False)
def macierz(m): c, s = {'F': (1, 0), 'T': (-1, 0), 'P': (0, -1), 'L': (0, 1)}[m['z']]; return Matrix(((c, -s, 0, m['x']), (-s, -c, 0, -m['y']), (0, 0, 1, 0), (0, 0, 0, 1)))
class B:  # budowniczy w ukladzie mebla: x wzdluz sciany, y w glab pokoju, z w gore
    def __init__(s, M): s.M = M
    def poly(s, V, F, m, c=None, uv=None, n='m', gl=True):
        me = bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in V], [], F); farba(me, c or (.8, .8, .8))
        if uv is None:
            V = np.array(V, float); d = V.max(0) - V.min(0); a = int(np.argmax(d)); o = [i for i in range(3) if i != a]; uv = np.stack([V[:, a], V[:, o[0]] + V[:, o[1]]], 1) + V.min(0)[a] * 3.7 + V.min(0)[o[0]] * 1.3
        l = me.uv_layers.new(name='u'); ix = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', ix); l.data.foreach_set('uv', np.asarray(uv, np.float32)[ix].ravel()); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return ob(n, me, m, s.M, gl)
    def pud(s, m, c, x0, y0, z0, x1, y1, z1, r=.004, wyp=0, bok=None, szum=0, g=.12, z=0):
        """zaokraglona kostka; wyp = wypuklosc gory i dolu, bok = wypuklosc bokow, szum = drobne nierownosci"""
        H = np.array([x1 - x0, y1 - y0, z1 - z0]) / 2; C = np.array([x1 + x0, y1 + y0, z1 + z0]) / 2; r = min(r, *(H * .999)); bok = wyp * .35 if bok is None else bok; soft = wyp or szum; na = 5 if r > .02 else 3 if r > .006 else 2
        def lin_(h): L = [-h + r - r * math.cos(math.pi / 2 * k / na) if 0 else -h + r * (1 - math.cos(math.pi / 2 * k / na)) for k in range(na)]; w = 2 * (h - r); n = max(1, math.ceil(w / (g if soft else 9))); return np.array(L + [-h + r + w * k / n for k in range(n + 1)] + [-a for a in L[::-1]])
        A = [lin_(h) for h in H]; V = []; F = []; ix = {}
        for ax in range(3):
            a, b = [i for i in range(3) if i != ax]
            for sg in (-1, 1):
                id_ = np.empty((len(A[a]), len(A[b])), int)
                for i, u in enumerate(A[a]):
                    for j, v in enumerate(A[b]):
                        k = [0, 0, 0]; k[a] = i; k[b] = j; k[ax] = 0 if sg < 0 else len(A[ax]) - 1; k = tuple(k)
                        if k not in ix: p = np.zeros(3); p[a] = u; p[b] = v; p[ax] = sg * H[ax]; ix[k] = len(V); V.append(p)
                        id_[i, j] = ix[k]
                for i in range(len(A[a]) - 1):
                    for j in range(len(A[b]) - 1): F.append((id_[i, j], id_[i + 1, j], id_[i + 1, j + 1], id_[i, j + 1]))
        V = np.array(V); q = np.clip(V, -(H - r), H - r); d = V - q; n = np.linalg.norm(d, axis=1, keepdims=True); V = q + d / np.maximum(n, 1e-9) * r; t = V / H
        if wyp: V[:, 2] += np.sign(t[:, 2]) * np.abs(t[:, 2]) ** 2 * wyp * (1 - t[:, 0] ** 4) * (1 - t[:, 1] ** 4); V[:, 0] += t[:, 0] * bok * (1 - t[:, 1] ** 2) * (1 - t[:, 2] ** 2); V[:, 1] += t[:, 1] * bok * (1 - t[:, 0] ** 2) * (1 - t[:, 2] ** 2)
        V = V + C
        if szum: V = np.array([Vector(v) + noise.noise_vector(Vector(v) * 4.5 + Vector((z, z * 2, 1))) * szum for v in V])
        return s.poly(V, F, m, c)
    def tok(s, m, c, x, y, pr, n=40, sx=1, sy=1):
        V = [(x + r * sx * math.cos(2 * math.pi * i / n), y + r * sy * math.sin(2 * math.pi * i / n), z) for r, z in pr for i in range(n)]; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(pr) - 1) for i in range(n)]; o = s.poly(V, F, m, c); o.data.set_sharp_from_angle(angle=.7); return o
    def pret(s, m, c, a, b, r0, r1=None, n=14):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); r1 = r0 if r1 is None else r1; V = [p + (u * math.cos(2 * math.pi * i / n) + w * math.sin(2 * math.pi * i / n)) * r for p, r in ((a, r0), (b, r1)) for i in range(n)]; o = s.poly(V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n)), tuple(range(n, 2 * n))], m, c); o.data.set_sharp_from_angle(angle=.7); return o
    def poduszka(s, m, c, P, w, h, T, rot=(0, 0, 0), z=1):
        n = 18; V = []; F = []
        for sg in (1, -1):
            for i in range(n + 1):
                for j in range(n + 1):
                    u = math.sin((i / n - .5) * math.pi); v = math.sin((j / n - .5) * math.pi); t = T / 2 * max(0, (1 - u ** 4) * (1 - v ** 4)) ** .72; p = Vector((w / 2 * u * (1 - .07 * (1 - v * v)), sg * t, h / 2 * v * (1 - .07 * (1 - u * u)))); f = noise.noise(p * 9 + Vector((z * 3.1, sg, z))) * .012 * min(1, t / T * 3); V.append(p + Vector((0, sg * f, 0)))
        N = (n + 1) ** 2; F = [(b + i * (n + 1) + j, b + i * (n + 1) + j + 1, b + (i + 1) * (n + 1) + j + 1, b + (i + 1) * (n + 1) + j) for b in (0, N) for i in range(n) for j in range(n)]; E = Euler(rot).to_matrix(); V = [E @ p + Vector(P) for p in V]; me = bpy.data.meshes.new('pod'); me.from_pydata([tuple(p) for p in V], [], F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0006); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); farba(me, c); return ob('pod', me, m, s.M)
def tkanina(klucz, w, d, P, kol_, dx=.035, klatki=60, szt=6, obrot=0):
    """symulacja opadania tkaniny na kostki kol_ = [(x0,y0,z0,x1,y1,z1)]; wynik w pamieci podrecznej"""
    f = f'{R3}/mod/tk_{klucz}.npz'
    if not os.path.exists(f):
        fr = S.frame_current; os_ = []
        for q in kol_: bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = (q[3] - q[0], q[4] - q[1], q[5] - q[2]); o.location = ((q[0] + q[3]) / 2, (q[1] + q[4]) / 2, (q[2] + q[5]) / 2); bpy.ops.object.transform_apply(scale=True); b = o.modifiers.new('b', 'BEVEL'); b.width = .05; b.segments = 4; bpy.ops.object.modifier_apply(modifier='b'); o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = .012; o.collision.cloth_friction = 25; os_.append(o)
        nx, ny = round(w / dx), round(d / dx); V = [Matrix.Rotation(obrot, 3, 'Z') @ Vector(((i / nx - .5) * w, (j / ny - .5) * d, noise.noise(Vector((i, j, 0)) * .13) * .03)) + Vector(P) for i in range(nx + 1) for j in range(ny + 1)]; F = [(i * (ny + 1) + j, i * (ny + 1) + j + 1, (i + 1) * (ny + 1) + j + 1, (i + 1) * (ny + 1) + j) for i in range(nx) for j in range(ny)]; me = bpy.data.meshes.new('t'); me.from_pydata(V, [], F); o = bpy.data.objects.new('t', me); COL.objects.link(o); c = o.modifiers.new('cl', 'CLOTH'); c.settings.quality = 7; c.settings.mass = .35; c.settings.tension_stiffness = 18; c.settings.compression_stiffness = 12; c.settings.bending_stiffness = szt; c.settings.air_damping = 2; c.collision_settings.distance_min = .012; c.collision_settings.use_self_collision = True; c.collision_settings.self_distance_min = .012; c.point_cache.frame_end = klatki + 2
        for k in range(1, klatki + 1): S.frame_set(k)
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); np.savez(f, v=np.array([v.co for v in e.vertices]), f=np.array(F)); S.frame_set(fr)
        for q in os_ + [o]: bpy.data.objects.remove(q)
    z = np.load(f); return z['v'], [tuple(map(int, q)) for q in z['f']]
def gruba(o, g, sub=1):
    q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = g; q.offset = 1; q.use_rim = True; u = o.modifiers.new('u', 'SUBSURF'); u.levels = u.render_levels = sub; return o
# ---------- modele z biblioteki Poly Haven ----------
BIB = {}
def model(n, M, P, sk=1., rot=0, filtr=None, c=None):
    if n not in BIB:
        with bpy.data.libraries.load(f'{R3}/mod/{n}/{n}.blend') as (a, b): b.objects = a.objects
        L = [o for o in b.objects if o and o.type == 'MESH' and 'stash' not in o.name and (not filtr or filtr in o.name)]; bpy.context.view_layer.update(); W = [Vector(v) for o in L for v in ((o.matrix_world @ Vector(q)) for q in o.bound_box)]; lo = Vector(map(min, *W)); hi = Vector(map(max, *W)); BIB[n] = (L, Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)))
        for m in {m for o in L for m in o.data.materials if m}: 
            if c and m.node_tree: h = m.node_tree.nodes.get('Principled BSDF')
    L, sr = BIB[n]; T = M @ Matrix.Translation(P) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Scale(sk, 4) @ Matrix.Translation(-sr)
    for o in L: q = bpy.data.objects.new(n, o.data); COL.objects.link(q); q.matrix_world = T @ o.matrix_world
def lampa(P, e, r=.06, c=(1, .78, .55)): l = bpy.data.lights.new('l', 'POINT'); l.energy = e; l.shadow_soft_size = r; l.color = c; o = bpy.data.objects.new('l', l); COL.objects.link(o); o.location = P; return o
def pole(P, cel, e, sx, sy, c=(1, .8, .6)): l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.energy = e; l.color = c; o = bpy.data.objects.new('a', l); COL.objects.link(o); o.location = P; o.rotation_euler = (Vector(cel) - Vector(P)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = o.visible_glossy = False; return o
# ---------- meble ----------
def lamele(b, x0, x1, z0, z1, y=0, w=.030, sz=.014, gl=.022, c=ORZ):
    b.pud('ciem', None, x0, y, z0, x1, y + .008, z1, .001); n = int((x1 - x0) / (w + sz)); p = (x1 - x0) / n
    for i in range(n): b.pud('drew', tuple(v * (.88 + .24 * random.random()) for v in c), x0 + i * p + sz / 2, y + .006, z0, x0 + i * p + sz / 2 + w, y + .008 + gl, z1, .003)
def naroznik(b, m):
    w = m['o'].get('w', 2.6); l, p = -w / 2, w / 2; c = (.70, .635, .545); q = 'boucle'
    for x, y in ((l + .15, .15), (p - .15, .15), (l + .15, .82), (p - .15, 1.52), (p - .78, 1.52)): b.pret('mat', CZ, (x, y, 0), (x, y, .08), .022)
    b.pud(q, c, l, .03, .07, p, .95, .30, .09, .012, .012, .006); b.pud(q, c, p - .95, .60, .07, p, 1.68, .30, .09, .012, .012, .006)
    n = 2 if w > 2.2 else 1; sw = (w - .24 - .95) / n
    for i in range(n): b.pud(q, c, l + .23 + i * sw, .24, .29, l + .23 + (i + 1) * sw - .008, .99, .46, .075, .022, .012, .008, .09, i)
    b.pud(q, c, p - .95, .24, .29, p, 1.70, .46, .08, .024, .012, .008, .09, 5)
    b.pud(q, c, l, .02, .12, p, .27, .72, .11, .015, .02, .008, .1, 2); b.pud(q, c, l, .02, .12, l + .25, .97, .60, .11, .015, .02, .008, .1, 3)
    for i in range(n): b.poduszka(q, c, (l + .23 + (i + .5) * sw, .345, .66), sw * .97, .44, .24, (.20, 0, 0), i + 2)
    b.poduszka(q, c, (p - .47, .345, .66), .90, .44, .24, (.20, 0, 0), 7)
    b.poduszka('tkan', OLIW, (l + .50, .47, .67), .46, .46, .17, (.34, .06, .10), 11); b.poduszka('len', RUDY, (p - .30, .48, .65), .44, .42, .16, (.36, -.08, -.12), 12); b.poduszka('len', (.80, .75, .67), (p - .66, .53, .62), .52, .32, .15, (.42, .05, .06), 13)
    V, F = tkanina('narzuta', .62, 1.35, (0, 0, .75), [(-.475, -.85, .0, .475, .62, .486)], .03, 50, 1.5, .12); o = b.poly([(v[0] + p - .475, v[1] + 1.08, v[2]) for v in V], F, 'len', TAUP); gruba(o, .008)
def fotel(b, m): model('modern_arm_chair_01', b.M, (0, .48, 0), .88, math.pi)
def stolik(b, m):
    b.tok('drew', ORZ, -.14, .28, [(0, .30), (.40, .30), (.425, .315), (.43, .335), (.42, .35), (0, .35)], 64); b.tok('drew', ORZ, -.14, .28, [(.20, 0), (.22, .02), (.20, .30)], 48); b.tok('kam', (.80, .76, .70), .40, .45, [(0, .40), (.255, .40), (.27, .412), (.265, .43), (0, .43)], 64); b.tok('kam', (.80, .76, .70), .40, .45, [(.13, 0), (.10, .20), (.13, .40)], 48)
    b.pud('mat', (.62, .55, .46), -.36, .14, .351, -.12, .32, .372, .003); b.pud('mat', RUDY, -.34, .15, .372, -.13, .31, .390, .003); model('ceramic_vase_01', b.M, (-.02, .38, .35), .62); model('wooden_bowl_01', b.M, (.42, .46, .43), .62)
def tv(b, m):
    w = m['o'].get('w', 1.9); s = m.get('sc'); L, P = -1.55, 1.55
    if s: k = {'F': 1, 'T': -1, 'P': -1, 'L': 1}[m['z']]; sr = m['y'] if m['z'] in 'PL' else m['x']; q = sorted(((s[0] - sr) * k, (s[1] - sr) * k)); L, P = max(L, q[0] + .01), min(P, q[1] - .01)
    if P - L < 1.2: L, P = -w / 2, w / 2
    for o in (s[2] if s else []): q = sorted(((o[0] - sr) * k, (o[1] - sr) * k)); (L, P) = (max(L, q[1] + .05), P) if q[1] < 0 else (L, min(P, q[0] - .05)) if q[0] > 0 else (L, P)
    lamele(b, L, P, 0, CIECIE if GORA else 2.60); y = .032; w = min(w, P - L - .1); x = (L + P) / 2 if abs((L + P) / 2) > .3 else 0
    b.pud('drew', ORZ, x - w / 2, y, .24, x + w / 2, .44, .50, .012); n = 4
    for i in range(n): b.pud('lak', (.60, .52, .43), x - w / 2 + .014 + i * (w - .028) / n + .002, .435, .254, x - w / 2 + .014 + (i + 1) * (w - .028) / n - .002, .452, .486, .004)
    b.pud('led', None, x - w / 2 + .1, .10, .232, x + w / 2 - .1, .115, .238, .001); b.pud('czar', CZ, x - .73, y + .03, .84, x + .73, y + .058, 1.67, .006); b.pud('ekr', (.010, .012, .014), x - .722, y + .056, .848, x + .722, y + .060, 1.662, .001)
    model('ceramic_vase_04', b.M, (x + w / 2 - .22, .24, .50), .8); model('ceramic_vase_02', b.M, (x + w / 2 - .44, .22, .50), .55); b.pud('mat', (.62, .55, .46), x - w / 2 + .10, .14, .50, x - w / 2 + .34, .32, .525, .003); b.pud('mat', OLIW, x - w / 2 + .12, .15, .525, x - w / 2 + .33, .31, .548, .003); b.pud('mat', CZ, x - .42, .22, .50, x + .42, .31, .56, .012)
def krzeslo(b, x, y, kat, c, z0=.45, noga=ORZ):
    b2 = B(b.M @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(kat, 4, 'Z'))
    for sx in (-1, 1):
        for sy in (-1, 1): b2.pret('drew', noga, (sx * .21, sy * .20, 0), (sx * .165, sy * .155, z0 - .04), .011, .018)
    b2.pud('boucle', c, -.245, -.225, z0 - .06, .245, .245, z0 + .035, .045, .012, .008, 0, .08); V = []; F = []; n, mm = 26, 7; h0, h1 = z0 - .02, z0 + .37  # obrotowe oparcie-muszla
    for s_ in (0, 1):
        for i in range(n + 1):
            t = -1 + 2 * i / n; a = t * 1.75; sz = 1 - abs(t) ** 3 * .42
            for j in range(mm + 1): e = j / mm; r = .268 + .035 * e + (.045 if s_ else 0) * math.sin(math.pi * min(1, .12 + e * .85)) ** .5; V.append((r * math.sin(a) * .98, -r * math.cos(a) * .92 + .02, h0 + (h1 - h0) * e * sz))
    N = (n + 1) * (mm + 1)
    for s_ in (0, 1): F += [(s_ * N + i * (mm + 1) + j, s_ * N + (i + 1) * (mm + 1) + j, s_ * N + (i + 1) * (mm + 1) + j + 1, s_ * N + i * (mm + 1) + j + 1) for i in range(n) for j in range(mm)]
    for i in range(n): F += [(i * (mm + 1) + e, (i + 1) * (mm + 1) + e, N + (i + 1) * (mm + 1) + e, N + i * (mm + 1) + e) for e in (0, mm)]
    F += [(i * (mm + 1) + j, i * (mm + 1) + j + 1, N + i * (mm + 1) + j + 1, N + i * (mm + 1) + j) for i in (0, n) for j in range(mm)]; o = b2.poly(V, F, 'boucle', c); u = o.modifiers.new('u', 'SUBSURF'); u.levels = u.render_levels = 1
def stol(b, m):
    w, n = m['o']['w'], m['o']['n']; b.pud('drew', ORZ, -w / 2, 0, .715, w / 2, .95, .755, .012)
    for s in (-1, 1): b.pud('drew', ORZ, s * (w / 2 - .30) - .035, .18, 0, s * (w / 2 - .30) + .035, .77, .72, .012)
    b.pud('drew', ORZ, -w / 2 + .3, .45, .60, w / 2 - .3, .50, .70, .008); k = n // 2
    for i in range(k): x = (i - (k - 1) / 2) * min(.64, (w - .1) / k); krzeslo(b, x, -.20, 0, (.70, .635, .545)); krzeslo(b, x, 1.15, math.pi, (.70, .635, .545))
    model('potted_plant_04', b.M, (0, .475, .755), 1.5); model('wooden_bowl_01', b.M, (w * .30, .475, .755), .95)
    for s in (-1, 1): b.tok('cer', (.80, .77, .71), -w * .30, .475 + s * .26, [(0, .757), (.09, .757), (.13, .768), (.132, .772), (.09, .764), (0, .763)], 40)
def lozko(b, m):
    s = m.get('sc'); L, P = -1.35, 1.35
    if s: k = {'F': 1, 'T': -1, 'P': -1, 'L': 1}[m['z']]; sr = m['y'] if m['z'] in 'PL' else m['x']; q = sorted(((s[0] - sr) * k, (s[1] - sr) * k)); L, P = q[0] + .005, q[1] - .005
    if not (s and any(o[2] < 1.2 for o in s[2])): lamele(b, L, P, .08, 1.16); b.pud('drew', ORZ, L, 0, 1.16, P, .045, 1.18, .003); b.pud('led', None, L + .02, .006, 1.182, P - .02, .016, 1.188, .001)
    c = (.44, .375, .30); y0 = .035; n = 8
    for i in range(n): b.pud('tkan', c, -.90 + i * 1.8 / n, y0, .10, -.90 + (i + 1) * 1.8 / n - .002, y0 + .10, 1.02, .042, .006, .006, 0, .1)
    b.pud('tkan', c, -.89, y0 + .08, .08, .89, 2.14, .31, .05, .006, .004); b.pud('ciem', None, -.80, .2, 0, .80, 2.0, .09, .01); b.pud('len', (.80, .77, .72), -.80, y0 + .12, .28, .80, 2.07, .51, .06, .01)
    V, F = tkanina('koldra', 2.02, 1.72, (0, 1.37, .72), [(-.80, .12, .0, .80, 2.07, .51), (-.89, .08, 0, .89, 2.14, .30)], .036, 70, 9); o = b.poly([(x, y, z + .012 + .022 * (noise.noise(Vector((x * 5, y * 5, 3))) + .4 * noise.noise(Vector((x * 13, y * 13, 1))))) for x, y, z in V], F, 'len', (.80, .765, .70)); gruba(o, .035)
    V, F = tkanina('pled', 2.0, .62, (0, 1.68, .78), [(-.835, .10, .0, .835, 2.10, .575)], .033, 60, 2, .05); o = b.poly(V, F, 'boucle', TAUP); gruba(o, .010)
    for s_ in (-1, 1): b.poduszka('len', (.80, .765, .70), (s_ * .41, .27, .76), .74, .50, .20, (.30, 0, s_ * .03), 3 + s_); b.poduszka('tkan', (.52, .45, .37), (s_ * .38, .43, .72), .60, .44, .18, (.42, 0, -s_ * .05), 6 + s_)
    b.poduszka('len', RUDY, (0, .60, .67), .56, .30, .15, (.55, 0, .03), 9)
def jedyn(b, m):
    c = kol(m['o'].get('c', [.33, .47, .60]), 'tkan')
    for i in range(4): b.pud('tkan', GREJ, -.51 + i * .255, .015, .10, -.51 + (i + 1) * .255 - .002, .10, .92, .038, .005, .005, 0, .1)
    b.pud('tkan', GREJ, -.50, .08, .08, .50, 2.07, .30, .045, .005); b.pud('len', (.80, .77, .72), -.45, .11, .28, .45, 2.03, .47, .05, .01)
    V, F = tkanina('koldra1', 1.30, 1.62, (0, 1.34, .66), [(-.45, .11, .0, .45, 2.03, .47), (-.50, .08, 0, .50, 2.07, .29)], .036, 60, 9); o = b.poly([(x, y, z + .010 + .02 * noise.noise(Vector((x * 5, y * 5, 8)))) for x, y, z in V], F, 'len', c); gruba(o, .03); b.poduszka('len', (.80, .765, .70), (0, .26, .68), .66, .44, .18, (.35, 0, .02), 4); b.poduszka('tkan', MOS, (.08, .42, .64), .40, .36, .15, (.5, 0, .1), 5)
def nocny(b, m):
    b.pud('drew', ORZ, -.24, .04, .16, .24, .42, .44, .012); [b.pud('drew', ORZ, -.228, .418, .172 + j * .132, .228, .432, .172 + (j + 1) * .132 - .004, .003) for j in (0, 1)]; b.pud('ciem', None, -.20, .06, 0, .20, .38, .17, .005)
    b.tok('cer', (.70, .62, .52), 0, .21, [(0, .44), (.055, .44), (.06, .46), (.03, .50), (.0, .50)], 32); b.tok('zar', None, 0, .21, [(0, .50)] + [(.095 * math.sin(a / 14 * math.pi), .595 - .095 * math.cos(a / 14 * math.pi)) for a in range(1, 14)] + [(0, .69)], 36)
    if not GORA: lampa(b.M @ Vector((0, .21, .595)), 9, .09)
def dywan(b, m):
    w, d = m['o']['w'], m['o']['d']; c = kol(m['o'].get('c', [.86, .81, .72]), 'dyw'); c = (.62, .555, .465) if m['p'] is not None and D['pok'][m['p']]['z'] == 'd' or D['pok'][m['p']]['rola'] == 'r' else c; b.pud('dyw', c, -w / 2, 0, .001, w / 2, d, .020, .009, 0, 0, .004, .06)
def roslina(b, m):
    model('potted_plant_02', b.M, (0, .38, .10), 1.5, .6, 'leaves'); b.tok('cer', (.42, .37, .31), 0, .38, [(0, 0), (.15, 0), (.20, .10), (.225, .28), (.215, .42), (.20, .425), (.195, .38), (0, .38)], 56); b.tok('ciem', None, 0, .38, [(.196, .385), (0, .39)], 40)
def obraz_(b, m):
    w, h = m['o'].get('w', .7), m['o'].get('h', .9); z = 1.55 - h / 2 if h > .7 else 1.38; i = m['o'].get('i', 0); T = ORZ if i % 2 else CZ; zz = lambda q: z + q
    b.pud('drew' if i % 2 else 'lak', T, -w / 2, .002, z, w / 2, .030, z + h, .003); b.pud('mat', (.80, .77, .71), -w / 2 + .018, .02, z + .018, w / 2 - .018, .0315, z + h - .018, .001)
    def kolo(c, cx, cz, r, a0=0, a1=2 * math.pi, r0=0, y=.033):
        n = 48; V = [(cx + q * math.cos(a0 + (a1 - a0) * k / n), y, zz(cz) + q * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1) for q in (r0, r)]; b.poly(V, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n)], 'mat', c)
    q = min(w, h); K_ = [RUDY, OLIW, TAUP, MOS, (.52, .44, .35)]; a, c, d = (K_[(i + j) % 5] for j in (0, 1, 2)); pi = math.pi
    if i % 3 == 0: kolo(a, -q * .06, h * .62, q * .17); [kolo(c if j % 2 else d, 0, h * .20, q * (.30 - j * .07), 0, pi, q * (.25 - j * .07), .0332 + j * .0002) for j in range(4)]
    elif i % 3 == 1: kolo(d, -q * .10, h * .40, q * .24, -pi / 2, pi / 2); kolo(a, q * .02, h * .60, q * .17, pi / 2, 3 * pi / 2, 0, .0334); kolo(c, q * .17, h * .72, q * .06, y=.0336)
    else: [kolo((a, c, d)[j], 0, h * .5, q * (.31 - .08 * j), pi * (.5 * j), pi * (.5 * j + 1.45), q * (.255 - .08 * j), .0332) for j in range(3)]
def szafa(b, m):
    w = m['o']['w']; h = m['o'].get('h', 2.2); h = 2.45 if h > 2.1 else h; c = (.60, .52, .43); b.pud('ciem', None, -w / 2 + .01, .01, 0, w / 2 - .01, .54, .07); b.pud('drew', ORZ, -w / 2, .005, .07, w / 2, .575, h, .004); n = max(1, round(w / .5))
    for i in range(n):
        x0, x1 = -w / 2 + i * w / n + .002, -w / 2 + (i + 1) * w / n - .002
        if D['pok'][m['p']]['rola'] == 'r': k = max(1, round((x1 - x0) / .045)); [b.pud('drew', tuple(v * (.92 + .16 * random.random()) for v in ORZ), x0 + j * (x1 - x0) / k, .575, .075, x0 + (j + 1) * (x1 - x0) / k - .008, .597, h - .004, .006) for j in range(k)]
        else: b.pud('lak', c, x0, .576, .075, x1, .596, h - .004, .003)
        x = x1 - .04 if i % 2 == 0 else x0 + .04; b.pud('metal', (.35, .24, .12), x - .006, .596, 1.0, x + .006, .618, 1.45, .004)
def wyspa(b, m):
    zjs('wyspa', m['g'].get('lak', {'p': [], 'i': [], 'c': [], 'n': [], 'u': []}), 'lak', b.M) if m['g'].get('lak') else None
    for k, g in m['g'].items():
        if k != 'lak': zjs('wyspa_' + k, g, k, b.M)
def wanna(b, m):
    w = m['o'].get('w', 1.7); n = 56; V = []; F = []; e = lambda a, rx, ry: (rx * math.copysign(abs(math.cos(a)) ** .62, math.cos(a)), .385 + ry * math.copysign(abs(math.sin(a)) ** .62, math.sin(a))); pr = [(.44, .30, 0), (.47, .345, .2), (.495, .365, .55), (.498, .372, .575), (.490, .365, .585), (.475, .345, .575), (.455, .325, .45), (.42, .27, .16), (.30, .15, .12), (.001, .001, .12)]
    for a, r, z in pr: V += [(*e(2 * math.pi * i / n, a * w, r), z) for i in range(n)]
    b.poly(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(pr) - 1) for i in range(n)], 'cer', (.86, .85, .82))
    x = -w / 2 + .3; b.pret('metal', (.35, .24, .12), (x, .0, .82), (x, .17, .82), .012); b.pret('metal', (.35, .24, .12), (x, .17, .82), (x, .17, .76), .011)
def auto(b, m):
    with bpy.data.libraries.load(f'{R3}/mod/auto.blend') as (a, q): q.objects = a.objects
    L = [o for o in q.objects if o and o.name.split('.')[0] in ('auto', 'auto_s') or (o and o.name.startswith('auto_'))]
    for o in L: COL.objects.link(o)
    e = next(o for o in L if o.name.split('.')[0] == 'auto'); e.matrix_world = b.M @ Matrix.Translation((0, 2.35, 0)) @ Matrix.Rotation(math.pi, 4, 'Z')
WL = dict(naroznik=naroznik, fotel=fotel, stolik=stolik, tv=tv, stol=stol, lozko=lozko, jedyn=jedyn, nocny=nocny, dywan=dywan, roslina=roslina, szafa=szafa, obraz=obraz_, wanna=wanna, auto=auto)
# ---------- skladanie ----------
for k, g in D['skorupa'].items():
    if GORA and k in ('szyba',): continue
    if k == 'tynk': # sufit osobno
        z = np.array(g['p']).reshape(-1, 3)[:, 1]; i = np.array(g['i']).reshape(-1, 3); nn = np.array(g['n']).reshape(-1, 3)[:, 1]; suf = (z[i[:, 0]] > D['hs'] - .01) & (nn[i[:, 0]] < -.9)
        if GORA: g = {**g, 'i': i[~suf].ravel().tolist()}
    zjs('sk_' + k, g, k)
if GORA:
    for o in list(COL.objects): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, CIECIE), plane_no=(0, 0, 1), clear_outer=True); bm.to_mesh(o.data); bm.free()
    xs, ys = D['xs'], D['ys']; V = []; F = []
    for i, j in D['czapy']: n = len(V); V += [(xs[i], -ys[j], CIECIE), (xs[i + 1], -ys[j], CIECIE), (xs[i + 1], -ys[j + 1], CIECIE), (xs[i], -ys[j + 1], CIECIE)]; F.append((n, n + 1, n + 2, n + 3))
    me = bpy.data.meshes.new('czapy'); me.from_pydata(V, [], F); ob('czapy', me, 'czapa', None, False)
for m in D['meble']:
    b = B(macierz(m)); random.seed(int(m['x'] * 100 + m['y'] * 10))
    if m['k'] in WL: WL[m['k']](b, m)
    else:
        q = D['pok'][m['p']]; CIEMNE = q['z'] in 'dkl' or q['rola'] == 'r'
        for k, g in m['g'].items():
            if m['k'] == 'ciag' and k == 'lak': # wysoka zabudowa w orzechu
                c = np.array(g['c']).reshape(-1, 3); i = np.array(g['i']).reshape(-1, 3); w = np.abs(c[i[:, 0]] - (.20, .33, .27)).sum(1) < .02; zjs('slupki', {**g, 'i': i[w].ravel().tolist(), 'c': np.tile((.70, .53, .36), len(c)).tolist()}, 'drew', b.M); g = {**g, 'i': i[~w].ravel().tolist()}
            zjs(f"{m['k']}_{k}", g, k, b.M)
CIEMNE = False
def zaslona(z):  # geste faldy
    b = B(macierz(z)); w = z['w'] * (1.25 if not GORA else 1); n = int(w / .008); H = [.015, .5, 1., 1.5, 2., 2.53] if not GORA else [.015, .8, CIECIE]; V = []; F = []
    for i in range(n + 1):
        x = -w / 2 + w * i / n
        for h in H: a = x * 74 + .5 * noise.noise(Vector((x * 9, h * .4, 2))); V.append((x + .006 * math.sin(a * .5 + h), .10 + .032 * math.sin(a) * (1 - .15 * h / 2.5) + .01 * noise.noise(Vector((x * 6, h, 5))), h))
    q = len(H); F = [(i * q + j, i * q + j + 1, (i + 1) * q + j + 1, (i + 1) * q + j) for i in range(n) for j in range(q - 1)]; b.poly(V, F, 'zasl', (.66, .59, .50))
for z in D['zaslony']: zaslona(z)
if not GORA:
    for l in D['lampy']:
        P = Vector((l['x'], -l['y'], 0)); b = B(Matrix.Translation(P)); hs = D['hs']
        if l['t'] == 'w':
            z = hs - l['h']; b.pret('metal', CZ, (0, 0, z), (0, 0, hs), .003); b.tok('metal', CZ, 0, 0, [(0, hs - .001), (.05, hs - .001), (.05, hs - .025), (0, hs - .025)], 32)
            r = l['r'] * (1.35 if l['r'] > .15 else 1); b.tok('lak', CZ, 0, 0, [(0, z), (.02, z), (r * .75, z - .05), (r, z - .085), (r * 1.002, z - .09), (r * .985, z - .088), (r * .74, z - .056), (.02, z - .01)], 56); b.tok('zar', None, 0, 0, [(0, z - .07), (r * .88, z - .078), (r * .93, z - .084), (0, z - .092)], 48); lampa(P + Vector((0, 0, z - .16)), 22 * l['i'] * LA, .08)
        else: b.tok('lak', (.8, .78, .74), 0, 0, [(l['r'] * .7, hs - .001), (l['r'] * .7, hs - .02), (l['r'] * .62, hs - .02)], 40); b.tok('zar', None, 0, 0, [(l['r'] * .62, hs - .016), (0, hs - .016)], 40); lampa(P + Vector((0, 0, hs - .12)), 16 * l['i'] * LA, .1)
def opaska(r, t):  # obnizony pas sufitu z ukrytym swiatlem
    x0, y0, x1, y1 = r[0] + t[0], r[1] + t[1], r[2] - t[2], r[3] - t[3]; q = .38; b = B(Matrix.Diagonal((1, -1, 1, 1))); z0, z1 = 2.50, 2.555
    for a in ((x0, y0, x1, y0 + q), (x0, y1 - q, x1, y1), (x0, y0 + q, x0 + q, y1 - q), (x1 - q, y0 + q, x1, y1 - q)): b.pud('lak', (.80, .77, .72), a[0], a[1], z0, a[2], a[3], z1, .004)
    for a in ((x0 + q - .05, y0 + q - .05, x1 - q + .05, y0 + q - .035), (x0 + q - .05, y1 - q + .035, x1 - q + .05, y1 - q + .05), (x0 + q - .05, y0 + q, x0 + q - .035, y1 - q), (x1 - q + .035, y0 + q, x1 - q + .05, y1 - q)): b.pud('led', None, a[0], a[1], z1, a[2], a[3], z1 + .010, .001)
if not GORA and os.environ.get('OPASKA'):
    for q in os.environ['OPASKA'].split(';'): v = [float(a) for a in q.split(',')]; opaska(v[:4], (0, 0, 0, 0))
# ---------- swiat, swiatlo, kamera ----------
S.render.engine = 'CYCLES'; C = S.cycles; C.device = 'CPU'; C.samples = SPP; C.use_adaptive_sampling = True; C.adaptive_threshold = .02; C.use_denoising = True; C.denoiser = 'OPENIMAGEDENOISE'; C.max_bounces = 8; C.diffuse_bounces = 5; C.glossy_bounces = 4; C.transparent_max_bounces = 12; C.sample_clamp_indirect = 6; C.caustics_reflective = C.caustics_refractive = False
S.render.resolution_x, S.render.resolution_y = RX, RY; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - High Contrast' ; S.render.film_transparent = False
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; T = W.node_tree; bg = T.nodes['Background']; cam = bpy.data.cameras.new('k'); K = bpy.data.objects.new('k', cam); COL.objects.link(K); S.camera = K
XS, YS = D['xs'], D['ys']; X0, X1, Y0, Y1 = min(XS), max(XS), min(YS), max(YS); sx, sy = (X0 + X1) / 2, (Y0 + Y1) / 2; wd, gd = X1 - X0, Y1 - Y0
if GORA:
    bg.inputs[0].default_value = (1, .95, .88, 1); bg.inputs[1].default_value = .75; me = bpy.data.meshes.new('t'); me.from_pydata([(-60, -60, -.03), (80, -60, -.03), (80, 60, -.03), (-60, 60, -.03)], [], [(0, 1, 2, 3)]); ob('tlo', me, mat('tlo', kol=(.60, .56, .50), r=.95), None, False)
    s = bpy.data.lights.new('s', 'SUN'); s.energy = 2.6; s.angle = .12; s.color = (1, .90, .76); o = bpy.data.objects.new('s', s); COL.objects.link(o); o.rotation_euler = (math.radians(38), 0, math.radians(-35)); cam.lens = 85; cam.sensor_width = 36
    from bpy_extras.object_utils import world_to_camera_view as w2c
    d = Vector((0, -math.sin(math.radians(17)), math.cos(math.radians(17)))); c = Vector((sx, -sy, .4)); r = 30.
    for _ in range(12):
        K.location = c + d * r; K.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update(); Q = [w2c(S, K, Vector((x, y, z))) for x in (X0, X1) for y in (-Y0, -Y1) for z in (0, CIECIE)]; u = [q.x for q in Q]; v = [q.y for q in Q]; k = max((max(u) - min(u)) / .93, (max(v) - min(v)) / .93); up = K.matrix_world.to_3x3() @ Vector((0, 1, 0)); ri = Vector((1, 0, 0)); sz = 2 * r * math.tan(cam.angle / 2); c += ri * ((max(u) + min(u)) / 2 - .5) * sz + up * ((max(v) + min(v)) / 2 - .5) * sz * RY / RX; r *= k
else:
    tc = T.nodes.new('ShaderNodeTexCoord'); mp = T.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(float(os.environ.get('NIEBO', 0)))); e = T.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(f'{R3}/mod/suburban_garden.hdr'); T.links.new(tc.outputs['Generated'], mp.inputs[0]); T.links.new(mp.outputs[0], e.inputs[0]); T.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = float(os.environ.get('TLO', 1.5))
    for o in D['okna']: # swiatlo dnia przez okno
        n = o['out']; P = Vector((o['x'] + (n * .12 if o['os'] == 'x' else 0), -(o['y'] + (n * .12 if o['os'] == 'y' else 0)), (o['z0'] + o['z1']) / 2)); c = P - Vector((n, 0, 0) if o['os'] == 'x' else (0, -n, 0)); a = pole(P, c, 26 * (o['w'] - .14) * (o['z1'] - o['z0']), 1, 1, (1, .95, .88)); a.data.energy *= float(os.environ.get('DZIEN', .7)); a.data.size, a.data.size_y = (o['w'] - .14, o['z1'] - o['z0'])
    s = bpy.data.lights.new('s', 'SUN'); s.energy = float(os.environ.get('SLON', 2.2)); s.angle = .02; s.color = (1, .82, .60); o = bpy.data.objects.new('s', s); COL.objects.link(o); az, wy = (float(q) for q in os.environ.get('SLONCE', '235,24').split(',')); a = math.radians(az - 330 + 180 - 180); o.rotation_euler = Vector((-math.sin(math.radians(az - 330)) * -1, math.cos(math.radians(az - 330)), -math.tan(math.radians(wy)))).to_track_quat('-Z', 'Y').to_euler()
    q = [float(v) for v in widok.split(',')]; K.location = (q[0], -q[1], q[2]); K.rotation_euler = (Vector((q[3], -q[4], q[5])) - K.location).to_track_quat('-Z', 'Y').to_euler(); cam.lens = q[6]; cam.clip_start = .05
S.view_settings.exposure = float(os.environ.get('EKSP', -.1 if GORA else -.25)); S.render.image_settings.file_format = 'PNG'; S.render.filepath = os.path.abspath(PLIK); bpy.ops.render.render(write_still=True)
