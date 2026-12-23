"""Test animacji symulatora: test_animacja.py dist katalog_zrzutów"""
import sys,threading,http.server,functools
from playwright.sync_api import sync_playwright
D,out=sys.argv[1:3]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=D)); threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for n,w,h in(('k',1360,900),('t',390,844)):
        g=b.new_page(viewport=dict(width=w,height=h)); g.set_default_timeout(90000); g.on('pageerror',lambda e:print('JS',e)); g.goto(f'http://127.0.0.1:{srv.server_port}/slonce/?dzien=172'); g.wait_for_selector('[data-gotowe]')
        S=lambda:g.inner_text('[data-godz]')+' '+g.inner_text('[data-data]'); gra=lambda:g.locator('[data-graj].gra').count()
        g.click('[data-graj]'); g.wait_for_timeout(1200); a=S(); g.click('[data-dn="355"]'); g.wait_for_timeout(700); assert gra() and 'grudnia' in S(),S(); print(n,'zmiana pory w trakcie:',a,'->',S())
        g.click('[data-graj]'); assert not gra(); g.click('[data-tempo="2"]'); g.click('[data-auto]'); assert gra(); w_=[]
        for i in range(400):
            q=g.inner_text('[data-data]')
            if not w_ or w_[-1]!=q: w_.append(q); i==0 or len(w_)==2 and (g.wait_for_timeout(350),g.screenshot(path=f'{out}/an_{n}.png'))
            if len(w_)>=6: break
            g.wait_for_timeout(300)
        print(n,'automat:',' -> '.join(w_)); assert len(w_)>=5
        g.click('[data-auto]'); g.wait_for_timeout(300); assert gra(); print('po wyłączeniu automatu dzień gra dalej; poza ekran',g.evaluate('document.documentElement.scrollWidth-innerWidth')); g.click('[data-graj]'); g.click('[data-rok]'); g.wait_for_timeout(1200); a=S(); g.wait_for_timeout(1200); print(n,'rok:',a,'->',S())
    b.close()
