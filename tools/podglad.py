"""Składa dist/ w jeden plik index.html z przełączaniem stron po adresie #nazwa (podgląd jako artefakt)."""
import glob,os,re,shutil,json
from bs4 import BeautifulSoup as B
D,O='dist','podglad'; shutil.rmtree(O,ignore_errors=True); os.makedirs(O+'/img'); shutil.copytree(D+'/fonts',O+'/fonts')
key=lambda u:(u.strip('/').replace('/','-') or 'start')
P={}
for f in sorted(glob.glob(D+'/**/index.html',recursive=True)): P['/'+os.path.relpath(f,D)[:-10]]=B(open(f).read(),'lxml')
used=set()
def link(h):
    p,_,a=h.partition('#'); return '#'+key(p)+('--'+a if a else '')
def fix(r,u):
    for s in r.select('source'): s.unwrap()
    for t in r.select('picture'): t.unwrap()
    for i in r.select('img[srcset]'):
        n=re.sub(r'-\d+\.webp$','',i['src']); big=i['src']
        if 'nowe_' in n: i['srcset']=i['srcset'].replace('/img/','img/'); used.add(n+'-800.webp')
        else: del i['srcset']; del i['sizes']
        i['src']=big[1:]; used.add(big)
    for b in r.select('[data-src]'): used.add(b['data-src']); b['data-src']=b['data-src'][1:]
    for a in r.select('a[href]'):
        h=a['href']
        if h.startswith('#'): a['data-id']=h[1:]; a['href']='#'+key(u)+'--'+h[1:]
        elif h.startswith('/'): a['href']=link(h)
    return r
base=P['/']; css=glob.glob(D+'/_astro/*.css'); assert len(css)==1
open(O+'/portal.css','w').write(open(css[0]).read().replace('/fonts/','fonts/'))
tpl=''
for u,p in P.items():
    m=fix(p.find('main'),u); tpl+=f'<template data-k="{key(u)}" data-t="{p.title.string}">{m.decode_contents()}</template>\n'
b=base.body; mainempty=b.find('main'); mainempty.clear(); fix(b,'/')
for s in b.select('script'): s.decompose()
sz=[{**x,'u':link(x['u'])} for x in json.load(open(D+'/szukaj.json'))]; json.dump(sz,open(O+'/szukaj.json','w'),ensure_ascii=False)
js=open(D+'/portal.js').read(); open(O+'/portal.js','w').write(js)
R='''<script>window.SZUKAJ='szukaj.json';(()=>{const m=document.querySelector('main'),T={};document.querySelectorAll('template[data-k]').forEach(t=>T[t.dataset.k]=t);let tu='';
window.idz=()=>{let h=decodeURIComponent(location.hash.slice(1))||'start',[k,id]=h.split('--');if(!T[k]){k='start';id=''}
if(k!==tu){tu=k;m.replaceChildren(T[k].content.cloneNode(true));document.title=T[k].dataset.t;const g=k.split('-')[0];document.querySelectorAll('.glowne .poz>a,.dol a').forEach(a=>{const c=a.hash.slice(1);a.classList.toggle('tu',c===k||(c!=='start'&&(k.startsWith(c+'-')||(c==='dzialki'&&k==='plan-miejscowy'))))});window.portalStrona&&portalStrona();if(!id)scrollTo({top:0,behavior:'instant'})}
if(id){const e=document.getElementById(id);e&&e.scrollIntoView({behavior:'instant'})}else scrollTo({top:0,behavior:'instant'})};addEventListener('hashchange',idz);idz()})()</script>
<script src="portal.js"></script>'''
html=f'''<!DOCTYPE html>
<html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Portal – Dom w Garwolinie</title>
<meta name="claude:search" content="Podgląd portalu o budowie domu parterowego w Garwolinie. Strona startowa z dużą wizualizacją, porównanie czterech domów i dwóch działek, media, technologia, koszty i formalności krok po kroku. Zawiera galerie wizualizacji, tabele i wyszukiwarkę; ma ciemnozielone nagłówki i białe tło.">
<link rel="stylesheet" href="portal.css"></head><body>{b.decode_contents()}
{tpl}{R}</body></html>'''
open(O+'/index.html','w').write(html)
for u in used: shutil.copy(D+u,O+u)
print(len(P),'stron,',len(used),'obrazów',round(len(html)/1e6,2),'MB')
# krótkie nazwy plików obrazów w podglądzie
os.makedirs(O+'/i'); h=open(O+'/index.html').read()
for k,u in enumerate(sorted(used,key=len,reverse=True),1): h=h.replace(u[1:],f'i/{k}.webp'); shutil.move(O+u,f'{O}/i/{k}.webp')
assert 'img/' not in re.sub(r'https?://\S+','',h); open(O+'/index.html','w').write(h); shutil.rmtree(O+'/img')
