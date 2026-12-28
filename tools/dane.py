"""Z wizualizacje/houses_data.py tworzy src/data/rzuty.json i src/data/slonce-domy.json; sprawdza sumy powierzchni."""
import json,os,sys
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,K+'/wizualizacje')
from houses_data import HOUSES
rz={}; sl={}; SUMY=dict(sg1=144.62,abakon=161.45,flix=122.73,vizja=126.89,p1=174.58,p2=193.15,p13=151.68,p14=119.14,p21=174.16,alok=143.6,alokg=175.79,alokw=174.92,domena=166.99,domena163=169.56)
for k,h in HOUSES.items():
    R=[]; ost=None
    for n,a,x0,y0,x1,y1,z in h['rooms']:
        nr,_,nm=n.partition(' '); nr=nr.rstrip('.'); r=[round(v,2) for v in(x0,y0,x1,y1)]
        q=next((q for q in R if q['nr']==nr and (not a or not q['m2'])),None)
        if q: q['r'].append(r); q['m2']=q['m2'] or a
        else: R.append(dict(nr=nr,n=nm.replace('Pom. gosp.','Pomieszczenie gospodarcze'),m2=a,z=z,r=[r]))
    s=round(sum(float(q['m2'].replace(',','.')) for q in R),2); ok=SUMY[k] is None or abs(s-SUMY[k])<.02; print(k,s,'zgodna' if ok else f'NIEZGODNA z {SUMY[k]}')
    ot=[o for o in h['openings'] if o['kind']!='wood']
    rz[k]=dict(W=h['W'],D=h['D'],s=[w['poly'] for w in h['walls']],o=[[o['face'],o['val'],o['a'],o['b'],o['kind']] for o in ot],w=h['entrance'],g=h['garage_door'],p=R)
    d=[]
    for r in h['roofs']:
        if r['type']=='hip': d.append([*r['rect'],r['eave'],r['pitch'],r['ov']])
        if r['type']=='gable': d.append([*r['rect'],r['eave'],r['pitch'],r['ov'],r['axis']])
        if r['type']=='slab': d.append([*r['rect'],r['z'],r['th'],0,'f'])
    sl[k]=dict(W=h['W'],D=h['D'],s=[[w['h'],w['poly']] for w in h['walls']],d=d,o=[[o['face'],o['val'],o['a'],o['b'],o['sill'],o['h'],{'garagewood':'garage'}.get(o['kind'],o['kind']),o['out']] for o in ot],t=[h['rear_terrace'],h['side_terrace']],c=h.get('covered'),n=h.get('posts') or [],w=h['entrance'],p=R,**({'mx':3} if k=='alokw' else {}),**({'tn':h['terrace_names']} if 'terrace_names' in h else {}))
for f,o in(('rzuty',rz),('slonce-domy',sl)): json.dump(o,open(f'{K}/src/data/{f}.json','w'),ensure_ascii=False,separators=(',',':'))
