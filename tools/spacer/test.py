"""Test spaceru: python3 tools/spacer/test.py KATALOG [dom] – chodzenie, oprowadzanie, plan, wieczór, zmiana domu, telefon."""
import subprocess, sys, time
from playwright.sync_api import sync_playwright as P
K = sys.argv[1]; D = sys.argv[2] if len(sys.argv) > 2 else 'p1'; T = sys.argv[3:]
s = subprocess.Popen(['python3', '-m', 'http.server', '8142', '-d', 'dist'], stdout=-3, stderr=-3); time.sleep(1); U = 'http://localhost:8142'
def ok(n, w): print('OK  ' if w else 'BLAD', n, flush=True)
with P() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    for n, o in {'komputer': dict(viewport={'width': 1360, 'height': 860}), 'pion': dict(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True), 'poziom': dict(viewport={'width': 852, 'height': 393}, has_touch=True, is_mobile=True)}.items():
        if T and n not in T: continue
        c = b.new_context(**o).new_page(); er = []; c.on('pageerror', lambda e: er.append(str(e)[:200])); c.on('console', lambda m: er.append(m.text[:200]) if m.type in ('error', 'warning') and 'GL Driver' not in m.text else 0)
        c.goto(f'{U}/spacer/?dom={D}'); c.wait_for_timeout(400); c.screenshot(path=f'{K}/t_{n}_0.png'); c.click('[data-start]'); c.wait_for_selector('[data-gotowe]', timeout=300000, state='attached'); c.wait_for_timeout(1500)
        st = lambda: c.evaluate("spacer.stan"); a = st(); print(n, c.evaluate("['.spokno','.spplotno','.spplotno canvas'].map(q=>{const b=document.querySelector(q).getBoundingClientRect();return [b.top|0,b.height|0]})")); ok(n + ': napisy na przyciskach', c.evaluate("[...document.querySelectorAll('.sppasek button')].every(b=>b.scrollWidth<=b.clientWidth+1)")); c.screenshot(path=f'{K}/t_{n}_1.png')
        nr = c.evaluate("spacer.kolej[1]"); c.evaluate(f"document.querySelector('[data-lista] button[data-p=\"{nr}\"]').click()"); c.wait_for_function(f"spacer.stan.pokoj==={nr} && !spacer.stan.idzie", timeout=120000); ok(n + ': przejscie z listy do pokoju', True)
        q = st(); bx = c.locator('.spplotno').bounding_box(); X, Y = bx['x'] + bx['width'] * .5, bx['y'] + bx['height'] * .9; c.evaluate("document.querySelector('[data-okno]').scrollIntoView({block:'nearest'})"); bx = c.locator('.spplotno').bounding_box(); X, Y = bx['x'] + bx['width'] * .62, bx['y'] + bx['height'] * .86
        if n == 'komputer': c.mouse.move(X, Y - 200); c.mouse.down(); c.mouse.move(X - 160, Y - 200, steps=5); c.mouse.up(); c.wait_for_timeout(600); ok('komputer: rozgladanie mysza', abs(st()['a'] - q['a']) > .1); q = st(); c.keyboard.down('KeyS'); c.wait_for_timeout(1500); c.keyboard.up('KeyS'); w = st(); ok('komputer: klawisze', abs(w['x'] - q['x']) + abs(w['y'] - q['y']) > .05)
        else: c.touchscreen.tap(X, Y); c.wait_for_timeout(2500); w = st(); ok(n + ': dotkniecie podlogi', abs(w['x'] - q['x']) + abs(w['y'] - q['y']) > .05 or w['idzie']); ok(n + ': uchwyt widoczny', c.locator('[data-joy]').is_visible())
        c.click('[data-tryb=wieczor]'); c.evaluate(f"spacer.doPok({nr},true)"); c.wait_for_timeout(2500); c.evaluate("document.querySelector('[data-okno]').scrollIntoView({block:'nearest'})"); c.screenshot(path=f'{K}/t_{n}_2.png'); c.click('[data-tryb=dzien]')
        c.click('[data-opr]'); c.wait_for_timeout(1500); ok(n + ': oprowadzanie wlaczone', st()['oprow']); p0 = st()['pokoj']; c.wait_for_function(f"spacer.stan.pokoj!=={p0}", timeout=200000); ok(n + ': oprowadzanie zmienia pokoj', True); c.click('[data-opr]'); ok(n + ': zatrzymanie', not st()['oprow'])
        if n != 'komputer': c.evaluate("document.querySelector('[data-pelny]').click()"); c.wait_for_timeout(900); c.screenshot(path=f'{K}/t_{n}_3.png'); c.evaluate("document.querySelector('[data-pelny]').click()")
        c.evaluate("document.querySelector('[data-mapa]').scrollIntoView({block:'start'})"); c.wait_for_timeout(500); c.screenshot(path=f'{K}/t_{n}_4.png'); ok(n + ': bez bledow ' + str(er[:3]), not er); ok(n + ': szerokosc', c.evaluate("document.documentElement.scrollWidth<=innerWidth")); c.close()
s.kill()
