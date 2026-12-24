"""Podpisy na mapie polozenia, rysunku mediow i profilu terenu. Podklady: wizualizacje/podklady/, wynik: obrazy/. Potem: rm public/img/<nazwa>-* i node tools/obrazy.mjs"""
import base64, cv2, numpy as np, cairosvg
P, O = 'wizualizacje/podklady/', 'obrazy/'
def zapisz(im, svg, nazwa, skala=1):
    h, w = im.shape[:2]; im = cv2.resize(im, None, fx=skala, fy=skala, interpolation=cv2.INTER_LANCZOS4) if skala != 1 else im
    b = base64.b64encode(cv2.imencode('.png', im)[1]).decode()
    png = cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w*skala}" height="{h*skala}"><image width="{w}" height="{h}" xlink:href="data:image/png;base64,{b}"/>{svg}</svg>'.encode())
    cv2.imwrite(O + nazwa, cv2.imdecode(np.frombuffer(png, np.uint8), 1), [1, 92])
def podz(im, y0, y1, x0, x1, ile):  # matplotlib przedluzyl konce linii podzialki; przycinamy do wlasciwej dlugosci
    for a, b in ((x0 - 1, x0 + ile), (x1 - ile + 1, x1 + 2)): im[y0 - 2:y1 + 3, a:b] = im[y0 - 4:y0 - 3, a:b]
def t(x, y, s, r=13, k='#222', g='normal', a='start', f='DejaVu Sans'): return f'<text x="{x}" y="{y}" font-family="{f}" font-size="{r}" font-weight="{g}" fill="{k}" text-anchor="{a}">{s}</text>'
# 1. mapa polozenia
im = cv2.imread(P + 'locator.jpg'); podz(im, 639, 646, 36, 209, 3); podz(im, 639, 646, 728, 817, 3); im[:, 679:697] = 255; im[:, 1372:] = 255
def tab(x, y, kat, l1, l2, w, h=42): return f'<g transform="translate({x} {y}) rotate({kat})"><rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="6" fill="#ffd60a" stroke="#1a1a1a" stroke-width=".8"/>{t(0, -4, l1, 14.5, "#111", "bold", "middle")}{t(0, 14, l2, 13, "#111", "normal", "middle")}</g>'
s = tab(868, 296, -29.6, 'ul. Brzozowa (pas trawy)', 'wjazd do 2221', 222) + tab(1128, 588, -29.4, 'ul. Świerkowa (pas trawy)', 'wjazd do 2224', 230) + tab(1288, 366, 59.6, 'ul. Świerkowa', 'urządzona jezdnia', 150)
b = 'font-family="DejaVu Sans" font-size="15" text-anchor="middle"'
s += f'<g transform="translate(1271 135) rotate(-29.6)"><rect x="-39" y="-10" width="78" height="20" fill="#fff" rx="2"/><text {b} y="5" fill="#222">Brzozowa</text></g><path d="M678 5V677M698.5 5V677M1370.5 5V677" stroke="#000" stroke-width="1.2"/>'
zapisz(im[:, :1377], s, 'locator.jpg', 2)
# 2. media: stare, nachodzace na siebie dlugosci zastapione tabelka (wartosci z tabeli w src/tresc/gesut.html)
im = cv2.imread(P + 'gesut_media.jpg'); podz(im, 707, 713, 52, 125, 2); podz(im, 724, 729, 1010, 1101, 2); R = [(441, 290, 481, 309), (416, 305, 489, 330), (411, 320, 470, 341), (1541, 395, 1580, 416), (1510, 412, 1550, 433), (1463, 441, 1529, 462), (1438, 455, 1500, 477), (1398, 474, 1433, 496), (1350, 501, 1383, 524)]
m = np.zeros(im.shape[:2], bool)
for a, c, d, e in R: m[c:e, a:d] = True
# pod liczbami odtwarzamy pas trawy (kolor i siatka kropek) oraz linie przylaczy
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); zi = cv2.inRange(hsv, (35, 90, 60), (62, 255, 170)); zi[m] = 0
n, _, st, ce = cv2.connectedComponentsWithStats(zi); dots = [tuple(c) for c, q in zip(ce[1:], st[1:]) if 5 <= q[4] <= 22 and q[2] <= 5 and q[3] <= 5]
from collections import Counter
D = np.array(dots); K = 10.55
v = [(b - a) for a in D[::3] for b in D[(abs(D - a).max(1) < 13) & (abs(D - a).min(1) > 8)]]; K = float(np.median(np.abs(v))) if v else K; print('kropki', len(D), 'siatka', K)
nowe = []
for a, c, d, e in R:
    im[c:e, a:d] = (207, 236, 220)
    for x, y in D[(abs(D[:, 0] - (a + d) / 2) < 90) & (abs(D[:, 1] - (c + e) / 2) < 60)]:
        for p in range(-9, 10):
            for q in range(-9, 10):
                X, Y = x + (p + q) * K, y + (p - q) * K
                if a <= X < d and c <= Y < e and all(abs(X - u) + abs(Y - w) > 9 for u, w in nowe): nowe.append((X, Y))
def ln(k, x1, y1, x2, y2, dash='', w=2.4): return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{k}" stroke-width="{w}" fill="none"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>'
BR, NI, CZ, ZO = '#6d4c41', '#1e7fd9', '#d93030', '#cdab13'; q = '10 4'
odt = '<clipPath id="k">' + ''.join(f'<rect x="{a}" y="{c}" width="{d-a}" height="{e-c}"/>' for a, c, d, e in R) + '</clipPath><g clip-path="url(#k)">' + ''.join(f'<circle cx="{x}" cy="{y}" r="1.7" fill="#5a8a46"/>' for x, y in nowe)
odt += '<path d="M400 370.5L527 298.7V380H400z" fill="#f5f5f1"/>' + ln('#444', 400, 370.3, 527, 298.7, '', 1.2) + ln(BR, 362.5, 358, 479, 292, q) + ln(BR, 479, 292, 545, 254.6, q) + ln(NI, 363.5, 363, 480, 296.7, q) + ln(CZ, 337.5, 387.5, 490, 303.5, q)
odt += ln(ZO, 1350, 512, 1412.5, 476, q) + ln(ZO, 1412.5, 476, 1521, 415) + ln(ZO, 1521, 415, 1513, 400) + ln(NI, 1349, 521, 1427.5, 477.5, q) + ln(NI, 1427.5, 477.5, 1597, 380) + ln(BR, 1350, 526, 1431, 482.5, q) + ln(BR, 1431, 482.5, 1550, 416) + ln(CZ, 1391, 464, 1418, 521, q) + ln(CZ, 1343, 492, 1367, 541, q) + '</g>'
im[500:530, 940:968] = 255; im[505:526, 970:1024] = im[540, 990]
KOL = [('prąd', '#c62828'), ('gaz', '#a88700'), ('woda', '#1769c0'), ('kanalizacja', '#5d4037')]; I = 'Inter'
def tabelka(x, y, w):
    o = f'<rect x="{x}" y="{y}" width="318" height="78" rx="6" fill="#fff" stroke="#555"/>' + t(x + 10, y + 19, 'Przyłącza', 13, '#222', '600', f=I)
    X = [x + 118, x + 168, x + 220, x + 278]
    for q, (n, k) in zip(X, KOL): o += t(q, y + 19, n, 12.5, k, '700', 'middle', I)
    for j, (n, v) in enumerate(w):
        o += t(x + 10, y + 43 + 23 * j, n, 13, '#222', '600', f=I) + ''.join(t(q, y + 43 + 23 * j, f'{z} m', 13.5, k, '600', 'middle', I) for q, z, (_, k) in zip(X, v, KOL))
    return o
def jezdnia(x, y): return f'<rect x="{x-62}" y="{y-41}" width="124" height="82" rx="6" fill="#fff" stroke="#777"/>' + ''.join(t(x, y - 20 + 19 * i, z, 13.5, '#222', '600', 'middle', I) for i, z in enumerate(['ul. Świerkowa', '(2235)', 'istniejąca', 'jezdnia']))
s = odt + tabelka(27, 116, [('● A', (39, 9, 42, 44)), ('■ B', (45, 9, 50, 52))]) + tabelka(1545, 556 + 20, [('● C', (7, 21, 41, 28)), ('■ D', (7, 27, 49, 36))]) + jezdnia(766, 586) + jezdnia(1590, 156)
s += t(982, 521, 'dz. 2225', 15.5, '#444', f=I) + t(1374, 489, 'C', 17, '#000', '700', f=I) + t(1320, 520, 'D', 17, '#000', '700', f=I) + '<path d="M969 84V700" stroke="#222" stroke-width="1.6"/>'
zapisz(im, s, 'gesut_media.jpg')
# 3. teren: podpis skrzyzowania miesci sie w ramce
im = cv2.imread(P + 'teren.jpg'); podz(im, 764, 771, 45, 124, 3); im[533:563, 1282:1535] = 255; im[533:563, 1463:1535] = 255
s = '<path d="M1293.5 533V563M1377 533V563" stroke="#ddd"/><path d="M1460.3 530V566" stroke="#000" stroke-width="1.2"/>' + t(1452, 544, 'skrzyżowanie z ul. Świerkową (2235)', 12.2, '#000', a='end') + t(1452, 560, 'teren ≈ 145,0', 12.2, '#000', a='end')
zapisz(im, s, 'teren.jpg')
