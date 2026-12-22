import json,os,urllib.request,concurrent.futures as cf
H={'User-Agent':'dom-garwolin/1.0'}
def g(u): return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=120).read()
jobs=[]
for a in ['shrub_02','shrub_04','shrub_03','tree_small_02','jacaranda_tree','island_tree_02','outdoor_table_chair_set_01','covered_car','flower_gazania','grass_medium_01']:
    d=json.loads(g(f'https://api.polyhaven.com/files/{a}'))['blend']; r='1k' if '1k' in d else sorted(d)[0]; b=d[r]['blend']
    jobs.append((f'mod/{a}/{a}.blend',b['url'])); jobs+=[(f'mod/{a}/{k}',v['url']) for k,v in b['include'].items()]
def dl(j):
    p,u=j; os.makedirs(os.path.dirname(p),exist_ok=True)
    if not os.path.exists(p): open(p,'wb').write(g(u))
    return os.path.getsize(p)
with cf.ThreadPoolExecutor(8) as ex: print(sum(ex.map(dl,jobs))/1e6,'MB')
