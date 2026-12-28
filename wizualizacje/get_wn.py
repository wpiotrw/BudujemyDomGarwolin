"""Pobiera modele i niebo do wnetrz (Poly Haven, licencja CC0): python3 get_wn.py KATALOG"""
import json,os,sys,urllib.request,concurrent.futures as cf
os.chdir(sys.argv[1]); H={'User-Agent':'dom-garwolin/1.0'}
def g(u): return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=180).read()
jobs=[]
for a in ['modern_arm_chair_01','ceramic_vase_01','ceramic_vase_02','ceramic_vase_04','potted_plant_01','potted_plant_02','potted_plant_04','decorative_book_set_01','wooden_bowl_01','wicker_basket_01','tea_set_01','book_encyclopedia_set_01']:
    d=json.loads(g(f'https://api.polyhaven.com/files/{a}'))['blend']; r='1k' if '1k' in d else sorted(d)[0]; b=d[r]['blend']
    jobs.append((f'mod/{a}/{a}.blend',b['url'])); jobs+=[(f'mod/{a}/{k}',v['url']) for k,v in b['include'].items()]
for a in ['suburban_garden']:
    try: jobs.append((f'mod/{a}.hdr',json.loads(g(f'https://api.polyhaven.com/files/{a}'))['hdri']['2k']['hdr']['url']))
    except Exception as e: print(a,e)
def dl(j):
    p,u=j; os.makedirs(os.path.dirname(p),exist_ok=True)
    if not os.path.exists(p): open(p,'wb').write(g(u))
    return os.path.getsize(p)
with cf.ThreadPoolExecutor(8) as ex: print(len(jobs),sum(ex.map(dl,jobs))/1e6,'MB')
