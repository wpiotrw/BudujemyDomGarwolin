"""Zdjęcia wnętrz ze spaceru do obrazy/spacer_<dom>_<co>.jpg: python3 tools/spacer/zdjecia.py [dom ...] (najpierw npm run build)"""
import base64, subprocess, sys, time, json
from playwright.sync_api import sync_playwright as P
WSZ = '--wszystkie' in sys.argv; ID = [a for a in sys.argv[1:] if a[0] != '-'] or list(json.load(open('src/data/slonce-domy.json')))
s = subprocess.Popen(['python3', '-m', 'http.server', '8141', '-d', 'dist'], stdout=-3, stderr=-3); time.sleep(1)
with P() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    for d in ID:
        c = b.new_page(viewport={'width': 1366, 'height': 760}); er = []; c.on('pageerror', lambda e: er.append(str(e)[:200])); c.on('console', lambda m: er.append(m.text[:200]) if 'swiatlo' in m.text else 0)
        c.goto(f'http://localhost:8141/spacer/?dom={d}'); c.click('[data-start]'); c.wait_for_selector('[data-gotowe]', timeout=300000, state='attached')
        c.evaluate("const o=document.querySelector('[data-okno]');o.style.cssText='position:fixed;left:0;top:0;width:1280px;height:720px;max-height:none;z-index:999'"); c.wait_for_timeout(900)
        pk = c.evaluate("spacer.dom.pok.map(p=>[p.i,p.nazwa,p.z,p.rola])"); el = c.locator('.spplotno canvas')
        def zdj(i, n): open(n, 'wb').write(base64.b64decode(c.evaluate("i=>{spacer.zrzut(i);return document.querySelector('.spplotno canvas').toDataURL('image/jpeg',.9)}", i).split(',')[1]))
        n = lambda f: next((q[0] for q in pk if f(q)), None); sal = n(lambda q: q[2] == 'd' and ('dzienny' in q[1] or 'Salon' in q[1])); kuc = n(lambda q: 'Kuchnia' in q[1])
        for co, i in {'salon': sal, 'kuchnia': kuc, 'sypialnia': n(lambda q: q[3] == 'r'), 'dziecko': n(lambda q: q[3] == 'm')}.items():
            if i is not None: zdj(i, f'obrazy/spacer_{d}_{co}.jpg')
        if d == 'flix':  # ladniejszy kadr pokoju
            open(f'obrazy/spacer_{d}_dziecko.jpg', 'wb').write(base64.b64decode(c.evaluate("()=>{spacer.poz(12.6,3.45,-2.1,-.12);return document.querySelector('.spplotno canvas').toDataURL('image/jpeg',.9)}").split(',')[1]))
        if kuc is None:  # kuchnia w salonie: osobne ujecie
            open(f'obrazy/spacer_{d}_kuchnia.jpg', 'wb').write(base64.b64decode(c.evaluate("([x,y,a])=>{spacer.poz(x,y,a,-.12);return document.querySelector('.spplotno canvas').toDataURL('image/jpeg',.9)}", {'p14': [14.6, 4.7, 3.35], 'p21': [15.3, 8.7, 2.05]}[d]).split(',')[1]))
        for q in pk if WSZ else [q for q in pk if q[2] == 'gar']: zdj(q[0], f'/tmp/z/w_{d}_{q[0]:02d}.jpg')
        print(d, len(pk), 'pomieszczen', er or '', flush=True); c.close()
s.kill()
