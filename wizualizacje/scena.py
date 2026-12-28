"""Cztery domy na dzialkach 2221 (A) i 2224 (C). X w prawo patrzac z ulicy, Y w glab dzialki, m. Wariant C = scena A odbita w poziomie, z innym sloncem."""
import bpy, math, sys, random, json
from mathutils import Vector
random.seed(5)
sys.path.insert(0,'/home/claude/r3d')
from houses_data import HOUSES
from elewacje import ELEW
hk,var,view=sys.argv[1:4]; W,H,SPP=map(int,sys.argv[4:7]); OUT=sys.argv[7]
h=HOUSES[hk]; EL=ELEW[hk]; HW,HD=h['W'],h['D']
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; root=sc.collection
PW,PD=30.5,36.0
OX=3.0 if hk=='alokw' else 4.0  # osobny garaz bez okien od granicy moze stac 3 m od niej
HX=lambda x:OX+HW-x            # x projektu -> X sceny (odbicie lustrzane jak na stronie, wariant A)
HY=lambda y:6+HD-y
# ---------- materialy
def new(n,col=(.8,.8,.8),r=.6,m=0,em=None,es=0):
    M=bpy.data.materials.new(n); M.use_nodes=True; b=M.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    if em: b.inputs['Emission Color'].default_value=(*em,1); b.inputs['Emission Strength'].default_value=es
    return M
def tex(n,f,scale,tint=(1,1,1),sat=1,val=1,bump=.5,noise=0,stripes=False):
    M=new(n); nt=M.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']
    uv=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/scale,)*3; L.new(uv.outputs['UV'],mp.inputs[0])
    def im(k,cs):
        i=N.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f'/home/claude/r3d/tex/{f}/{f}_1K-JPG_{k}.jpg'); i.image.colorspace_settings.name=cs; L.new(mp.outputs[0],i.inputs[0]); return i
    c=im('Color','sRGB'); hs=N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=sat; hs.inputs['Value'].default_value=val; L.new(c.outputs[0],hs.inputs['Color'])
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[7].default_value=(*tint,1); L.new(hs.outputs[0],mx.inputs[6]); o=mx.outputs[2]
    if noise:
        ns=N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=.35; ns.inputs['Detail'].default_value=6; L.new(uv.outputs['UV'],ns.inputs[0])
        cr=N.new('ShaderNodeMapRange'); cr.inputs[1].default_value=.3; cr.inputs[2].default_value=.7; cr.inputs[3].default_value=1-noise; cr.inputs[4].default_value=1+noise; L.new(ns.outputs[0],cr.inputs[0])
        v=N.new('ShaderNodeVectorMath'); v.operation='SCALE'; L.new(o,v.inputs[0]); L.new(cr.outputs[0],v.inputs['Scale']); o=v.outputs[0]
    if stripes:
        sp=N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs['UV'],sp.inputs[0]); si=N.new('ShaderNodeMath'); si.operation='PINGPONG'; si.inputs[1].default_value=1.1; L.new(sp.outputs[0],si.inputs[0])
        r=N.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs[1].default_value=.45; r.inputs[2].default_value=.65; r.inputs[3].default_value=.9; r.inputs[4].default_value=1.1; L.new(si.outputs[0],r.inputs[0])
        v=N.new('ShaderNodeVectorMath'); v.operation='SCALE'; L.new(o,v.inputs[0]); L.new(r.outputs[0],v.inputs['Scale']); o=v.outputs[0]
    L.new(o,b.inputs['Base Color']); L.new(im('Roughness','Non-Color').outputs[0],b.inputs['Roughness'])
    nm=N.new('ShaderNodeNormalMap'); nm.inputs[0].default_value=bump; L.new(im('NormalGL','Non-Color').outputs[0],nm.inputs[1]); L.new(nm.outputs[0],b.inputs['Normal'])
    return M
def leaf(n,c1,c2,c3=None,p3=0):
    M=new(n,r=.55); nt=M.node_tree;N=nt.nodes;L=nt.links;b=N['Principled BSDF']
    g=N.new('ShaderNodeNewGeometry'); r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].color=(*c1,1); e[1].color=(*c2,1); e[1].position=1-p3 if c3 else 1
    if c3: q=e.new(min(.999,1-p3+.01)); q.color=(*c3,1); e[1].position=1-p3
    L.new(g.outputs['Random Per Island'],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color'])
    b.inputs['Transmission Weight'].default_value=0; b.inputs['Subsurface Weight'].default_value=0
    return M
M=dict(
 lawn=tex('lawn','Grass004',1.6,tint=(1.0,1.0,.72),sat=.92,val=1.35,bump=1,noise=.16,stripes=True),
 field=tex('field','Ground037',5,tint=(.86,.86,.62),sat=.8,val=.85,noise=.25),
 pave=tex('pave','PavingStones128',2.6,tint=(.62,.63,.66),sat=.25,val=.95,bump=.7),
 path=tex('path','PavingStones128',2.0,tint=(.8,.79,.77),sat=.3,val=1,bump=.7),
 gravel=tex('gravel','Gravel022',1.6,tint=(.95,.88,.76),sat=.6,val=1.15,bump=.8,noise=.12),
 deck=tex('deck','WoodFloor043',2.2,tint=(1,.86,.72),sat=.75,val=1.3),
 wood=tex('wood','WoodFloor043',1.5,tint=(1,.93,.82),sat=.72,val=2.0),
 plaster=new('plaster',(.80,.78,.735),.9), plinth=new('plinth',(.13,.135,.145),.8), dark=new('dark',(.022,.024,.028),.42,.3),
 frame=new('frame',(.03,.033,.038),.35,.3), door=new('door',(.16,.085,.045),.45), garage=new('garage',(.045,.05,.057),.4,.3),
 post=new('post',(.62,.60,.56),.85), cap=new('cap',(.10,.10,.11),.7), soil=new('soil',(.045,.028,.018),.95), bark=new('bark',(.11,.06,.035),.95),
 beton=tex('beton','Concrete034',2.2,sat=.3,val=1.25,bump=.3), graf=new('graf',(.085,.088,.095),.85), szary=new('szary',(.27,.25,.23),.85), beige=new('beige',(.52,.47,.41),.9), braz=new('braz',(.24,.15,.10),.8), ramad=new('ramad',(.40,.24,.11),.5), doorw=new('doorw',(.36,.21,.10),.5), dark2=new('dark2',(.012,.014,.018),.12,.2),
 conc=new('conc',(.45,.45,.44),.85), white=new('white',(.75,.76,.77),.4), lamp=new('lamp',em=(1,.62,.28),es=28), room=new('room',(.8,.65,.45),em=(1,.60,.27),es=2.3),
 curtain=new('curtain',(.85,.8,.72),.9,em=(1,.72,.42),es=.9), lid=new('lid',(.03,.10,.32),.5))

def pavers(n,c1,c2,mo,bw,rh):
    m=new(n,c1,.8); nt=m.node_tree;N=nt.nodes;L=nt.links;b=N['Principled BSDF']; uv=N.new('ShaderNodeTexCoord'); w=N.new('ShaderNodeTexBrick'); w.inputs['Scale'].default_value=1
    w.inputs['Brick Width'].default_value=bw; w.inputs['Row Height'].default_value=rh; w.inputs['Mortar Size'].default_value=.007; w.inputs['Mortar Smooth'].default_value=.4
    for k,c in(('Color1',c1),('Color2',c2),('Mortar',mo)): w.inputs[k].default_value=(*c,1)
    L.new(uv.outputs['UV'],w.inputs[0]); ns=N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=1.3; ns.inputs['Detail'].default_value=8; L.new(uv.outputs['UV'],ns.inputs[0])
    cr=N.new('ShaderNodeMapRange'); cr.inputs[3].default_value=.7; cr.inputs[4].default_value=1.3; L.new(ns.outputs[0],cr.inputs[0]); v=N.new('ShaderNodeVectorMath'); v.operation='SCALE'; L.new(w.outputs[0],v.inputs[0]); L.new(cr.outputs[0],v.inputs['Scale']); L.new(v.outputs[0],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.01; bp.invert=True; L.new(w.outputs['Fac'],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
M['pave']=pavers('pave2',(.17,.165,.16),(.27,.262,.25),(.06,.058,.055),.24,.16)
M['stone']=pavers('stone',(.50,.48,.45),(.66,.64,.60),(.42,.40,.37),.55,.11)
M['path']=pavers('path2',(.27,.255,.235),(.38,.36,.33),(.09,.085,.08),.32,.16)
M['roof']=new('roof',(.05,.053,.06),.5); nt=M['roof'].node_tree
if EL['blacha']: M['roof']=new('roof',(.045,.047,.055),.38,.55); nt=M['roof'].node_tree
def roofnodes():
    N=nt.nodes;L=nt.links;b=N['Principled BSDF']; uv=N.new('ShaderNodeTexCoord'); w=N.new('ShaderNodeTexBrick'); w.offset=0; w.inputs['Scale'].default_value=1
    w.inputs['Brick Width'].default_value=.30; w.inputs['Row Height'].default_value=.36; w.inputs['Mortar Size'].default_value=.014; w.inputs['Mortar Smooth'].default_value=.6
    w.inputs['Color1'].default_value=(.050,.052,.057,1); w.inputs['Color2'].default_value=(.064,.067,.073,1); w.inputs['Mortar'].default_value=(.012,.012,.014,1)
    L.new(uv.outputs['UV'],w.inputs[0]); L.new(w.outputs[0],b.inputs['Base Color'])
    # falista dachowka
    s=N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs['UV'],s.inputs[0]); m=N.new('ShaderNodeMath'); m.operation='MULTIPLY'; m.inputs[1].default_value=2*math.pi/.30; L.new(s.outputs[0],m.inputs[0])
    c=N.new('ShaderNodeMath'); c.operation='COSINE'; L.new(m.outputs[0],c.inputs[0]); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.022
    L.new(c.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
if not EL['blacha']: roofnodes()
g=new('glass',(.03,.035,.04),.03); g.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.28; M['glass']=g
g=new('gh',(.75,.85,.88),.05); g.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.22; M['gh']=g
for k_ in('lawn','field','gravel','roof'): M[k_].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.08 if k_!='roof' else .35
# ---------- geometria
def mesh(n,v,f,m,uv=None,coll=root,bev=0):
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); me.materials.append(M[m] if isinstance(m,str) else m)
    u=me.uv_layers.new()
    for p in me.polygons:
        nx,ny,nz=map(abs,p.normal)
        for li in p.loop_indices:
            q=me.vertices[me.loops[li].vertex_index].co
            u.data[li].uv = uv[me.loops[li].vertex_index] if uv else ((q.x,q.y) if nz>.5 else ((q.x,q.z) if ny>nx else (q.y,q.z)))
    o=bpy.data.objects.new(n,me); coll.objects.link(o)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2
    return o
def box(x0,x1,y0,y1,z0,z1,m,bev=0,coll=root):
    x0,x1=sorted((x0,x1)); y0,y1=sorted((y0,y1))
    v=[(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
    return mesh('b',v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,bev=bev,coll=coll)
def cyl(p,q,r,m,s=12):
    p,q=Vector(p),Vector(q); a=(q-p).normalized(); t=a.orthogonal().normalized(); b=a.cross(t); v=[]
    for c in(p,q): v+=[tuple(c+r*(math.cos(2*math.pi*k/s)*t+math.sin(2*math.pi*k/s)*b)) for k in range(s)]
    o=mesh('c',v,[(k,(k+1)%s,s+(k+1)%s,s+k) for k in range(s)]+[tuple(range(s))[::-1],tuple(range(s,2*s))],m)
    for f in o.data.polygons: f.use_smooth=len(f.vertices)==4
    return o
def light(p,e,c=(1,.62,.30),r=.06):
    l=bpy.data.lights.new('p','POINT'); l.energy=e; l.color=c; l.shadow_soft_size=r; o=bpy.data.objects.new('p',l); o.location=p; root.objects.link(o)
# ---------- dom
PZ=.30; T=.36
X0,X1,Y0,Y1=OX,OX+HW,6.0,6.0+HD
PH=hk[0]=='p' or hk=='abakon' or hk[:4]=='alok' or hk[:6]=='domena'; GAR=h['garage_door'] is not None
ENT=h['entrance']; g0,g1,gy=h['garage_door'] or (12.2,14.8,10.0); DX=HX(ENT[0]); DY=HY(ENT[1])
def bxg(face,val,out,a,b,z0,z1,n0,n1,m,bev=0):
    if face=='y': return box(HX(a),HX(b),HY(val+out*n0),HY(val+out*n1),z0+PZ,z1+PZ,m,bev)
    return box(HX(val+out*n0),HX(val+out*n1),HY(a),HY(b),z0+PZ,z1+PZ,m,bev)
EDGES=[]
def inside(p,x,y):
    c=False;n=len(p)
    for i in range(n):
        (xa,ya),(xb,yb)=p[i],p[(i+1)%n]
        if (ya>y)!=(yb>y) and x<(xb-xa)*(y-ya)/(yb-ya)+xa: c=not c
    return c
for wd in h['walls']:
    p=wd['poly']; EZ=wd['h']; n=len(p)
    xs=[q[0] for q in p]; ys=[q[1] for q in p]
    if not PH: box(HX(min(xs)+.3),HX(max(xs)-.3),HY(min(ys)+(2.3 if hk=='sg1' and min(xs)==0 else .3)),HY(max(ys)-(1.5 if hk=='sg1' and min(xs)==0 else 1.2 if hk=='vizja' else .3)),PZ-.02,PZ,'path')
    for i in range(n):
        a_,b_=p[i],p[(i+1)%n]
        face='y' if a_[1]==b_[1] else 'x'; val=a_[1] if face=='y' else a_[0]
        lo,hi=sorted((a_[0],b_[0]) if face=='y' else (a_[1],b_[1])); mid=(lo+hi)/2
        out=1 if not inside(p,*((mid,val+.05) if face=='y' else (val+.05,mid))) else -1
        def conv(e): # naroznik wypukly?
            q=(e+(.05 if e==lo else -.05)); q2=(e-(.05 if e==lo else -.05))
            pt=(q2,val-out*.05) if face=='y' else (val-out*.05,q2)
            return not inside(p,*pt)
        L_,R_=lo,hi
        if face=='x': L_+=T if conv(lo) else 0; R_-=T if conv(hi) else 0
        shared=any(inside(w2['poly'],*((mid,val+out*.1) if face=='y' else (val+out*.1,mid))) for w2 in h['walls'] if w2 is not wd)
        if not shared: EDGES.append((face,val,out,lo,hi))
        ops=[o for o in h['openings'] if o['face']==face and abs(o['val']-val)<.01 and o['a']>=lo-.01 and o['b']<=hi+.01 and o['out']==out]
        def corner(o,e):  # okno konczy sie w rogu i ma sasiada na drugiej scianie
            if abs((o['a'] if e==lo else o['b'])-e)>.2: return False
            px,py=(e,val) if face=='y' else (val,e)
            return any(q['kind'] in('win','hs') and q['face']!=face and abs(q['val']-(px if face=='y' else py))<.01 and min(abs(q['a']-(py if face=='y' else px)),abs(q['b']-(py if face=='y' else px)))<.2 for q in h['openings'])
        hol=[{**o,'a':lo if o['kind'] in('win','hs') and corner(o,lo) else o['a'],'b':hi if o['kind'] in('win','hs') and corner(o,hi) else o['b']} for o in ops if o['kind']!='wood']
        us=sorted({L_,R_,*[min(max(o['a'],L_),R_) for o in hol],*[max(min(o['b'],R_),L_) for o in hol]})
        for a,b in zip(us,us[1:]):
            o=next((o for o in hol if o['a']<=a and o['b']>=b),None)
            if not o: bxg(face,val,out,a,b,0,EZ,-T,0,'plaster')
            else:
                if o['sill']>0: bxg(face,val,out,a,b,0,o['sill'],-T,0,'plaster')
                bxg(face,val,out,a,b,o['sill']+o['h'],EZ,-T,0,'plaster')
        bxg(face,val,out,L_,R_,-PZ-.05,0,-T,-.0005,'plinth')
        for o in ops:
            a,b,sl,hh,k=o['a'],o['b'],o['sill'],o['h'],o['kind']; nar=(corner(o,lo),corner(o,hi)) if k in('win','hs') else (0,0); t=sl+hh; n0,n1=-.24,-.15; fw=.075
            B=lambda *q:bxg(face,val,out,*q)
            if k in('win','hs'):
                if nar[0]: a=lo+.15
                if nar[1]: b=hi-.15
                for q in((a,a+fw,sl,t),(b-fw,b,sl,t),(a,b,sl,sl+fw),(a,b,t-fw,t)): B(*q,n0,n1,EL['ramy'])
                if b-a>1.2: m=(a+b)/2; B(m-.05,m+.05,sl,t,n0,n1,EL['ramy'])
                B(a,b,sl,t,-.205,-.20,'glass'); w_=(b-a)*.22
                if hh>1: 
                    for q in(((a,a+w_),) if not nar[0] else ())+(((b-w_,b),) if not nar[1] else ()): B(*q,sl,t,-.40,-.37,'curtain')
                B(a-.1,b+.1,max(.02,sl-.3),min(EZ-.1,t+.1),-1.6,-1.58,'room')
                if sl>0: B(a-.05,b+.05,sl-.04,sl,-.2,.06,'dark')
            elif k=='door':
                B(a,b,sl,t,-.2,-.13,EL['drzwi']); B(a,a+.16,sl+.1,t-.1,-.13,-.125,'room'); B(b-.16,b-.12,sl+.7,sl+1.6,-.13,-.07,'white')
            elif k=='wood': B(a,b,0,EZ-.02,0,.035,'wood')
            else:
                for i_ in range(5): B(a,b,sl+hh*i_/5,sl+hh*(i_+1)/5-.014,-.2,-.14,EL['brama'],.006)
def hip(rect,eave,pitch,ov,soffit=None):
    x0,y0,x1,y1=rect; a0,a1=sorted((HX(x0-ov),HX(x1+ov))); b0,b1=sorted((HY(y0-ov),HY(y1+ov))); ez=eave+PZ; tp=math.tan(math.radians(pitch)); cs=math.cos(math.radians(pitch))
    LX,LY=a1-a0,b1-b0; hw=min(LX,LY)/2; RZ=ez+hw*tp
    def slope(p0,u,vd,L0):
        p0,u,vd=Vector(p0),Vector(u),Vector(vd); sl=hw/cs; n=round(sl/.36); st=sl/n
        nv=u.cross(vd+Vector((0,0,tp))).normalized(); nv=nv if nv.z>0 else -nv; v=[];f=[];uv=[]
        for i in range(n):
            s0,s1=i*st,min(sl,(i+1)*st+.02); h0,h1=s0*cs,s1*cs
            P=lambda hh,x,l:tuple(p0+u*x+vd*hh+Vector((0,0,hh*tp))+nv*l); k=len(v)
            v+=[P(h0,h0,.045),P(h0,L0-h0,.045),P(h1,L0-h1,.012),P(h1,h1,.012),P(h0,h0,-.01),P(h0,L0-h0,-.01)]
            uv+=[(h0,i*.36+.01),(L0-h0,i*.36+.01),(L0-h1,i*.36+.35),(h1,i*.36+.35),(h0,i*.36+.01),(L0-h0,i*.36+.01)]; f+=[(k,k+1,k+2,k+3),(k+4,k+5,k+1,k)]
        mesh('slope',v,f,'roof',uv)
    slope((a0,b0,ez),(1,0,0),(0,1,0),LX); slope((a1,b1,ez),(-1,0,0),(0,-1,0),LX); slope((a0,b1,ez),(0,-1,0),(1,0,0),LY); slope((a1,b0,ez),(0,1,0),(-1,0,0),LY)
    if LX>=LY: r1,r2=(a0+hw,(b0+b1)/2,RZ+.03),(a1-hw,(b0+b1)/2,RZ+.03); q=((a0,b0,r1),(a0,b1,r1),(a1,b0,r2),(a1,b1,r2))
    else: r1,r2=((a0+a1)/2,b0+hw,RZ+.03),((a0+a1)/2,b1-hw,RZ+.03); q=((a0,b0,r1),(a1,b0,r1),(a0,b1,r2),(a1,b1,r2))
    if (Vector(r1)-Vector(r2)).length>.05: cyl(r1,r2,.085,'dark')
    for x,y,rr in q: cyl((x,y,ez+.03),rr,.085,'dark')
    return a0,a1,b0,b1,ez,RZ
def eaves(rect,eave,ov,sides='nsew',pipes=()):
    x0,y0,x1,y1=rect; a0,a1=sorted((HX(x0-ov),HX(x1+ov))); b0,b1=sorted((HY(y0-ov),HY(y1+ov))); ez=eave+PZ
    box(a0,a1,b0,b1,ez-.03,ez-.005,EL['podb'])
    S={'s':((a0,b0),(a1,b0)),'n':((a0,b1),(a1,b1)),'w':((a0,b0),(a0,b1)),'e':((a1,b0),(a1,b1))}
    for k in sides:
        (p,q),(u,v)=S[k]; box(p-.02,u+.02,q-.02,v+.02,ez-.2,ez+.02,'dark'); o=dict(s=(0,-.08),n=(0,.08),w=(-.08,0),e=(.08,0))[k]
        cyl((p+o[0],q+o[1],ez-.04),(u+o[0],v+o[1],ez-.04),.07,'dark')
def pipe(x,y,z): cyl((x,y,0),(x,y,z),.045,'dark')
RT=0
def gable(rect,eave,pitch,ov,axis,sz=('plaster','plaster'),otw=0):
    x0,y0,x1,y1=rect; w0,w1=sorted((HX(x0),HX(x1))); u0,u1=sorted((HY(y0),HY(y1))); a0,a1,b0,b1=w0-ov,w1+ov,u0-ov,u1+ov; ez=eave+PZ; tp=math.tan(math.radians(pitch)); cs=math.cos(math.radians(pitch))
    X=axis=='x'; hw=(b1-b0 if X else a1-a0)/2; L=(a1-a0) if X else (b1-b0); RZ=ez+hw*tp; sl=hw/cs; n=1 if EL['blacha'] else round(sl/.36); st=sl/n; mid=(b0+b1)/2 if X else (a0+a1)/2
    P=(lambda l,t,z:(a0+l,t,z)) if X else (lambda l,t,z:(t,b0+l,z))
    for sg,e in((1,b0 if X else a0),(-1,b1 if X else a1)):
        v=[];f=[];uv=[]
        for i in range(n):
            s0,s1=i*st,min(sl,(i+1)*st+.02); h0,h1=s0*cs,s1*cs; k=len(v)
            v+=[P(0,e+sg*h0,ez+h0*tp+.05),P(L,e+sg*h0,ez+h0*tp+.05),P(L,e+sg*h1,ez+h1*tp+.015),P(0,e+sg*h1,ez+h1*tp+.015),P(0,e+sg*h0,ez+h0*tp-.01),P(L,e+sg*h0,ez+h0*tp-.01)]
            uv+=[(0,i*.36+.01),(L,i*.36+.01),(L,i*.36+.35),(0,i*.36+.35),(0,i*.36+.01),(L,i*.36+.01)]; f+=[(k,k+1,k+2,k+3) if (sg>0)==X else (k+3,k+2,k+1,k),(k+4,k+5,k+1,k)]
        mesh('slope',v,f,'roof',uv)
        if EL['blacha']:
            for i in range(1,round(L/.52)): q_=L*i/round(L/.52); cyl(P(q_,e,ez+.045),P(q_,mid,RZ+.02),.018,'dark',5)
        cyl(P(0,e-sg*.08,ez-.04),P(L,e-sg*.08,ez-.04),.07,'dark')
        q=sorted((e,e+sg*max(ov,.02))); box(*((a0,a1,*q) if X else (*q,b0,b1)),ez-.03,ez-.005,EL['podb'])
        for l in(.02,L-.02): cyl(P(l,e,ez-.03),P(l,mid,RZ-.03),.09,'dark')
    cyl(P(0,mid,RZ+.03),P(L,mid,RZ+.03),.085,'dark')
    c0,c1=(u0,u1) if X else (w0,w1); LW=(w1-w0) if X else (u1-u0)
    zr=lambda t:ez+(ov+min(t-c0,c1-t))*tp
    for nk,l in enumerate((ov+.002+otw,ov+LW-.302)): # sciany szczytowe; nk 0 = koniec o wiekszej wspolrzednej projektu
        pr=[(c0,ez-.01),(c1,ez-.01),(c1,ez+ov*tp-.03),(mid,RZ-.04),(c0,ez+ov*tp-.03)]; v=[P(l+d,t,z) for d in(0,.3) for t,z in pr]
        mesh('szczyt',v,[(4,3,2,1,0),(5,6,7,8,9)]+[(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)],sz[nk])
    if otw: # P.14: otwarty szczyt z podbitka i gornym oknem
        g=.5
        for t0,t1 in((c0+g,mid),(c1-g,mid)):
            mesh('podb',[P(.05,t0,zr(t0)-.16),P(otw+ov,t0,zr(t0)-.16),P(otw+ov,t1,zr(t1)-.16),P(.05,t1,zr(t1)-.16)],[(0,1,2,3)],'wood')
            mesh('czolo',[P(.0,t0,zr(t0)-.18),P(.0,t1,zr(t1)-.18),P(.0,t1,zr(t1)+.03),P(.0,t0,zr(t0)+.03)],[(0,1,2,3)],'plaster')
        for c in(c0+g,c1-g):
            q=[c,c+(.02 if c<mid else -.02)]; box(*( (a0+ov,a0+ov+otw,*q) if X else (*q,b0+ov,b0+ov+otw)),PZ,zr(c)-.16,'wood')
        for c in(c0,c1-g): 
            v=[P(l_,t,z) for l_ in(ov,ov+otw) for t,z in((c,ez-.02),(c+g,ez-.02),(c+g,zr(c+g)-.05),(c,zr(c)-.05))]; mesh('kr',v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'plaster')
        G=[(mid-2.6,ez+.3),(mid+2.6,ez+.3),(mid+2.6,zr(mid-2.6)-.55),(mid,RZ-.75),(mid-2.6,zr(mid-2.6)-.55)]; lg=ov+otw-.03
        mesh('gsz',[P(lg,t,z) for t,z in G],[(0,1,2,3,4)],'dark2')
        for k_ in range(5): cyl(P(lg-.02,*G[k_]),P(lg-.02,*G[(k_+1)%5]),.05,'frame')
        cyl(P(lg-.02,mid,ez+.3),P(lg-.02,mid,RZ-.75),.045,'frame')
    return RZ
if PH:
    for r_ in h['rooms']: box(HX(r_[2]+.05),HX(r_[4]-.05),HY(r_[3]+.05),HY(r_[5]-.05),PZ-.02,PZ,'path')
    for R in h['roofs']:
        if R['type']=='hip': g_=hip(R['rect'],R['eave'],R['pitch'],R['ov']); eaves(R.get('er',R['rect']),R['eave'],R['ov']); RT=max(RT,g_[5])
        elif R['type']=='gable': RT=max(RT,gable(R['rect'],R['eave'],R['pitch'],R['ov'],R['axis'],R.get('sz',('plaster','plaster')),R.get('otw',0)))
        else:
            x0,y0,x1,y1=R['rect']; box(HX(x0),HX(x1),HY(y0),HY(y1),R['z']+PZ,R['z']+R['th']+PZ,'plaster'); box(HX(x0)+.03,HX(x1)-.03,HY(y0)-.03,HY(y1)+.03,R['z']+R['th']+PZ,R['z']+R['th']+PZ+.06,'dark') if False else None
            q=(*sorted((HX(x0),HX(x1))),*sorted((HY(y0),HY(y1)))); box(q[0]-.03,q[1]+.03,q[2]-.03,q[3]+.03,R['z']+R['th']+PZ,R['z']+R['th']+PZ+.07,'dark'); RT=max(RT,R['z']+R['th']+PZ)
    for px,py in h['posts']: box(HX(px),HX(px+.55),HY(py),HY(py+.5),0,h['walls'][0]['h']+PZ,'plaster')
elif hk in('flix','vizja'):
    R=h['roofs'][0]; g_=hip(R['rect'],R['eave'],R['pitch'],R['ov']); eaves(R['rect'],R['eave'],R['ov']); RT=g_[5]
    for x,y in((X0+.12,Y0-.07),(X1-.12,Y0-.07),(X0+.12,Y1+.07),(X1-.12,Y1+.07)): pipe(x,y,g_[4]-.1)
elif hk=='sg1':
    R=h['roofs'][0]; g_=hip(R['rect'],R['eave'],R['pitch'],R['ov']); eaves(R['rect'],R['eave'],R['ov']); RT=g_[5]
    hip((8.6,0,16.33,6.43),2.75,25,.55)
    x0,x1=sorted((HX(16.33+.55),HX(12.98))); b0,b1=HY(6.43+.55),HY(-.55); ez=2.75+PZ
    box(x0,x1,b0,b1,ez-.03,ez-.005,'white')
    for q in((x0-.02,x1,b0-.02,b0),(x0-.02,x1,b1,b1+.02),(x0-.02,x0,b0,b1)): box(*q,ez-.2,ez+.02,'dark')
    cyl((x0,b0-.08,ez-.04),(x1,b0-.08,ez-.04),.07,'dark'); cyl((x0-.08,b0,ez-.04),(x0-.08,b1,ez-.04),.07,'dark'); cyl((x0,b1+.08,ez-.04),(x1,b1+.08,ez-.04),.07,'dark')
    px,py=h['posts'][0]; box(HX(px-.02),HX(px+.26),HY(py-.02),HY(py+.26),0,3.04+PZ,'plaster')
    for x,y in((X1-.12,Y0-.07),(HX(12.9),Y0-.07)): pipe(x,y,3.2)
    box(HX(4.83),HX(7.06),HY(12.16),HY(11.0),0,.27,'conc'); 
def dach_z(x,y):  # wysokosc polaci w punkcie projektu
    z=2.9+PZ
    for R in h['roofs']:
        x0,y0,x1,y1=R['rect']; o=R.get('ov',0)
        if not(x0-o<=x<=x1+o and y0-o<=y<=y1+o): continue
        if R['type'] in('slab','flat'): z=max(z,R.get('z',R.get('h',3))+R.get('th',.1)+PZ); continue
        d=min(x-x0,x1-x,y-y0,y1-y)+o if R['type']=='hip' else (min(y-y0,y1-y) if R['axis']=='x' else min(x-x0,x1-x))+o
        z=max(z,R['eave']+PZ+d*math.tan(math.radians(R['pitch'])))
    return z
for t_,x_,y_ in EL['kominy']:
    cx,cy,zd=HX(x_),HY(y_),dach_z(x_,y_); zt=max(zd+.75,min(RT+.35,zd+1.6))
    if t_=='r': cyl((cx,cy,zd-.3),(cx,cy,zd+.75),.09,'dark'); cyl((cx,cy,zd+.75),(cx,cy,zd+.86),.13,'dark')
    else: box(cx-.3,cx+.3,cy-.3,cy+.3,zd-.7,zt,'plaster' if t_=='m' else 'graf',.01); box(cx-.37,cx+.37,cy-.37,cy+.37,zt,zt+.08,'dark')
for f_,v_,o_,a_,b_,z0_,z1_,m_ in EL['pan']:
    gr=.022
    if m_[-1]=='2': gr=.034; m_='wood' if m_=='wood2' else m_
    op=[(o['a'],o['b'],o['sill'],o['sill']+o['h']) for o in h['openings'] if o['face']==f_ and abs(o['val']-v_)<.01 and o['kind']!='wood']; op=[(max(a,a_),min(b,b_),max(c,z0_),min(d,z1_)) for a,b,c,d in op if a<b_ and b>a_ and c<z1_ and d>z0_] if m_!='dark2' else []
    us=sorted({a_,b_,*[q for o in op for q in o[:2]]})
    for u0,u1 in zip(us,us[1:]):
        zs=[(z0_,z1_)]
        for a,b,c,d in op:
            if a<=u0+1e-6 and b>=u1-1e-6: zs=[q for p,w in zs for q in((p,min(w,c)),(max(p,d),w)) if q[1]-q[0]>.01]
        for p,w in zs: bxg(f_,v_,o_,u0,u1,p,w,-.004,gr,m_)
for x0,x1,y0,y1,z0,z1,m_ in EL['bel']: box(HX(x0),HX(x1),HY(y0),HY(y1),z0+PZ,z1+PZ,m_)
box(DX-1.1,DX+1.1,DY-1.3,DY,0,.16,'conc',.02); box(DX-.9,DX+.9,DY-.9,DY+.05,.16,.29,'conc',.02)
def wl(x,y): box(x-.05,x+.05,y-.12,y,1.95,2.2,'dark'); box(x-.04,x+.04,y-.14,y-.05,1.92,1.95,'lamp'); light((x,y-.25,2.0),14)
dw=next(o for o in h['openings'] if o['kind']=='door')
if hk not in('sg1','vizja'): wl(HX(dw['b']+.35),DY); 
if hk=='flix': wl(HX(dw['a']-.35),DY); wl(HX(3.3),Y0)
if hk in('sg1','vizja'): light((DX,DY-.5,2.7),30)
if GAR: wl(HX(g0-.3),HY(gy)); wl(HX(g1+.3),HY(gy))
# ---------- uklad B i D: dom frontem na wschod (ENE); przeksztalcenie z ukladu A
BD=var in('B','D'); FO=min(7.5,26.5-HD)
def TT(x,y): return (x,y) if not BD else ((FO+y-6,2+x) if var=='B' else (PW-FO+6-y,10+HW-x))
from mathutils import Matrix
MT=Matrix.Identity(4) if not BD else (Matrix(((0,1,0,FO-6),(1,0,0,2),(0,0,1,0),(0,0,0,1))) if var=='B' else Matrix(((0,-1,0,PW-FO+6),(-1,0,0,10+HW),(0,0,1,0),(0,0,0,1))))
HOUSE=[]; seen=set()
def tag(house):
    global seen
    now=set(bpy.data.objects)
    if house: HOUSE.extend(now-seen)
    seen=now
tag(True); CORE=list(HOUSE)
# ---------- teren
def poly(x0,x1,y0,y1,z,m): return mesh('g',[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)],m)
poly(-400,430,-300,450,-.03,'field'); poly(0,PW,0,PD,0,'lawn')
poly(-90,120,-8,-2.5,-.015,'gravel')
GY=HY(gy); DRX0,DRX1=HX(g1)-.5,HX(g0)+.5; WX0,WX1=DX-.75,DX+.75
if not BD:
    box(DRX0,DRX1,-2.5,GY,-.05,.025,'pave'); box(WX0,WX1,-2.5,DY-1.3,-.05,.025,'path')
    cr=WX0-DRX1>2.2
    if cr: box(DRX1,WX0,3.1,4.3,-.05,.022,'path')
    def kerb(x0,x1,y0,y1): box(x0,x1,y0,y1,-.05,.05,'conc')
    kerb(DRX0-.08,DRX0,-2.5,GY); kerb(DRX1,DRX1+.08,-2.5,3.1 if cr else GY); kerb(WX1,WX1+.08,-2.5,DY-1.3); kerb(WX0-.08,WX0,-2.5,3.1 if cr else DY-1.3)
    if cr: kerb(DRX1,DRX1+.08,4.3,GY); kerb(WX0-.08,WX0,4.3,DY-1.3)
else:
    DBX,DBY=TT(DX,DY); q0,q1=sorted((TT(HX(g0),0)[1],TT(HX(g1),0)[1])); XG=TT(0,GY)[0]
    def flat(x0,x1,y0,y1,m,z=.025): box(x0,x1,y0,y1,-.05,z,m)
    if var=='B':
        E=FO-1.25; Dx0,Dx1=1.35,E; YE=q1+.4
        flat(Dx0,E,-2.5,YE,'pave'); flat(E,XG,q0-.4,YE,'pave',.024)
        flat(E-1.4,E,YE,DBY+.75,'path',.022); flat(E,DBX-1.3,DBY-.75,DBY+.75,'path',.021)
        flat(E+.6,E+2.0,-2.5,3.0,'path',.022); flat(E,E+.6,1.6,3.0,'path',.022)
        GT=(1.7,E-.35); WK=(E+.65,E+1.95)
        for q in((Dx0-.08,Dx0,-2.5,YE),(Dx0,E-1.4,YE,YE+.08),(E-1.48,E-1.4,YE,DBY+.75),(E,E+.08,3.0,q0-.4)): box(*q,-.05,.05,'conc')
    else:
        E=PW-FO+1.2; Dx0,Dx1=E,PW-1.35; YE=q1+.4
        flat(E,Dx1,-2.5,YE,'pave'); flat(XG,E,q0-.4,YE,'pave',.024)
        flat(DBX+1.3,E,DBY-.75,DBY+.75,'path',.021)
        flat(E-2.0,E-.6,-2.5,3.0,'path',.022); flat(E-.6,E,1.6,3.0,'path',.022)
        GT=(E+.35,PW-1.7); WK=(E-1.95,E-.65)
        for q in((Dx1,Dx1+.08,-2.5,YE),(E,Dx1,YE,YE+.08),(E-.08,E,3.0,DBY-.75)): box(*q,-.05,.05,'conc')
tag(False)
TER=[]
for k_ in('rear_terrace','side_terrace'):
    x0,y0,x1,y1=h[k_]; q=(*sorted((HX(x0),HX(x1))),*sorted((HY(y0),HY(y1)))); TER.append(q); box(*q,-.02,.22 if k_[0]=='r' else .219,'deck') if not BD or (k_[0]=='s')==(var=='B') else None
RTr,STr=TER
if hk=='sg1' and var=='B': box(*sorted((HX(0),HX(5.5))),*sorted((HY(0),HY(2.0))),-.02,.218,'deck')
if hk in('flix','vizja','abakon') and not BD: # naroznik L
    q=(X1,STr[1],min(STr[3],RTr[2]) if hk!='abakon' else STr[3],RTr[3])
    if hk!='abakon': box(q[0],q[1],q[2],q[3],-.02,.218,'deck')
tag(True)
# ---------- rosliny
rl=lambda a,b:random.uniform(a,b)
def foliage(n,shape,cnt,size,mat):
    v=[];f=[]
    for _ in range(cnt):
        th=rl(0,2*math.pi)
        if shape=='cone':
            z=1-math.sqrt(rl(0,1)); R=(.5*(1-z)**.75)*(.82+.18*random.random())*(1+.12*math.sin(5*th+9*z)); z=z*.98+.02; c=Vector((R*math.cos(th),R*math.sin(th),z)); d=Vector((math.cos(th)*.45,math.sin(th)*.45,1)).normalized()
        else:
            cz=rl(-.35,1); s=math.sqrt(max(0,1-cz*cz)); R=.5*(.80+.2*random.random())*(1+.10*math.sin(4*th)); c=Vector((R*s*math.cos(th),R*s*math.sin(th),.3+R*cz)); d=(Vector((s*math.cos(th),s*math.sin(th),cz+.3))+Vector((rl(-.6,.6),rl(-.6,.6),rl(-.3,.6)))).normalized()
        t=d.cross(Vector((rl(-1,1),rl(-1,1),rl(-1,1)))).normalized(); L=size*rl(.7,1.4); w=L*.32; k=len(v)
        v+=[tuple(c-t*w*.3),tuple(c+d*L*.5-t*w),tuple(c+d*L),tuple(c+d*L*.5+t*w)]; f.append((k,k+1,k+2,k+3))
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); me.materials.append(mat); core=None; return me
G1,G2=(.018,.05,.012),(.055,.12,.025)
TH=[foliage(f'th{i}','cone',5200,.085,leaf(f'th{i}',(.016,.045,.014),(.05,.115,.03))) for i in range(3)]
corem=leaf('core',(.01,.022,.008),(.012,.026,.009))
def cone_core(shape):
    v=[];f=[];s=10
    if shape=='cone': 
        for z in(0,.3,.6,.85): R=.40*(1-z)**.75; v+=[(R*math.cos(2*math.pi*k/s),R*math.sin(2*math.pi*k/s),z) for k in range(s)]
        r=4
    else:
        for z in(.02,.2,.45,.62): R={.02:.30,.2:.4,.45:.36,.62:.2}[z]; v+=[(R*math.cos(2*math.pi*k/s),R*math.sin(2*math.pi*k/s),z) for k in range(s)]
        r=4
    for j in range(r-1): f+=[(j*s+k,j*s+(k+1)%s,(j+1)*s+(k+1)%s,(j+1)*s+k) for k in range(s)]
    f.append(tuple((r-1)*s+k for k in range(s))); me=bpy.data.meshes.new('core'); me.from_pydata(v,[],f); me.materials.append(corem); return me
CC,CB=cone_core('cone'),cone_core('ball')
SH={'g':foliage('sg','ball',2600,.11,leaf('sg',(.02,.06,.012),(.07,.16,.03))),
    'l':foliage('sl','ball',2400,.12,leaf('sl',(.10,.17,.02),(.24,.30,.04))),
    'y':foliage('sy','ball',2600,.10,leaf('sy',(.05,.12,.02),(.12,.20,.03),(.75,.42,.03),.38)),
    'p':foliage('sp','ball',2600,.10,leaf('sp',(.03,.08,.02),(.08,.16,.03),(.55,.10,.24),.42)),
    'v':foliage('sv','ball',2600,.10,leaf('sv',(.05,.09,.04),(.10,.15,.07),(.22,.10,.45),.55)),
    'w':foliage('sw','ball',2600,.10,leaf('sw',(.03,.08,.02),(.07,.15,.03),(.80,.78,.70),.40)),
    'r':foliage('sr','ball',2600,.12,leaf('sr',(.10,.012,.015),(.24,.03,.03)))}
def inst(me,p,s,rz=None):
    o=bpy.data.objects.new('i',me); o.location=p; o.scale=s if isinstance(s,tuple) else (s,)*3; o.rotation_euler=(0,0,rl(0,6.28) if rz is None else rz); root.objects.link(o); return o
def thuja(x,y,h): w=h*rl(.40,.48); z=rl(0,6); inst(random.choice(TH),(x,y,0),(w,w,h),z); inst(CC,(x,y,0),(w,w,h*.97),z)
def shrub(k,x,y,d): z=rl(0,6); s=(d,d,d*rl(.85,1.05)); inst(SH[k],(x,y,0),s,z); inst(CB,(x,y,0),s,z)
y=2.2
while y<PD-.6: thuja(.75,y,rl(1.9,2.3)); thuja(PW-.75,y,rl(1.9,2.3)); y+=.95
x=1.6
while x<PW-1: thuja(x,PD-.75,rl(1.9,2.3)); x+=.95
if var=='D':
    x=1.7
    while x<WK[0]-1.6: thuja(x,.85,rl(1.6,1.8)); x+=.95
tag(False)
def bed(x0,x1,y0,y1,kinds,step=.75,d=(.55,.85)):
    box(x0,x1,y0,y1,-.03,.035,'bark'); 
    for q in((x0-.05,x1+.05,y0-.05,y0),(x0-.05,x1+.05,y1,y1+.05),(x0-.05,x0,y0,y1),(x1,x1+.05,y0,y1)): box(*q,-.03,.06,'conc')
    x=x0+.4
    while x<x1-.2:
        yy=y0+.4
        while yy<y1-.2: shrub(random.choice(kinds),x+rl(-.08,.08),yy+rl(-.08,.08),rl(*d)); yy+=step
        x+=step
def cut(lo,hi,bl):
    seg=[(lo,hi)]
    for p,q in bl: seg=[w for (u,v) in seg for w in((u,min(v,p)),(max(u,q),v)) if w[1]-w[0]>.9]
    return seg
for face,val,out,lo,hi in EDGES:
    if face!='y': continue
    xa,xb=sorted((HX(lo),HX(hi))); y=HY(val)
    if out==1:
        for u,v in cut(xa+.1,xb-.1,[(WX0-.45,WX1+.45),(DRX0-.1,DRX1+.25)]): bed(u,v,y-1.0,y-.22,'gglyvwp')
    else:
        bl=[(t[0]-.1,t[1]+.1) for t in TER if t[2]<y+1.2 and t[3]>y+.1]+[tuple(sorted((HX(o['a']-.2),HX(o['b']+.2)))) for o in h['openings'] if o['kind']=='hs' and o['face']=='y' and abs(o['val']-val)<.01]
        for u,v in cut(xa+.2,xb-.2,bl): bed(u,v,y+.22,y+1.0,'gglwp')
tag(True)
if not BD:
    bed(WX1+.4,PW-6.2,.55,1.5,'gylpvw')
    if cr: bed(DRX1+.3,WX0-.3,.55,1.4,'gylgvw')
    if DRX0>3.2: bed(1.4,DRX0-.5,1.0,2.0,'glyw')
    bed(RTr[0],RTr[1],RTr[3]+.15,RTr[3]+1.0,'gylpvw')
elif var=='B': bed(WK[1]+1.6,PW-6.2,.55,1.5,'gylpvw'); bed(FO+HD-gy+.6 if hk!='abakon' else FO+.6,min(FO+HD-.5,PW-5),6-1.0,6-.25,'gglwp')
else: bed(1.6,WK[0]-1.7,1.6,2.5,'gylpvw'); bed(max(PW-FO-HD+.6,5),PW-FO-.6 if hk!='abakon' else 16,6-1.0,6-.25,'gglwp')
# drzewa
def lib(m,n):
    with bpy.data.libraries.load(f'/home/claude/r3d/mod/{m}/{m}.blend') as (a,b): b.objects=n
    return b.objects

def crown(n,mat,R=1.5,cnt=46000):
    v=[];f=[]; blobs=[]
    for _ in range(34):
        a=rl(0,6.28); cz=rl(-.45,1); q=math.sqrt(max(0,1-cz*cz)); d=R*rl(.45,.78); blobs.append((Vector((d*q*math.cos(a),d*q*math.sin(a),d*cz*.95)),R*rl(.30,.46)))
    for _ in range(cnt):
        c,rr=random.choice(blobs); a=rl(0,6.28); cz=rl(-.8,1); q=math.sqrt(1-cz*cz); n_=Vector((q*math.cos(a),q*math.sin(a),cz)); p=c+n_*rr*rl(.72,1.05)
        d=(n_+Vector((rl(-.8,.8),rl(-.8,.8),rl(-.6,.5)))).normalized(); t=d.cross(Vector((rl(-1,1),rl(-1,1),rl(-1,1)))).normalized(); L=rl(.065,.12); w=L*.36; k=len(v)
        v+=[tuple(p),tuple(p+d*L*.5-t*w),tuple(p+d*L),tuple(p+d*L*.5+t*w)]; f.append((k,k+1,k+2,k+3))
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); me.materials.append(mat); return me,blobs
CR={'g':crown('cg',leaf('cg',(.035,.085,.015),(.12,.21,.035))),'g2':crown('cg2',leaf('cg2',(.07,.12,.02),(.19,.27,.05))),'p':crown('cp',leaf('cp',(.62,.22,.34),(.86,.52,.60))),'r':crown('cr',leaf('cr',(.09,.010,.015),(.26,.03,.035)))}
trunkm=new('trunk',(.10,.065,.04),.9)
def tree(k,x,y,s,h=1.5):
    me,bl=CR[k]; z=(h+1.25)*s; a=rl(0,6.28); inst(me,(x,y,z),s,a); cyl((x,y,0),(x,y,z-.2*s),.075*s,trunkm,10)
    for c,r_ in bl[:12]:
        q=Vector((c.x*math.cos(a)-c.y*math.sin(a),c.x*math.sin(a)+c.y*math.cos(a),c.z))*s; cyl((x,y,z-.9*s),(x+q.x,y+q.y,z+q.z),.022*s,trunkm,6)
    box(x-.45,x+.45,y-.45,y+.45,-.03,.03,'bark')
free=X1+3.6
if BD: WX0,DRX1,WX1=0,0,PW
TR=[('g',26.6,4.4,1.05),('p',max(free+2.2,26.2),min(Y1+4.5,24),1.1),('r',23.6,28.0,.95),('g',27.2,29.8,1.15),('g2',2.4,25.6 if hk!='abakon' else 28.2,.85)]
if WX0-DRX1>3: TR.append(('g2',(DRX1+WX0)/2,1.95,.48))
if hk[:4]=='alok': TR=[(t,x,y,q) if x<PW-1.5 else (t,16.8,33.6,.9) for t,x,y,q in TR]; TR[0]=('g',28.0,3.0,.7)
if PW-WX1>12: TR.append(('p',WX1+2.6,2.9,.45))
ab=hk=='abakon'
if var=='B': TR=[('g',26.8,4.2,1.0),('r',23.8,28.0,.95),('g',27.2,29.8,1.1),('g2',3.4,27.5,.9)]+([('p',3.6,20.5,.95)] if ab else [('p',26.6,15.5,1.1)])
if var=='D': TR=[('g',27.0,30.2,1.1),('r',22.4,28.4,.95),('g2',3.0,26.5,.9)]+([('p',19.6,2.9,.5)] if ab else [('p',4.0,14.5,1.05),('g',4.2,5.0,.95)])
for k,x,y,s in TR: tree(k,x,y,s)
tag(False)
if view=='ulica':
    for i_ in range(150):
        a=rl(-1.5,1.5); R_=rl(75,125); inst(CR[random.choice(('g','g','g2'))][0],(15+R_*math.sin(a),10+R_*math.cos(a),rl(1.5,3)),rl(2.2,4.4))
# meble
fs=lib('outdoor_table_chair_set_01',['outdoor_table_chair_set_01_chair_01','outdoor_table_chair_set_01_chair_02'])
if var!="D":
    tx,ty=(STr[0]+STr[1])/2,(STr[2]+STr[3])/2
    box(tx-.5,tx+.5,ty-1.1,ty+1.1,.90,.95,'wood',.01)
    for a in(-.42,.42):
        for b in(-1,1): box(tx+a-.03,tx+a+.03,ty+b-.03,ty+b+.03,.22,.9,'dark')
    for yy in(-.7,0,.7):
        inst(fs[0].data,(tx-.85,ty+yy,.22),1,math.pi/2); inst(fs[0].data,(tx+.85,ty+yy,.22),1,-math.pi/2)
else:
    tx,ty=(RTr[0]+RTr[1])/2,min(RTr[3]-1.6,(RTr[2]+RTr[3])/2+.6)
    box(tx-1.1,tx+1.1,ty-.5,ty+.5,.90,.95,'wood',.01)
    for a in(-1,1):
        for b in(-.42,.42): box(tx+a-.03,tx+a+.03,ty+b-.03,ty+b+.03,.22,.9,'dark')
    for xx in(-.7,0,.7): inst(fs[0].data,(tx+xx,ty-.85,.22),1,math.pi); inst(fs[0].data,(tx+xx,ty+.85,.22),1,0)
if not BD:
    mx_=(RTr[0]+RTr[1])/2; yb=RTr[3]
    box(mx_-1.1,mx_+1.1,yb-1.0,yb-.2,.22,.62,'white',.05); box(mx_-1.1,mx_+1.1,yb-.4,yb-.2,.6,.95,'white',.05); box(mx_-.6,mx_+.6,yb-2.0,yb-1.5,.22,.55,'wood',.02)
tag(True)
# ogrod: szklarnia, warzywnik, drewutnia
def ghouse(x0,x1,y0,y1):
    xm=(y0+y1)/2; h,rh=1.9,2.6
    for x in [x0+(x1-x0)*i/4 for i in range(5)]:
        for p,q in(((x,y0,0),(x,y0,h)),((x,y1,0),(x,y1,h)),((x,y0,h),(x,xm,rh)),((x,y1,h),(x,xm,rh))): cyl(p,q,.03,'white',6)
    for p,q in(((x0,y0,h),(x1,y0,h)),((x0,y1,h),(x1,y1,h)),((x0,xm,rh),(x1,xm,rh)),((x0,y0,.05),(x1,y0,.05))): cyl(p,q,.03,'white',6)
    mesh('gh',[(x0,y0,0),(x1,y0,0),(x1,y0,h),(x0,y0,h),(x0,y1,0),(x1,y1,0),(x1,y1,h),(x0,y1,h),(x0,xm,rh),(x1,xm,rh)],[(0,1,2,3),(5,4,7,6),(3,2,9,8),(6,7,8,9),(0,3,8,7,4),(1,5,6,9,2)],'gh')
    box(x0+.2,x1-.2,y0+.25,xm-.3,0,.25,'soil'); box(x0+.2,x1-.2,xm+.3,y1-.25,0,.25,'soil'); x=x0+.5
    while x<x1-.3: shrub('l',x,y0+.6,.5); shrub('g',x,y1-.6,.55); x+=.5
box(12.2,16.2,30.3,33.4,-.03,.03,'path'); ghouse(12.6,15.8,30.6,33.1)
for i,(a,b) in enumerate(((5.4,8.2),(8.7,11.5))):
    for j in range(2):
        y0=30.5+j*1.6; box(a,b,y0,y0+1.15,0,.32,'wood',.01); box(a+.05,b-.05,y0+.05,y0+1.1,.2,.335,'soil')
        for r in range(3):
            x=a+.25
            while x<b-.15: inst(SH[['g','l','r','g'][(i*2+j)%4]],(x,y0+.25+r*.33,.32),rl(.20,.27)); x+=.27
wx,wy=2.0,31.2
for a in(0,2.4):
    for b in(0,1.2): box(wx+a-.05,wx+a+.05,wy+b-.05,wy+b+.05,0,2.15 if b else 1.95,'dark')
mesh('wr',[(wx-.25,wy-.3,1.93),(wx+2.65,wy-.3,1.93),(wx+2.65,wy+1.45,2.2),(wx-.25,wy+1.45,2.2)],[(0,1,2,3)],'dark')
logm=new('log',(.42,.25,.12),.85)
for r in range(11):
    for k in range(15): cyl((wx+.15+k*.15+(r%2)*.07,wy+.1,.12+r*.14),(wx+.15+k*.15+(r%2)*.07,wy+1.05,.12+r*.14),rl(.06,.074),logm,8)
tag(False)
# pompa ciepla przy bocznej scianie, przylacza przy bramie
hx,hy=HX(h['hp'][0]),HY(h['hp'][1])
if hk=='sg1': box(hx-.55,hx+.55,hy-.2,hy+.2,.12,1.1,'white',.03); box(hx-.6,hx+.6,hy-.25,hy+.25,0,.12,'conc'); cyl((hx,hy+.215,.6),(hx,hy+.2,.6),.38,'dark',24)
else: box(hx-.2,hx+.2,hy-.55,hy+.55,.12,1.1,'white',.03); box(hx-.25,hx+.25,hy-.6,hy+.6,0,.12,'conc'); cyl((hx-.215,hy,.6),(hx-.2,hy,.6),.38,'dark',24)
tag(True)
if not BD:
    box(1.9,2.4,.05,.3,0,1.15,'white',.01); box(1.2,1.7,.05,.3,0,.95,'white',.01)
    cyl((2.6,2.6,0),(2.6,2.6,.04),.32,'lid',24); cyl((WX1+1.6,2.4,0),(WX1+1.6,2.4,.04),.32,'conc',24)
else:
    zx=WK[1]+.7 if var=='B' else WK[0]-1.9
    box(zx,zx+.5,.05,.3,0,1.15,'white',.01); box(zx+.65,zx+1.15,.05,.3,0,.95,'white',.01); cyl((zx+.4,2.9,0),(zx+.4,2.9,.04),.32,'lid',24); cyl((zx+(2 if var=='B' else -2),3.0,0),(zx+(2 if var=='B' else -2),3.0,.04),.32,'conc',24)
# ---------- ogrodzenie
def slat(x0,x1,y,h=1.45,z=.12):
    n=9
    for i in range(n): zz=z+(h-z)*i/n; box(x0,x1,y-.012,y+.012,zz,zz+(h-z)/n*.78,'dark')
    k=max(1,round((x1-x0)/2))
    for i in range(k+1): xx=x0+(x1-x0)*i/k; box(xx-.03,xx+.03,y-.03,y+.03,0,h+.02,'dark')
def pil(x,lit=1):
    box(x-.21,x+.21,-.21,.21,0,1.6,'post',.008); box(x-.26,x+.26,-.26,.26,1.6,1.68,'cap',.01)
    if lit: box(x-.06,x+.06,-.27,-.21,1.18,1.36,'dark'); box(x-.05,x+.05,-.265,-.215,1.15,1.18,'lamp'); light((x,-.36,1.1),7)
if not BD:
    G0,G1,F0,F1=DRX0-.1,DRX1+.1,WX0+.02,WX1-.02
    if F0-G1<1.2: m_=(F0+G1)/2; pl=[G0-.21,m_,F1+.21]; op=[(G0,m_-.21),(m_+.21,F1)]
    else: pl=[G0-.21,G1+.21,F0-.21,F1+.21]; op=[(G0,G1),(F0,F1)]
    last=pl[-1]; k_=max(1,round((PW-last)/5.2)); allp=[0]+pl+[last+(PW-last)*i/k_ for i in range(1,k_+1)]
else:
    op=sorted([GT,WK]); pl=[op[0][0]-.21,(op[0][1]+op[1][0])/2,op[1][1]+.21]; op=[(op[0][0],pl[1]-.21),(pl[1]+.21,op[1][1])]
    fa=max(1,round(pl[0]/5.2)); fb=max(1,round((PW-pl[2])/5.2)); allp=([pl[0]*i/fa for i in range(fa)] if pl[0]>2.2 else [])+pl+([pl[2]+(PW-pl[2])*i/fb for i in range(1,fb+1)] if PW-pl[2]>2.2 else [])
    if pl[0]<=2.2: slat(0,pl[0]-.21,0)
    if PW-pl[2]<=2.2: slat(pl[2]+.21,PW,0)
for x in allp: pil(x)
for a,b in zip(allp,allp[1:]):
    a+=.21;b-=.21
    if b-a<.3: continue
    slat(a,b,0)
    if not any(abs(a-p)<.05 for p,q in op): box(a,b,-.12,.12,0,.12,'conc')
def side(p,q):
    p,q=Vector(p),Vector(q); L=(q-p).length; n=round(L/2.5); d=(q-p)/n
    for i in range(n+1): c=p+d*i; box(c.x-.03,c.x+.03,c.y-.03,c.y+.03,0,1.55,'dark')
    for i in range(8): z=.15+i*.19; cyl((p.x,p.y,z),(q.x,q.y,z),.011,'dark',5)
side((0,.2,0),(0,PD,0)); side((PW,.2,0),(PW,PD,0)); side((0,PD,0),(PW,PD,0))
BOL=((WX0-.3,2.2),(WX1+.3,2.2),(WX0-.3,DY-2),(WX1+.3,DY-2),(STr[1]+.3,STr[2]+.2),(STr[1]+.3,STr[3]-.2),(RTr[0]-.3,RTr[3]-.2),(13.0,29.6),(5,29.7),(26,22.6)) if not BD else ((WK[0]-.3 if var=='D' else WK[1]+.3,2.2),(E-1.7 if var=='B' else E-.35,DBY-1.2),(E-1.7 if var=='B' else E-.35,DBY+1.2),(E+.3 if var=='B' else E-.35,4.6),TT(STr[1]+.3,STr[2]+.2) if var=='B' else TT(RTr[0]-.3,RTr[3]-.2),(13.0,29.6),(5,29.7),(26,22.6) if var=='B' else (6,24))
for x,y in BOL:
    cyl((x,y,0),(x,y,.5),.035,'dark'); cyl((x,y,.42),(x,y,.48),.05,'lamp'); light((x,y,.55),6)
tag(False)
if BD:
    bpy.context.view_layer.update()
    for o in HOUSE:
        if o.parent is None: o.matrix_world=MT@o.matrix_world
if view=='glb': exec(open('/home/claude/r3d/glb.py').read()); sys.exit()
# ---------- swiatlo: 21 czerwca wieczor (azymut ok. 300, X wskazuje WSW=240, Y wskazuje SSE=150)
az,el={('A','lot'):(300,17),('A','ulica'):(292,20),('A','ogrod'):(228,48),('C','lot'):(118,42),('C','ulica'):(122,38),('C','ogrod'):(282,32),('B','lot'):(300,17),('B','ulica'):(78,27),('B','ogrod'):(228,48),('D','lot'):(118,42),('D','ulica'):(112,32),('D','ogrod'):(236,46)}[(var,view)]
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; N=w.node_tree.nodes; bg=N['Background']; sk=N.new('ShaderNodeTexSky')
yaw=math.radians({'A':150-az,'B':az-150,'C':330-az,'D':az-330}[var])   # kat od osi Y w strone X
types=[e.identifier for e in sk.bl_rna.properties['sky_type'].enum_items]; sk.sky_type='MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in types else types[-1]
sk.sun_disc=False; sk.sun_elevation=math.radians(el); sk.sun_rotation=yaw
w.node_tree.links.new(sk.outputs[0],bg.inputs[0]); bg.inputs[1].default_value={'lot':.13 if var in 'AB' else .2,'ogrod':.22,'ulica':.16}[view]; warm=el<25
s=bpy.data.lights.new('sun','SUN'); s.energy=4.2 if warm else 4.4; s.angle=math.radians(1.2); s.color=(1,.76,.53) if warm else (1,.94,.86); so=bpy.data.objects.new('sun',s); root.objects.link(so)
d=Vector((math.sin(yaw)*math.cos(math.radians(el)),math.cos(yaw)*math.cos(math.radians(el)),math.sin(math.radians(el)))); so.rotation_euler=d.to_track_quat('Z','Y').to_euler()
# ---------- kamera
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); root.objects.link(co); sc.camera=co
eye,tgt,cam.lens={'lot':((15.25,-33,38),(15.25,14.2,0),49),'ogrod':((33.5,41,20),(X1-6.5,17.5 if hk!='abakon' else 19,0),35),'ulica':((25.5,-12.5,4.6),((X0+X1)/2+.8,9.5,1.9),32)}[view]
if hk=='p14' and not BD and view!='lot': eye,tgt=((-9,-9.5,5.2),(9.5,10.5,2.2)) if view=='ulica' else ((-10,35,14),(12,14,1))
if BD: eye,tgt,cam.lens={'Blot':((15.25,-33,38),(15.25,14.2,0),49),'Dlot':((15.25,-33,38),(15.25,14.2,0),49),'Bogrod':((34.5,41,20),(14.5,16.5,0),35),'Dogrod':((-4.5,41,20),(16,16.5,0),35),'Bulica':((-7.5,-12.5,7.0),(11.5,11.5,.8),32),'Dulica':((38,-12.5,7.0),(19,11.5,.8),32)}[var+view]
eye,tgt=Vector(eye),Vector(tgt); co.location=eye; co.rotation_euler=(eye-tgt).to_track_quat('Z','Y').to_euler(); cam.clip_end=500
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=min(SPP,30); cy.use_adaptive_sampling=True; cy.adaptive_threshold=.08; cy.use_denoising=True; cy.max_bounces=5; cy.transparent_max_bounces=12; cy.sample_clamp_indirect=4; cy.use_light_tree=True
sc.render.resolution_x,sc.render.resolution_y=W,H; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure={'lot':.72 if var in 'AB' else .15,'ogrod':.25,'ulica':.62}[view]
sc.render.image_settings.file_format='PNG'; sc.render.filepath=OUT
from bpy_extras.object_utils import world_to_camera_view as wc
bpy.context.view_layer.update()
pts=dict(fl=(0,0,0),fr=(PW,0,0),bl=(0,PD,0),br=(PW,PD,0),garage=(*TT((HX(g0)+HX(g1))/2,GY),2.7),door=(*TT(DX,DY),2.7),taras=(*TT(tx,ty),1.0),szkl=(14.2,31.8,2.0),warz=(8.4,31.6,.5),drew=(3.2,31.6,2.2),pompa=(*TT(hx,hy),1.1),dach=(*TT((X0+X1)/2,(Y0+Y1)/2-1),6))
json.dump({k:(wc(sc,co,Vector(p)).x*W,(1-wc(sc,co,Vector(p)).y)*H) for k,p in pts.items()},open(OUT+'.json','w'))
bpy.ops.render.render(write_still=True)
if var in('A','C'):
    from PIL import Image,ImageOps
    ImageOps.mirror(Image.open(OUT)).save(OUT); d_=json.load(open(OUT+'.json')); json.dump({k:(W-x,y) for k,(x,y) in d_.items()},open(OUT+'.json','w'))
