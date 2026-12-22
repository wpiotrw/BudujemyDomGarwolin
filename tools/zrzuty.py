import sys,threading,http.server,functools
from playwright.sync_api import sync_playwright
D,out=sys.argv[1:3]; strony=sys.argv[3:]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=D)); threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch()
    for n,(w,h) in dict(k=(1360,850),t=(390,844)).items():
        c=b.new_context(viewport=dict(width=w,height=h),device_scale_factor=1,reduced_motion='reduce'); g=c.new_page(); g.on('pageerror',lambda e:print('JS',e)); g.on('console',lambda m:m.type=='error' and print('KONSOLA',m.text))
        for u in strony:
            g.goto(f'http://127.0.0.1:{srv.server_port}{u}'); g.wait_for_timeout(400)
            o=g.evaluate("document.documentElement.scrollWidth-innerWidth"); 
            if o>0: print('PRZEWIJANIE W BOK',n,u,o,g.evaluate("[...document.querySelectorAll('main *')].filter(e=>e.getBoundingClientRect().right>innerWidth+1&&!e.closest('.tw,.spis,.seg,.vt')).slice(0,5).map(e=>e.tagName+'.'+e.className)"))
            H_=g.evaluate("document.body.scrollHeight")
            for y in range(0,H_,h): g.evaluate(f"scrollTo(0,{y})"); g.wait_for_timeout(60)
            g.evaluate("scrollTo(0,0)"); g.wait_for_timeout(200)
            g.screenshot(path=f"{out}/{n}{u.replace('/','_')}.png",full_page=True)
    b.close()
