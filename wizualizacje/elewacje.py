"""Wyglad elewacji wg wizualizacji i elewacji producentow (obejrzane 27.12.2026). Uklad jak w houses_data.py.
pan: (os, linia, zwrot, od, do, z0, z1, material); kominy: (rodzaj, x, y): 'm' = murowany, 'c' = ciemny, 'r' = rura; ramy/drzwi/brama/podb: material; blacha: dach na rabek"""
A = dict(ramy='frame', drzwi='dark', brama='garage', podb='white', blacha=False, pan=[], kominy=[], bel=[])
def E(**k): return {**A, **k}
_al = [('y', 14.9, 1, 2.45, 4.77, 0, 2.55, 'beton'), ('y', 14.9, 1, 10.75, 12.6, 0, 2.55, 'beton'), ('x', 6.9, -1, .3, 3.8, 0, 2.5, 'beton'), ('y', 0, -1, 7.0, 14.6, 0, 2.5, 'beton'), ('y', 7.1, -1, 1.6, 2.6, 0, 2.5, 'wood')]
_ab = [(8.77, 11.5, 14.91, 15.88, 2.55, 2.95, 'plaster'), (4.79, 5.09, .36, 4.88, 2.6, 2.93, 'plaster'), (5.10, 6.88, .02, .34, 2.6, 2.93, 'plaster'), (4.78, 5.10, .01, .35, -.3, 2.94, 'plaster')] + [(5.1, 6.88, .8 + i * .62, .9 + i * .62, 2.72, 2.9, 'wood') for i in range(7)]
_ak = [('m', 5.4, 12.4), ('m', 11.7, 7.4)]
_ko = [('x', 15, 1, 6.6, 9.1, 0, 2.55, 'wood')]
ELEW = {
 'sg1': E(podb='wood', kominy=[('r', 1.9, 8.6), ('r', 7.9, 5.2), ('r', 12.3, 5.2)]),
 'abakon': E(podb='wood', brama='wood', kominy=[('m', 6.9, 8.6)]),
 'flix': E(drzwi='door', kominy=[('r', 4.4, 3.4), ('r', 8.0, 4.9), ('r', 11.4, 6.6)], pan=[('y', 8.72, 1, 8.95, 10.65, .9, 2.3, 'beige'), ('y', 8.72, 1, 16.2, 16.95, 0, 2.95, 'braz'), ('x', 0, -1, 5.35, 6.7, 0, 2.3, 'beige'), ('y', 0, -1, 9.4, 11.0, .9, 2.3, 'beige'), ('y', 0, -1, 3.65, 4.5, 0, 2.3, 'braz')]),
 'vizja': E(podb='wood', brama='dark', kominy=[('r', 8.4, 5.0)], pan=[('y', 10.45, 1, 3.0, 6.3, .9, 2.2, 'graf'), ('y', 0, -1, 0, 6.05, 0, 2.3, 'graf'), ('x', 0, -1, 0, 3.7, 0, 2.3, 'graf')]),
 'p1': E(brama='garage', kominy=[('c', 5.6, 6.2), ('c', 9.9, 6.6)], pan=[('y', 14.85, 1, 9.56, 16.48, 0, 3.15, 'graf'), ('x', 9.56, -1, 11.03, 14.85, 0, 3.15, 'graf'), ('x', 16.48, 1, 11.03, 14.85, 0, 3.15, 'graf'), ('y', 0, -1, .5, 16.0, 0, 2.85, 'wood')]),
 'p2': E(ramy='ramad', podb='wood', kominy=[('c', 5.9, 9.9), ('c', 8.6, 12.9)], pan=[('y', 21.4, 1, 7.74, 14.16, 0, 3.13, 'wood'), ('x', 7.74, -1, 15.18, 21.4, 0, 3.13, 'wood'), ('x', 14.16, 1, 15.3, 21.4, 0, 3.13, 'wood'), ('y', 4.16, -1, 0, 5.52, 0, 3.0, 'wood'), ('x', 5.52, -1, 0, 4.16, 0, 3.0, 'wood')],
          bel=[(5.3, 7.74, 15.95, 18.6, 2.62, 2.82, 'wood'), (5.3, 5.46, 18.44, 18.6, -.3, 2.62, 'wood')]),
 'p13': E(ramy='ramad', kominy=[('c', 8.7, 6.0)], pan=[('y', 8.08, 1, .45, 7.95, 0, 3.0, 'wood'), ('x', 3.86, -1, 0, 2.5, 0, 3.0, 'wood'), ('y', 2.5, -1, .4, 3.86, 0, 3.0, 'wood'), ('y', 0, -1, 3.95, 16.9, 0, 2.4, 'wood')]),
 'p14': E(blacha=True, kominy=[('c', 15.2, 5.5), ('c', 8.4, 5.9)], pan=[('y', 9.0, 1, 3.1, 11.0, 0, 2.45, 'wood'), ('y', 0, -1, 3.1, 9.67, 0, 2.45, 'wood'), ('x', 16.08, 1, .5, 8.5, 0, 3.13, 'wood')]),
 'p21': E(ramy='ramad', blacha=True, kominy=[('c', 11.6, 6.6), ('r', 2.4, 9.0)], pan=[('y', 14.18, 1, 4.5, 10.34, 0, 2.95, 'stone'), ('x', 0, -1, 2.6, 11.6, 0, 2.4, 'stone')]),
 'alok': E(ramy='ramad', drzwi='doorw', pan=_al + _ko, bel=_ab, kominy=_ak), 'alokg': E(ramy='ramad', drzwi='doorw', pan=_al, bel=_ab, kominy=_ak), 'alokw': E(ramy='ramad', drzwi='doorw', pan=_al + _ko, bel=_ab, kominy=_ak),
 'domena': E(ramy='ramad', drzwi='doorw', brama='wood', kominy=[('c', 6.9, 4.4), ('c', 16.4, 4.6)], pan=[('y', 12.06, 1, 4.49, 7.65, 0, 3.0, 'wood'), ('x', 7.65, -1, 12.06, 12.98, 0, 3.0, 'stone'), ('y', 12.98, 1, 7.65, 15.19, 0, 2.6, 'stone'), ('y', 12.98, 1, 10.46, 12.35, .9, 2.3, 'wood2'), ('y', 0, -1, 9.35, 12.25, .9, 2.3, 'wood'), ('y', 3.3, -1, 0, 6.39, 0, 3.0, 'stone'), ('x', 6.39, -1, 0, 3.3, 0, 3.0, 'stone'), ('x', 0, -1, 3.3, 4.85, 0, 2.6, 'stone'), ('y', 12.06, 1, 6.4, 6.72, .05, 2.15, 'dark2')]),
}
