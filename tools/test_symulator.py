"""Test strony /slonce/: test_symulator.py dist katalog_zrzutów"""
import sys,threading,http.server,functools
from playwright.sync_api import sync_playwright
D,out=sys.argv[1:3]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=D)); threading.Thread(target=srv.serve_forever,daemon=True).start(); A=f'http://127.0.0.1:{srv.server_port}/slonce/'
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    def nowa(w,h,q='',**k):
        g=b.new_context(viewport=dict(width=w,height=h),reduced_motion='reduce',**k).new_page(); g.set_default_timeout(120000); g.on('pageerror',lambda e:print('JS',e)); g.on('console',lambda m:m.type in('error','warning') and 'GPU stall' not in m.text and print(m.type,m.text[:300])); g.goto(A+q); g.wait_for_selector('[data-gotowe]'); g.wait_for_timeout(1200); return g
    ust=lambda g,i,v:(g.evaluate(f"(e=>{{e.value={v};e.dispatchEvent(new Event('input',{{bubbles:true}}))}})(document.querySelector('{i}'))"),g.wait_for_timeout(500))
    g=nowa(1360,900,'?dom=flix&u=A&godz=9.5'); g.screenshot(path=f'{out}/sy_k1.png',full_page=True); sc=g.locator('.syscena')
    g.click('[data-dom=abakon]'); g.click('[data-u=B]'); g.click('[data-dn="355"]'); g.click('[data-s=p]'); g.wait_for_timeout(900); sc.screenshot(path=f'{out}/sy_abakon.png')
    g.click('[data-dom=sg1]'); g.click('[data-u=D]'); g.click('[data-dn="172"]'); ust(g,'#sy-t',17); g.click('[data-k=blisko]'); g.wait_for_timeout(700); sc.screenshot(path=f'{out}/sy_sg1.png')
    g.click('[data-dom=vizja]'); g.click('[data-u=C]'); ust(g,'#sy-t',8); g.click('[data-k=gora]'); g.wait_for_timeout(700); sc.screenshot(path=f'{out}/sy_vizja.png')
    ust(g,'#sy-f',100); g.check('[data-o=zadaszenie]'); g.check('[data-o=dach]'); g.click('[data-k=skos]'); g.wait_for_timeout(700); sc.screenshot(path=f'{out}/sy_dach.png'); print(g.inner_text('[data-gran]'),'|',g.inner_text('[data-naj]'),'|',g.inner_text('[data-suma]'))
    t=g.inner_text('[data-godz]'); g.click('[data-graj]'); g.wait_for_timeout(2500); print('graj',t,'->',g.inner_text('[data-godz]')); g.click('[data-graj]'); d=g.inner_text('[data-data]'); g.click('[data-rok]'); g.wait_for_timeout(2500); print('rok',d,'->',g.inner_text('[data-data]')); g.click('[data-rok]'); print('poza ekran',g.evaluate('document.documentElement.scrollWidth-innerWidth'))
    g=nowa(1360,900,'?dom=flix&u=A&godz=9.5')
    for d in('sg1','abakon','flix','vizja'):
        g.click(f'[data-dom={d}]'); g.wait_for_timeout(1500); print(d,[x.replace('\n',' ') for x in g.locator('.sy4k').all_inner_texts()])
        for k in 'NESW': g.click(f'.systr [data-st={k}]'); g.wait_for_timeout(150); print('  ',k,g.inner_text('[data-front]'),'|',g.inner_text('[data-gran]') or 'z raportu '+(g.locator('.syust [aria-pressed=true]').inner_text()[:14]),'|',g.inner_text('[data-suma]'))
        g.locator('.sy4').screenshot(path=f'{out}/s4_{d}.png')
    g.click('.sy4k >> nth=3'); g.wait_for_timeout(900); g.screenshot(path=f'{out}/s4_w.png')
    g=nowa(390,844,'?dom=sg1&u=A&godz=11',has_touch=True,is_mobile=True); g.screenshot(path=f'{out}/sy_t.png',full_page=True); print('telefon poza ekran',g.evaluate('document.documentElement.scrollWidth-innerWidth')); b.close()
