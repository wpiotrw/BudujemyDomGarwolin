"""House data in plan coordinates: x -> right, y -> towards FRONT (entrance/garage side).
Front face = max y. Garage on +x side (right when viewed from the street).
Values reconstructed from producer drawings; dimensions approximate where not dimensioned."""

def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

def O(face, val, a, b, sill, h, kind, out):
    return dict(face=face, val=val, a=a, b=b, sill=sill, h=h, kind=kind, out=out)

HOUSES = {}

# ------------------------------------------------------------------ Domy i Dachy – Model S+G1
HOUSES['sg1'] = dict(
    key='sg1', name='Model S+G1', maker='Domy i Dachy (domyidachy.pl)',
    url='https://domyidachy.pl/model-s-g1/',
    use='144,62 m² (z garażem 18,98 m²)', build='167,24 m²', dims='16,33 × 12,20 m',
    roof='wielospadowy (kopertowy), 25°', ridge='6,42 m', eaveh='3,04 m',
    price='438 000 zł (stan zamknięty wykończony z zewnątrz) / 528 000 zł (deweloperski) – ceny dla pow. siedleckiego',
    garage='w bryle – skrzydło z własnym niższym dachem (garaż 18,98 m²)',
    terrace='zadaszony taras pod głównym dachem ok. 5,5 × 2,0 m przy salonie (strefa „−0,02” na rzucie) + propozycja rozbudowy tarasu',
    W=16.33, D=12.16,
    walls=[dict(poly=[(0, 2.0), (5.5, 2.0), (5.5, 0), (12.98, 0), (12.98, 12.16), (7.06, 12.16), (7.06, 11.0), (4.83, 11.0), (4.83, 12.16), (0, 12.16)], h=3.04),
           dict(poly=rect(12.98, 0, 16.33, 6.43), h=2.75)],
    roofs=[dict(type='hip', rect=(0, 0, 12.98, 12.16), eave=3.04, pitch=25, ov=0.55),
           dict(type='hip', rect=(12.98, 0, 16.33, 6.43), eave=2.75, pitch=25, ov=0.55)],
    posts=[(0.12, 0.12)],
    covered=(0, 0, 5.5, 2.0),
    openings=[O('y', 0, 6.7, 8.5, 0, 2.3, 'hs', -1), O('y', 0, 10.15, 11.95, 0, 2.3, 'hs', -1),
              O('y', 2.0, 2.1, 5.1, 0, 2.3, 'hs', -1),
              O('x', 0, 5.6, 7.2, 0, 2.3, 'hs', -1), O('x', 0, 7.45, 8.35, 0, 2.3, 'hs', -1),
              O('y', 12.16, 1.45, 3.45, 0.9, 1.4, 'win', 1), O('y', 12.16, 7.7, 9.7, 0.9, 1.4, 'win', 1),
              O('y', 11.0, 5.4, 6.3, 0, 2.05, 'door', 1), O('y', 11.0, 4.95, 5.3, 0.1, 1.95, 'win', 1),
              O('x', 12.98, 7.6, 8.6, 1.5, 0.6, 'win', 1),
              O('y', 6.43, 13.4, 15.9, 0, 2.25, 'garage', 1)],
    rooms=[('1. Wiatrołap', '5,75', 4.83, 8.5, 7.06, 11.0, 'k'), ('2. Hol', '10,93', 5.5, 7.1, 10.3, 8.5, 'k'),
           ('3. Pokój', '11,02', 7.06, 8.5, 10.3, 12.16, 'n'), ('4. Garderoba', '5,12', 10.3, 9.6, 12.98, 12.16, 'g'),
           ('5. Łazienka', '6,14', 10.3, 6.75, 12.98, 9.6, 'l'), ('6. Pom. gosp.', '4,89', 10.3, 4.55, 12.98, 6.75, 't'),
           ('7. Pokój', '14,45', 9.2, 0, 12.98, 4.55, 'n'), ('8. Pokój', '14,14', 5.5, 0, 9.2, 4.55, 'n'),
           ('9. Łazienka', '5,35', 5.65, 4.55, 8.2, 7.1, 'l'), ('2. Hol', '', 8.2, 4.55, 10.3, 7.1, 'k'),
           ('10. Pokój dzienny z jadalnią', '32,56', 0, 2.0, 5.5, 8.5, 'd'), ('11. Kuchnia', '15,29', 0, 8.5, 4.83, 12.16, 'd'),
           ('12. Garaż', '18,98', 12.98, 0, 16.33, 6.43, 'gar')],
    entrance=(5.85, 11.0), garage_door=(13.4, 15.9, 6.43),
    tech_entry=(16.33, 5.6), tech_room=(11.5, 5.6), hp=(15.0, -1.3), sewer=(9.0, 12.16), wallbox=(16.1, 3.0),
    rear_terrace=(0, -3.2, 5.5, 2.0), side_terrace=(-3.6, 2.0, 0, 8.6),
    accent=None,
)

# ------------------------------------------------------------------ Abakon Padiglione 4 (rotated so that front = +y)
# original plan (x right, y down): front (entrance + garage) on +x side. Conversion: x' = 13.55 - y, y' = x
def _ab(x0, y0, x1, y1):
    xs = sorted([13.55-y0, 13.55-y1]); return (xs[0], x0, xs[1], x1)
_ab_rooms_old = [('1.1 Wiatrołap', '4,62', 10.9, 5.6, 12.8, 7.8, 'k'), ('1.2 Spiżarnia', '2,10', 11.0, 7.8, 12.8, 8.9, 'g'),
                 ('1.3 Kuchnia', '7,98', 10.4, 8.9, 12.8, 12.4, 'd'), ('1.4 Salon + jadalnia', '28,10', 4.7, 6.5, 10.4, 13.55, 'd'),
                 ('1.5 Łazienka', '2,99', 7.0, 4.6, 8.6, 6.5, 'l'), ('1.6 Łazienka z pralnią', '9,74', 3.5, 4.6, 7.0, 6.5, 'l'),
                 ('1.7 Sypialnia', '10,80', 0, 3.6, 3.5, 6.5, 'n'), ('1.8 Garderoba', '7,56', 0, 0, 2.35, 3.6, 'g'),
                 ('1.9 Sypialnia', '12,24', 2.35, 0, 5.9, 3.6, 'n'), ('1.10 Sypialnia', '12,05', 5.9, 0, 9.4, 3.6, 'n'),
                 ('1.11 Sypialnia', '13,14', 9.4, 0, 13.4, 3.6, 'n'), ('1.12 Pom. gosp.', '5,00', 10.9, 3.6, 13.4, 5.6, 't'),
                 ('1.13 Komunikacja', '11,40', 3.5, 3.6, 10.9, 4.6, 'k'), ('1.13 Komunikacja', '', 8.6, 4.6, 10.9, 6.5, 'k'),
                 ('1.14 Garaż (opcja)', '33,73', 13.4, 0, 19.45, 5.6, 'gar')]
HOUSES['abakon'] = dict(
    key='abakon', name='Padiglione 4', maker='Abakon BD (abakon.com)',
    url='https://www.abakon.com/wp-content/uploads/2026/04/PL-oferta-uproszczona-Abakon-Padiglione-4-2026.04.pdf',
    use='127,72 m² (+ garaż 33,73 m²)', build='152,47 m²', dims='13,40 × 13,55 m + garaż 6,05 m',
    roof='czterospadowy (dom w kształcie litery L), garaż z dachem płaskim', ridge='6,24 m', eaveh='ok. 2,9 m (szac.)',
    price='450 997,20 zł brutto (zakres oferty uproszczonej, 8% VAT) – oferta nie obejmuje garażu',
    garage='dobudowany do bryły, z płaskim dachem; w ofercie jako opcja (21 m² lub 36 m²)',
    terrace='brak tarasu na rzucie – jest naturalne miejsce w narożu „L” przy salonie (wyjścia z salonu na dwie strony)',
    W=13.55, D=19.45,
    walls=[dict(poly=rect(7.05, 0, 13.55, 13.4), h=2.9), dict(poly=rect(0, 4.7, 7.05, 12.8), h=2.9),
           dict(poly=rect(7.95, 13.4, 13.55, 19.45), h=3.0)],
    roofs=[dict(type='hip', rect=(7.05, 0, 13.55, 13.4), eave=2.9, pitch=38, ov=0.5),
           dict(type='hip', rect=(0, 4.7, 7.05, 12.8), eave=2.9, pitch=38, ov=0.5),
           dict(type='flat', rect=(7.95, 13.4, 13.55, 19.45), h=3.0)],
    posts=[], covered=None,
    openings=[O('y', 12.8, 2.15, 3.55, 0.9, 1.4, 'win', 1), O('y', 12.8, 5.75, 6.75, 0, 2.1, 'door', 1),
              O('y', 12.8, 4.9, 5.6, 0, 2.9, 'wood', 1),
              O('x', 0, 6.0, 9.0, 0, 2.3, 'hs', -1), O('x', 0, 10.0, 11.5, 0.9, 1.4, 'win', -1),
              O('y', 4.7, 0.75, 2.75, 0, 2.3, 'hs', -1), O('y', 4.7, 3.05, 5.05, 0.9, 1.4, 'win', -1),
              O('y', 0, 9.15, 10.55, 0.9, 1.4, 'win', -1), O('x', 7.05, 1.5, 3.0, 0.9, 1.4, 'win', -1),
              O('x', 13.55, 3.5, 4.7, 0.9, 1.4, 'win', 1), O('x', 13.55, 7.05, 8.25, 0.9, 1.4, 'win', 1),
              O('x', 13.55, 10.8, 12.0, 0.9, 1.4, 'win', 1), O('x', 13.55, 0.8, 1.6, 1.5, 0.6, 'win', 1),
              O('y', 19.45, 9.25, 12.25, 0, 2.3, 'garagewood', 1)],
    rooms=[(n, a, *_ab(x0, y0, x1, y1), z) for (n, a, x0, y0, x1, y1, z) in _ab_rooms_old],
    entrance=(6.25, 12.8), garage_door=(9.25, 12.25, 19.45),
    tech_entry=(13.55, 14.6), tech_room=(8.95, 12.2), hp=(14.25, 12.4), sewer=(13.55, 9.2), wallbox=(13.3, 17.5),
    rear_terrace=(0, 1.2, 7.05, 4.7), side_terrace=(-3.6, 5.2, 0, 10.6),
)

# ------------------------------------------------------------------ FLiXHOME – Dom parterowy 120 (wariant A, P120-A)
HOUSES['flix'] = dict(
    key='flix', name='Dom parterowy 120 (P120-A)', maker='FLiXHOME (flixhome.pl)',
    url='https://flixhome.pl/projekty-domow/parterowy-120/',
    use='122,73 m² (z garażem 21,52 m²)', build='147,80 m²', dims='16,95 × 8,72 m',
    roof='czterospadowy, 35°', ridge='6,73 m', eaveh='ok. 3,2 m (szac.)',
    price='—  (cena wg konfiguratora producenta)',
    garage='w bryle budynku (wariant A), wspólny dach',
    terrace='brak tarasu na rzucie – wyjście z salonu do ogrodu (drzwi 2,70 m) i na bok (1,80 m)',
    W=16.95, D=8.72,
    walls=[dict(poly=rect(0, 0, 16.95, 8.72), h=3.2)],
    roofs=[dict(type='hip', rect=(0, 0, 16.95, 8.72), eave=3.2, pitch=35, ov=0.55)],
    posts=[], covered=None,
    openings=[O('y', 0, 0.9, 3.6, 0, 2.3, 'hs', -1), O('y', 0, 8.0, 9.4, 0.9, 1.4, 'win', -1), O('y', 0, 11.0, 12.4, 0.9, 1.4, 'win', -1),
              O('x', 0, 3.45, 5.25, 0, 2.3, 'hs', -1),
              O('y', 8.72, 0.95, 2.75, 0.9, 1.4, 'win', 1), O('y', 8.72, 5.95, 6.85, 0, 2.08, 'door', 1),
              O('y', 8.72, 8.15, 8.95, 0.9, 1.4, 'win', 1), O('y', 8.72, 10.65, 12.05, 0.9, 1.4, 'win', 1),
              O('y', 8.72, 13.6, 16.1, 0, 2.25, 'garage', 1), O('x', 16.95, 0.6, 1.3, 1.6, 0.6, 'win', 1)],
    rooms=[('1. Przedsionek', '5,16', 5.25, 5.3, 7.15, 8.72, 'k'), ('2. Korytarz', '9,78', 5.25, 3.97, 13.1, 5.3, 'k'),
           ('3. Spiżarnia', '2,08', 3.68, 5.3, 5.25, 6.9, 'g'), ('4. Kuchnia', '10,08', 0, 5.3, 3.68, 8.72, 'd'),
           ('5. Pokój dzienny', '24,97', 0, 0, 5.5, 5.3, 'd'), ('6. Łazienka', '2,91', 5.5, 1.9, 7.15, 3.97, 'l'),
           ('7. Garderoba', '2,58', 5.5, 0, 7.15, 1.9, 'g'), ('8. Pokój', '10,25', 7.15, 0, 10.3, 3.97, 'n'),
           ('9. Pokój', '9,58', 10.3, 0, 13.1, 3.97, 'n'), ('10. Pom. gosp.', '5,27', 13.1, 0, 16.95, 1.95, 't'),
           ('11. Garaż', '21,52', 13.1, 1.95, 16.95, 8.72, 'gar'), ('12. Pokój', '9,04', 9.95, 5.3, 13.1, 8.72, 'n'),
           ('13. Łazienka', '7,43', 7.15, 5.3, 9.95, 8.72, 'l'), ('2. Garderoba', '2,08', 3.68, 6.9, 5.25, 8.72, 'g')],
    entrance=(6.4, 8.72), garage_door=(13.6, 16.1, 8.72),
    tech_entry=(16.95, 1.0), tech_room=(15.0, 1.0), hp=(17.65, 1.6), sewer=(8.5, 8.72), wallbox=(16.7, 5.5),
    rear_terrace=(0, -3.4, 5.5, 0), side_terrace=(-3.6, 0, 0, 5.3),
)

# ------------------------------------------------------------------ Vizja Development – dom parterowy 126,89 m²
HOUSES['vizja'] = dict(
    key='vizja', name='Dom parterowy 126,89 m²', maker='Vizja Development (vizjadevelopment.pl)',
    url='https://vizjadevelopment.pl/portfolio/dom-parterowy-opcja-3-pokojowa-126m2/',
    use='126,89 m² (z garażem 16,22 m²)', build='ok. 151 m² (obrys 14,45 × 10,45 m)', dims='14,45 × 10,45 m',
    roof='czterospadowy (kąt przyjęty 30° – brak w materiałach)', ridge='—', eaveh='ok. 3,0 m (szac.)',
    price='SSO 435 000 zł / SSZ 475 000 zł / deweloperski 699 000 zł (projekt + PnB w cenie)',
    garage='w bryle budynku, wspólny dach',
    terrace='brak tarasu na rzucie – salon ma wyjścia do ogrodu i na bok (po 3,0 m); na wizualizacji producenta taras drewniany',
    W=14.45, D=10.45,
    walls=[dict(poly=[(0, 0), (14.45, 0), (14.45, 10.45), (10.85, 10.45), (10.85, 9.55), (9.15, 9.55), (9.15, 10.45), (0, 10.45)], h=3.0)],
    roofs=[dict(type='hip', rect=(0, 0, 14.45, 10.45), eave=3.0, pitch=30, ov=0.55)],
    posts=[], covered=None,
    openings=[O('y', 0, 2.0, 5.0, 0, 2.2, 'hs', -1), O('y', 0, 6.1, 8.1, 0, 2.2, 'hs', -1), O('y', 0, 11.4, 13.4, 0.9, 1.3, 'win', -1),
              O('x', 0, 3.7, 6.7, 0, 2.2, 'hs', -1), O('x', 14.45, 3.0, 4.2, 0.9, 1.3, 'win', 1),
              O('y', 10.45, 1.0, 3.0, 0.9, 1.3, 'win', 1), O('y', 10.45, 6.3, 8.3, 0.9, 1.3, 'win', 1),
              O('y', 9.55, 9.55, 10.45, 0, 2.1, 'door', 1), O('y', 10.45, 11.75, 13.9, 0, 2.2, 'garage', 1)],
    rooms=[('0.1 Garaż', '16,22', 11.2, 4.6, 14.45, 10.45, 'gar'), ('0.2 Wiatrołap', '4,40', 8.8, 7.4, 11.2, 9.55, 'k'),
           ('0.3 Komunikacja', '12,15', 5.2, 5.85, 11.2, 7.4, 'k'), ('0.3', '', 9.6, 2.95, 11.2, 5.85, 'k'),
           ('0.4 Pokój', '9,34', 5.2, 7.4, 8.8, 10.45, 'n'), ('0.5 Spiżarnia', '3,78', 3.6, 7.4, 5.2, 10.45, 'g'),
           ('0.6 Kuchnia', '10,89', 0, 7.4, 3.6, 10.45, 'd'), ('0.7 Salon z jadalnią', '32,20', 0, 0, 5.2, 7.4, 'd'),
           ('0.8 Sypialnia', '16,36', 5.2, 0, 9.6, 4.3, 'n'), ('0.9 Łazienka', '3,31', 5.2, 4.3, 7.5, 5.85, 'l'),
           ('0.10 Kotłownia', '2,89', 7.5, 4.3, 9.6, 5.85, 't'), ('0.11 Pokój', '10,34', 9.6, 0, 14.45, 2.95, 'n'),
           ('0.12 Łazienka', '5,01', 11.2, 2.95, 14.45, 4.6, 'l')],
    entrance=(10.0, 9.55), garage_door=(11.75, 13.9, 10.45),
    tech_entry=(14.45, 5.3), tech_room=(8.5, 5.1), hp=(15.15, 5.6), sewer=(8.0, 10.45), wallbox=(14.2, 8.0),
    rear_terrace=(0.3, -3.4, 5.4, 0), side_terrace=(-3.6, 2.4, 0, 7.4),
)

ORDER = ['sg1', 'abakon', 'flix', 'vizja']
