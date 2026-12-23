"""Kontrola po budowie: 1) cala tresc starej strony jest w portalu, 2) odsylacze i obrazy istnieja, 3) brak danych osobowych.
Uzycie: python3 tools/kontrola.py STARY.html [dist]"""
import sys,re,os,json,glob
from bs4 import BeautifulSoup as B
old=sys.argv[1]; D=sys.argv[2] if len(sys.argv)>2 else 'dist'
norm=lambda t:re.sub(r'[\s\u00a0]+','',t).lower()
P={f:B(open(f).read(),'lxml') for f in glob.glob(D+'/**/*.html',recursive=True)}
al='|'.join(norm(p.get_text(' ')) for p in P.values())
s=B(open(old).read(),'lxml')
for x in s.select('.subnav,.side,script,style'): x.decompose()
bl=[];SEL='p,li,td,th,dt,dd,figcaption,h1,h2,h3,h4,summary,strong'
for e in s.find('main').select(SEL)+s.select('footer.sitefoot p'):
    if e.select_one('p,li,td') and e.name in('td','li','dd'): pass
    t=norm(e.get_text(' '))
    if t and t not in al: bl.append((e.name,e.get_text(' ',strip=True)[:230]))
n=len(s.find('main').select(SEL)); print(f'Bloki tekstu: {n}, nieodnalezione: {len(bl)}')
for b in dict.fromkeys(bl): print('  -',*b)
im={re.sub(r'\.\w+$','',os.path.basename(i['src'])) for i in s.select('main img[src]')}
ni={re.sub(r'-\d+\.\w+$','',os.path.basename(i['src'])) for p in P.values() for i in p.select('img[src]')}
print('Obrazy stare:',len(im),'brakuje:',sorted(im-ni))
ln=lambda q:{a['href'] for a in q if a.get('href','').startswith('http')}
print('Odsylacze zewnetrzne brakujace:',sorted(ln(s.select('main a'))-set().union(*[ln(p.select('a')) for p in P.values()])))
err=0
for f,p in P.items():
    ids=[e['id'] for e in p.select('[id]')]
    if len(ids)!=len(set(ids)): print('Powtorzone id',f,{i for i in ids if ids.count(i)>1}); err+=1
    for a in p.select('a[href],source[srcset],img[src],[data-src]'):
        for h in [a.get('href'),a.get('src'),a.get('data-src')]+[x.split()[0] for x in (a.get('srcset') or '').split(',') if x.strip()]:
            if not h or h.startswith(('http','mailto','data:')): continue
            path,_,an=h.partition('#'); path=path.partition('?')[0]; t=f if not path else D+path+('index.html' if path.endswith('/') else '')
            if not os.path.exists(t): print('BRAK',f,h); err+=1
            elif an and not P[t].find(id=an): print('BRAK KOTWICY',f,h); err+=1
print('Bledy odsylaczy:',err)
for f,p in P.items():
    for h in p.select('[hidden]'):
        if h.get('data-vp') not in('B','D') and not set(h.get('class') or [])&{'o3narz','o3kom','o3ster'}: print('UKRYTE',f,h.name,h.get('class')); err+=1
for w in ('APN','pensj','zarob',' żona ',' żony ','22 000','przychodu JDG'):
    for f,p in P.items():
        for m in re.finditer(w,p.get_text(' ')): print('OSOBOWE?',w,f,p.get_text(' ')[max(0,m.start()-50):m.end()+40].replace('\n',' '))
