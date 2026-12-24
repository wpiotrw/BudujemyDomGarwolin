"""Zrzuty i kontrola układu na małych ekranach: python3 tools/test_mobile.py dist KATALOG [strona ...]
Sprawdza: wychodzenie poza ekran, za małe przyciski, zachodzenie na siebie elementów stałych i przycisków, udział pasków w ekranie."""
import subprocess, sys, time
from playwright.sync_api import sync_playwright as P
D, K = sys.argv[1:3]; ST = sys.argv[3:] or ['', 'domy', 'domy/dom-126', 'domy/p14', 'slonce', 'dzialki', 'dzialki/2221', 'media', 'technologia', 'koszty', 'krok-po-kroku', 'plan-miejscowy', 'informacje']
EKR = {'pion': (390, 844), 'maly': (360, 640), 'poziom': (852, 393), 'tablet': (768, 1024)}
JS = """() => { const W = innerWidth, H = innerHeight, vis = e => { const s = getComputedStyle(e), r = e.getBoundingClientRect(); return s.visibility !== 'hidden' && s.display !== 'none' && r.width > 1 && r.height > 1 };
 const out = [...document.querySelectorAll('main *, header *')].filter(e => vis(e) && e.getBoundingClientRect().right > W + 2 && !e.closest('.tw,.seg,.vt,.spis,svg,.o3plotno,.syplotno,.skok') ).slice(0, 4).map(e => e.tagName + '.' + e.className);
 const male = [...document.querySelectorAll('main button, main select, main a.guz, .dol > *, header button')].filter(e => vis(e) && e.getBoundingClientRect().height < 40).map(e => (e.textContent || e.ariaLabel || '').trim().slice(0, 18)); 
 const st = [...document.querySelectorAll('body *')].filter(e => vis(e) && ['fixed', 'sticky'].includes(getComputedStyle(e).position) && !e.closest('dialog')).map(e => [e.className || e.tagName, Math.round(e.getBoundingClientRect().height), getComputedStyle(e).position]);
 const el = [...document.querySelectorAll('main button, main select, main input, main a.guz, .syzegar, .o3stan, .o3kom')].filter(vis), n = [];
 for (let i = 0; i < el.length; i++) for (let j = i + 1; j < el.length; j++) { if (el[i].contains(el[j]) || el[j].contains(el[i])) continue; const a = el[i].getBoundingClientRect(), b = el[j].getBoundingClientRect(); if (Math.min(a.right, b.right) - Math.max(a.left, b.left) > 3 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 3) n.push((el[i].className || el[i].textContent.trim()).slice(0, 20) + ' x ' + (el[j].className || el[j].textContent.trim()).slice(0, 20)) }
 return { poza: document.documentElement.scrollWidth - W, out, male: [...new Set(male)].slice(0, 8), stale: st, nachodza: [...new Set(n)].slice(0, 6) } }"""
s = subprocess.Popen(['python3', '-m', 'http.server', '8130', '-d', D], stdout=-3, stderr=-3); time.sleep(1)
with P() as p:
    b = p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    for n, (w, h) in EKR.items():
        c = b.new_context(viewport={'width': w, 'height': h}, has_touch=True, is_mobile=True, device_scale_factor=1).new_page(); er = []; c.on('pageerror', lambda e: er.append(str(e)))
        for u in ST:
            c.goto(f'http://localhost:8130/{u}' + ('/' if u else '')); c.wait_for_timeout(1500 if u == 'slonce' else 400); r = c.evaluate(JS)
            print(n, u or 'start', {k: v for k, v in r.items() if v}, er or ''); er.clear(); f = u.replace('/', '-') or 'start'
            c.screenshot(path=f'{K}/mob_{n}_{f}_0.png')
            for i in (1, 2, 3): c.evaluate(f'scrollTo({{top:{i}*innerHeight*.8,behavior:"instant"}})'); c.wait_for_timeout(250); c.screenshot(path=f'{K}/mob_{n}_{f}_{i}.png')
s.kill()
