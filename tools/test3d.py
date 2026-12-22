"""Test okna 3D: otwiera model, przełącza warianty i godziny, zapisuje zrzuty. Użycie: test3d.py dist katalog_zrzutów [slug domu ...]"""
import sys,threading,http.server,functools
from playwright.sync_api import sync_playwright
D,out=sys.argv[1:3]; domy=sys.argv[3:] or ['dom-120']
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=D)); threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for n,(w,h) in dict(k=(1360,850),t=(390,844)).items():
        c=b.new_context(viewport=dict(width=w,height=h),reduced_motion='reduce'); g=c.new_page(); g.set_default_timeout(120000); g.on('pageerror',lambda e:print('JS',e)); g.on('console',lambda m:m.type in('error','warning') and 'GPU stall' not in m.text and print(m.type,m.text[:300]))
        for d in domy:
            g.goto(f'http://127.0.0.1:{srv.server_port}/domy/{d}/'); g.locator('#model').scroll_into_view_if_needed(); g.click('.o3start'); g.wait_for_selector('[data-gotowe]')
            for v,dz,cz in ([('A','lato','13'),('B','lato','18'),('C','rownonoc','10'),('D','zima','12')] if n=='k' else [('D','lato','21.25')]):
                g.click(f'.o3war [data-w={v}]'); g.click(f'[data-d={dz}]'); g.evaluate(f"(e=>{{e.value={cz};e.dispatchEvent(new Event('input',{{bubbles:true}}))}})(document.querySelector('.o3czas input'))"); g.wait_for_function("document.querySelector('.o3stan').textContent===''"); g.wait_for_timeout(300)
                g.locator('.o3' if n=='t' else '.o3scena').screenshot(path=f'{out}/3d_{n}_{d}_{v}.png'); print(n,d,v,g.inner_text('.o3sl'))
    b.close()
