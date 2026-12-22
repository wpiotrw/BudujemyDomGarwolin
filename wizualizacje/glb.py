# eksport modelu do przegladarki: dom (uklad A) i otoczenie, polaczone wedlug materialu; rosliny jako lista
PL=[]
def grab(objs,fn):
    G={}
    for o in objs:
        if o.type!='MESH' or not o.data.materials: continue
        n=o.data.name.split('.')[0]; mt=o.data.materials[0].name.split('.')[0]
        if o.name.split('.')[0]=='i':
            k={'th0':'t','th1':'t','th2':'t'}.get(n) or (n if n[0]=='s' and len(n)==2 else n if n[0]=='c' and n!='core' else None)
            if k: p=o.matrix_world.translation; PL.append([k,round(p.x,2),round(p.y,2),round(p.z,2),round(abs(o.scale.x),2),round(abs(o.scale.z),2)])
            continue
        if mt in('field','lawn','gravel','lamp') and mt!='lamp': continue
        v,f,u=G.setdefault(mt,([],[],[])); b=len(v); v+=[tuple(o.matrix_world@q.co) for q in o.data.vertices]
        flip=o.matrix_world.determinant()<0; ul=o.data.uv_layers.active
        for p in o.data.polygons:
            l=list(p.loop_indices); l=l[::-1] if flip else l
            f.append([b+o.data.loops[i].vertex_index for i in l]); u+=[tuple(ul.data[i].uv) if ul else (0,0) for i in l]
    bpy.ops.object.select_all(action='DESELECT')
    for mt,(v,f,u) in G.items():
        me=bpy.data.meshes.new('x_'+mt); me.from_pydata(v,[],f); ul=me.uv_layers.new()
        for i,q in enumerate(u): ul.data[i].uv=q
        m2=bpy.data.materials.get('g_'+mt) or bpy.data.materials.new('g_'+mt); me.materials.append(m2)
        o=bpy.data.objects.new('x_'+mt,me); root.objects.link(o); o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=fn,use_selection=True,export_yup=False,export_animations=False,export_apply=False,export_materials='EXPORT')
    for o in list(bpy.context.selected_objects): bpy.data.objects.remove(o)
bpy.context.view_layer.update()
allo=[o for o in bpy.data.objects if o.users_collection]; cs=set(CORE)
if var=='A': grab(CORE,OUT+f'/dom_{hk}.glb')
PL.clear(); grab([o for o in allo if o not in cs],OUT+f'/teren_{hk}_{var}.glb')
LI=lambda c:[[round(q,2) for q in o.matrix_world.translation] for o in allo if o.type=='LIGHT' and (o in cs)==c]
json.dump(dict(l=LI(True),k=LI(False),m=[[round(q,3) for q in r] for r in MT],p=PL),open(OUT+f'/{hk}_{var}.json','w'),separators=(',',':'))
