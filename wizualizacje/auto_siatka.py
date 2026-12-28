import bpy,sys,numpy as np,json,base64
bpy.ops.wm.open_mainfile(filepath='/home/claude/r3d/mod/auto.blend'); from mathutils import Matrix
GR={'lakier':('lakA',(.075,.125,.175)),'szyba':('czar',(.05,.06,.07)),'czarny':('mat',(.075,.075,.08)),'swiatlo':('metal',(.86,.88,.9)),'tyl':('lak',(.55,.05,.05)),'chrom':('metal',(.82,.83,.84)),'guma':('mat',(.07,.07,.07)),'felga':('metal',(.70,.72,.74)),'led':('lak',(.97,.97,.95)),'tablica':('lak',(.92,.92,.90))}
dg=bpy.context.evaluated_depsgraph_get(); out={}; tot=0
# nadwozie dzielimy wedlug materialu, zeby upraszczanie nie poszarpalo krawedzi szyb
import bmesh
b0=bpy.data.objects['auto_bryla']; M0=list(b0.data.materials)
for k,mt in enumerate(M0):
    b=bmesh.new(); b.from_mesh(b0.data); bmesh.ops.delete(b,geom=[f for f in b.faces if f.material_index!=k],context='FACES')
    if not b.faces: b.free(); continue
    for f in b.faces: f.material_index=0
    bmesh.ops.triangulate(b,faces=b.faces); me=bpy.data.meshes.new('cz'); b.to_mesh(me); b.free(); me.materials.append(mt); me.shade_smooth(); q=bpy.data.objects.new('auto_bryla_'+mt.name[5:],me); bpy.context.scene.collection.objects.link(q); q.parent=b0.parent; q.matrix_world=b0.matrix_world.copy()
bpy.data.objects.remove(b0)
for o in [o for o in bpy.data.objects if o.name.startswith('auto') and o.type in('MESH','CURVE')]:
    n=o.name.split('.')[0][5:]
    if n in('zebro',) : 
        pass
    if o.type=='CURVE': o.data.bevel_resolution=0
    if n.startswith('bryla'): m=o.modifiers.new('d','DECIMATE'); m.ratio=.040 if 'lakier' in o.data.materials[0].name else .05
    elif n=='kolo' and len(o.data.polygons)>250: m=o.modifiers.new('d','DECIMATE'); m.ratio=.42
    elif n in('klamka','lusterko','lustro','ramie','tablica','spojler','antena'): m=o.modifiers.new('d','DECIMATE'); m.ratio=.4
    elif o.type=='CURVE' and len(o.data.splines[0].points)>12:
        c=o.data; p=[tuple(q.co) for q in c.splines[0].points]; k=max(1,len(p)//9); p=p[::k]+([p[-1]] if (len(p)-1)%k else []); c.splines.clear(); s=c.splines.new('POLY'); s.points.add(len(p)-1); [setattr(s.points[i],'co',q) for i,q in enumerate(p)]
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
sys.path.insert(0,'/home/claude/budujemydomgarwolin/wizualizacje'); import auto as A
for o in [o for o in bpy.data.objects if o.name.startswith('auto') and o.type in('MESH','CURVE')]:
    e=o.evaluated_get(dg); m=e.to_mesh(); m.calc_loop_triangles(); W=o.matrix_world; R=W.to_3x3().inverted().transposed(); br=o.name.startswith('auto_bryla'); co=np.array([v.co for v in m.vertices]); 
    if br: NF=A.nor(co)
    for t in m.loop_triangles:
        nm=m.materials[t.material_index].name.split('.')[0][5:]; g,c=GR[nm]; G=out.setdefault(g,{'ix':{},'v':[],'i':[]}); tri=[]
        for v,l in zip(t.vertices,t.loops):
            if br:
                x,y,z=co[v]; rr=min(((x-A.OP)**2+(z-A.RK)**2)**.5,((x-A.OT)**2+(z-A.RK)**2)**.5); N=t.normal if rr<.378 else NF[v]
                if hasattr(N,'dot') and rr>=.378 and np.dot(NF[v],t.normal)<.2: N=t.normal
            else: N=m.corner_normals[l].vector
            from mathutils import Vector
            N=(R@Vector(N)).normalized(); p=W@Vector(co[v]); q=(round(p.x*1000),round(-p.y*1000),round(p.z*1000),round(N.x*100),round(-N.y*100),round(N.z*100),nm)
            if q not in G['ix']: G['ix'][q]=len(G['v']); G['v'].append((*q[:6],nm))
            tri.append(G['ix'][q])
        if len(set(tri))==3: G['i']+=tri
D={}
for g,G in out.items():
    ks=sorted({v[6] for v in G['v']}); a=np.array([[*v[:6],ks.index(v[6])] for v in G['v']],np.int16); D[g]=dict(v=base64.b64encode(a.tobytes()).decode(),i=base64.b64encode(np.array(G['i'],np.uint16).tobytes()).decode(),k=[list(GR[k][1]) for k in ks]); print(g,len(a),len(G['i'])//3); assert len(a)<65535
P=np.array([v[:3] for G in out.values() for v in G['v']]);print(P.min(0),P.max(0))
open('/home/claude/budujemydomgarwolin/src/skrypty/wnetrze/auto-siatka.js','w').write('// Samochod kombi: siatka z wizualizacje/auto.py (int16: x, y, z w mm, normalna x100, nr koloru). Plik generowany.\nexport default '+json.dumps(D)+';\n')
