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

# ------------------------------------------------------------------ P.Homes (rzuty PK_A_001 1:100, wymiary z rysunków; sprawdzone 23.12.2026)
def GR(x0, y0, x1, y1, eave, pitch, ov, axis):  # dach dwuspadowy, kalenica wzdłuż osi axis
    return dict(type='gable', rect=(x0, y0, x1, y1), eave=eave, pitch=pitch, ov=ov, axis=axis)

HOUSES['p1'] = dict(
    key='p1', name='P.1', maker='P.Homes (phomes.pl)', url='https://phomes.pl/projekty/p1/',
    use='174,58 m² (z garażem 35,91 m²)', build='208,16 m²', dims='16,48 × 14,85 m', roof='dwuspadowy, 25°', ridge='5,95 m',
    W=16.48, D=14.85, hp=(17.2, 9.6), covered=None, posts=[],
    walls=[dict(poly=[(0, 0), (16.48, 0), (16.48, 14.85), (9.56, 14.85), (9.56, 11.03), (0, 11.03)], h=3.15)],
    roofs=[GR(0, 0, 16.48, 11.03, 3.15, 25, .5, 'x'), GR(9.56, 5.5, 16.48, 14.85, 3.15, 25, .5, 'y')],
    openings=[O('y', 0, 1.61, 4.61, 0, 2.35, 'hs', -1), O('y', 0, 6.63, 8.23, .7, 1.65, 'win', -1), O('y', 0, 9.61, 11.21, .7, 1.65, 'win', -1), O('y', 0, 12.62, 14.22, 0, 2.35, 'hs', -1),
              O('x', 0, 4.0, 7.0, 0, 2.35, 'hs', -1), O('y', 11.03, 1.30, 3.70, .9, 1.25, 'win', 1), O('y', 11.03, 6.40, 7.30, 0, 2.05, 'door', 1),
              O('x', 16.48, 5.27, 6.27, .7, 1.65, 'win', 1), O('x', 16.48, 11.77, 13.87, 1.15, .8, 'win', 1), O('y', 14.85, 10.5, 15.5, 0, 2.1, 'garage', 1)],
    rooms=[('0.1 Wiatrołap', '8,94', 5.87, 8.28, 9.96, 11.03, 'k'), ('0.2 Komunikacja', '15,68', 5.87, 4.18, 13.96, 5.80, 'k'), ('0.2 Komunikacja', '', 5.87, 5.80, 7.49, 8.28, 'k'),
           ('0.3 Kuchnia', '12,96', 0, 8.22, 5.87, 11.03, 'd'), ('0.4 Pokój dzienny', '42,02', 0, 0, 5.87, 8.22, 'd'), ('0.5 Pokój 1', '10,67', 5.87, 0, 8.87, 4.18, 'n'),
           ('0.6 Pokój 2', '10,67', 8.87, 0, 11.87, 4.18, 'n'), ('0.7 Sypialnia', '15,34', 11.87, 0, 16.48, 4.18, 'n'), ('0.8 Łazienka', '8,14', 13.96, 4.18, 16.48, 8.28, 'l'),
           ('0.9 Pomieszczenie gospodarcze', '4,01', 12.14, 5.80, 13.96, 8.28, 't'), ('0.10 Pomieszczenie techniczne', '6,10', 9.38, 5.80, 12.14, 8.28, 't'), ('0.11 WC', '4,15', 7.49, 5.80, 9.38, 8.28, 'l'),
           ('0.12 Garaż', '35,91', 9.56, 11.03, 16.48, 14.85, 'gar'), ('0.12 Garaż', '', 9.96, 8.28, 16.48, 11.03, 'gar')],
    rear_terrace=(0, -3.4, 5.4, 0), side_terrace=(-3.6, 3.0, 0, 8.2), entrance=(6.85, 11.03), garage_door=(10.5, 15.5, 14.85))
HOUSES['p2'] = dict(
    key='p2', name='P.2', maker='P.Homes (phomes.pl)', url='https://phomes.pl/projekty/p2/',
    use='193,15 m² (z garażem 33,54 m²)', build='231,92 m²', dims='14,16 × 21,40 m', roof='kopertowy, nad garażem dwuspadowy, 25°', ridge='6,77 m',
    W=14.16, D=21.40, hp=(14.9, 13.6), covered=(0, 0, 5.52, 4.16), posts=[(0.02, 0.02)],
    walls=[dict(poly=[(5.52, 0), (14.16, 0), (14.16, 21.40), (7.74, 21.40), (7.74, 15.18), (0, 15.18), (0, 4.16), (5.52, 4.16)], h=3.13)],
    roofs=[dict(type='hip', rect=(0, 0, 14.16, 15.18), eave=3.13, pitch=25, ov=.73), GR(7.74, 11.7, 14.16, 21.40, 3.13, 25, .73, 'y')],
    openings=[O('y', 0, 6.46, 8.06, .7, 1.65, 'win', -1), O('y', 0, 9.44, 11.04, .7, 1.65, 'win', -1), O('y', 4.16, 1.62, 4.62, 0, 2.35, 'hs', -1), O('x', 0, 8.15, 11.15, 0, 2.35, 'hs', -1),
              O('y', 15.18, 1.32, 3.72, .9, 1.25, 'win', 1), O('y', 15.18, 6.25, 7.15, 0, 2.05, 'door', 1), O('x', 14.16, 1.17, 2.77, .7, 1.65, 'win', 1), O('x', 14.16, 4.16, 5.76, .7, 1.65, 'win', 1),
              O('x', 14.16, 7.16, 8.76, .7, 1.65, 'win', 1), O('x', 14.16, 10.17, 11.77, .7, 1.65, 'win', 1), O('x', 14.16, 18.42, 20.52, 1.35, .8, 'win', 1), O('y', 21.40, 8.45, 13.45, 0, 2.1, 'garage', 1)],
    rooms=[('0.1 Wiatrołap', '5,06', 5.87, 12.43, 8.21, 15.18, 'k'), ('0.2 Komunikacja', '16,86', 8.67, 3.40, 10.09, 12.43, 'k'), ('0.2 Komunikacja', '', 5.87, 10.66, 8.67, 12.43, 'k'), ('0.2 Komunikacja', '', 8.09, 9.44, 8.67, 10.66, 'k'),
           ('0.3 Spiżarnia', '2,69', 4.57, 12.43, 5.87, 15.18, 'g'), ('0.4 Kuchnia', '9,84', 0, 12.43, 4.57, 15.18, 'd'), ('0.5 Pokój dzienny', '41,99', 0, 4.16, 5.87, 12.43, 'd'), ('0.6 WC', '2,07', 5.87, 9.44, 8.09, 10.66, 'l'),
           ('0.7 Łazienka', '7,43', 5.87, 6.54, 8.67, 9.44, 'l'), ('0.8 Pomieszczenie gospodarcze', '4,56', 5.87, 4.72, 8.67, 6.54, 't'), ('0.9 Pokój 1', '11,39', 5.52, 0, 8.67, 4.72, 'n'), ('0.10 Pokój 2', '14,71', 8.67, 0, 14.16, 3.40, 'n'),
           ('0.11 Pokój 3', '10,40', 10.09, 3.40, 14.16, 6.41, 'n'), ('0.12 Pokój 4', '10,37', 10.09, 6.41, 14.16, 9.41, 'n'), ('0.13 Sypialnia', '10,44', 10.09, 9.41, 14.16, 12.43, 'n'), ('0.14 Garderoba', '3,65', 12.09, 12.43, 14.16, 14.90, 'g'),
           ('0.15 Łazienka', '3,63', 10.37, 12.43, 12.09, 14.90, 'l'), ('0.16 Pomieszczenie techniczne', '4,52', 8.21, 12.43, 10.37, 14.90, 't'), ('0.17 Garaż', '33,54', 7.74, 15.18, 14.16, 21.40, 'gar'), ('0.17 Garaż', '', 8.21, 14.90, 14.16, 15.18, 'gar')],
    rear_terrace=(0, 0, 5.52, 4.16), side_terrace=(-3.6, 7.2, 0, 12.2), entrance=(6.70, 15.18), garage_door=(8.45, 13.45, 21.40))
HOUSES['p13'] = dict(
    key='p13', name='P.13', maker='P.Homes (phomes.pl)', url='https://phomes.pl/projekty/p13/',
    use='115,74 m² (bez garażu; opcjonalny garaż 35,94 m²)', build='161,08 m²', dims='17,74 × 15,30 m (z garażem)', roof='płaski (opcja 20°)', ridge='4,00 m (z dachem 20°: 5,41 m)',
    W=17.74, D=15.30, hp=(18.45, 7.9), covered=(0, 0, 3.86, 2.50), posts=[(0.02, 0.02)],
    walls=[dict(poly=[(3.86, 0), (17.74, 0), (17.74, 9.08), (7.95, 9.08), (7.95, 8.08), (0, 8.08), (0, 2.50), (3.86, 2.50)], h=3.0), dict(poly=rect(7.95, 9.08, 14.77, 15.30), h=2.75)],
    roofs=[dict(type='slab', rect=(0, 0, 17.74, 9.08), z=3.0, th=1.0), dict(type='slab', rect=(7.95, 9.08, 14.77, 15.30), z=2.75, th=.55)],
    openings=[O('y', 0, 4.86, 7.26, 0, 2.35, 'hs', -1), O('y', 0, 9.29, 10.49, 0, 2.35, 'hs', -1), O('y', 0, 12.23, 13.43, 0, 2.35, 'hs', -1), O('y', 0, 14.94, 16.74, 0, 2.35, 'hs', -1), O('y', 2.50, .80, 3.76, 0, 2.35, 'hs', -1),
              O('x', 0, 3.26, 5.06, 0, 2.35, 'hs', -1), O('y', 8.08, 1.23, 3.23, .9, 1.10, 'win', 1), O('y', 8.08, 6.45, 7.35, 0, 2.02, 'door', 1), O('x', 17.74, 5.10, 6.00, 0, 2.35, 'hs', 1), O('y', 15.30, 8.86, 13.86, 0, 2.1, 'garage', 1)],
    rooms=[('0.1 Wiatrołap', '4,04', 6.17, 5.60, 8.30, 8.08, 'k'), ('0.2 Spiżarnia', '3,70', 4.21, 5.60, 6.17, 8.08, 'g'), ('0.3 Kuchnia', '7,97', 0, 5.60, 4.21, 8.08, 'd'), ('0.4 Pokój dzienny', '30,39', 0, 2.50, 8.30, 5.60, 'd'), ('0.4 Pokój dzienny', '', 3.86, 0, 8.30, 2.50, 'd'),
           ('0.5 Pokój 1', '11,20', 8.30, 0, 11.36, 4.28, 'n'), ('0.6 Pokój 2', '11,20', 11.36, 0, 14.42, 4.28, 'n'), ('0.7 Sypialnia', '13,89', 14.42, 0, 17.74, 4.28, 'n'), ('0.7 Sypialnia', '', 14.42, 4.28, 15.74, 6.81, 'n'),
           ('0.8 Garderoba', '3,69', 15.74, 4.28, 17.74, 6.81, 'g'), ('0.9 Łazienka', '5,13', 14.42, 6.81, 17.74, 9.08, 'l'), ('0.10 Pomieszczenie gospodarcze', '5,78', 12.38, 5.60, 14.42, 9.08, 't'), ('0.11 Łazienka', '5,76', 10.34, 5.60, 12.38, 9.08, 'l'),
           ('0.12 Pomieszczenie techniczne', '5,65', 8.30, 5.60, 10.34, 9.08, 't'), ('0.13 Komunikacja', '7,34', 8.30, 4.28, 14.42, 5.60, 'k'), ('0.14 Garaż (opcja)', '35,94', 7.95, 9.08, 14.77, 15.30, 'gar')],
    rear_terrace=(0, 0, 3.86, 2.50), side_terrace=(-3.6, 2.5, 0, 6.5), entrance=(6.90, 8.08), garage_door=(8.86, 13.86, 15.30))
HOUSES['p14'] = dict(
    key='p14', name='P.14', maker='P.Homes (phomes.pl)', url='https://phomes.pl/projekty/p14/',
    use='119,14 m² (bez garażu)', build='167,22 m²', dims='18,58 × 9,00 m (z zadaszonym tarasem)', roof='dwuspadowy, 40°', ridge='6,95 m',
    W=18.58, D=9.0, hp=(-0.7, 4.6), covered=(16.08, .5, 18.58, 8.5), posts=[],
    walls=[dict(poly=rect(0, 0, 16.08, 9.0), h=3.13), dict(poly=rect(16.08, 0, 18.58, .5), h=3.13), dict(poly=rect(16.08, 8.5, 18.58, 9.0), h=3.13)],
    roofs=[GR(0, 0, 18.58, 9.0, 3.13, 40, .05, 'x')],
    openings=[O('y', 0, 1.10, 3.10, 0, 2.35, 'hs', -1), O('y', 0, 4.62, 5.82, 0, 2.35, 'hs', -1), O('y', 0, 9.67, 10.87, 0, 2.35, 'hs', -1), O('x', 16.08, 1.39, 4.99, 0, 2.55, 'hs', 1), O('x', 16.08, 5.78, 7.58, 0, 2.55, 'hs', 1),
              O('y', 9.0, 1.10, 3.10, 0, 2.35, 'hs', 1), O('y', 9.0, 5.13, 6.33, 1.35, .8, 'win', 1), O('y', 9.0, 6.99, 8.19, 1.35, .8, 'win', 1), O('y', 9.0, 10.05, 10.95, 0, 2.05, 'door', 1)],
    rooms=[('1. Wiatrołap', '6,98', 8.91, 5.56, 11.38, 9.0, 'k'), ('2. Korytarz', '8,76', 2.22, 4.24, 9.60, 5.56, 'k'), ('3. Pomieszczenie techniczne', '5,81', 6.79, 5.56, 8.91, 9.0, 't'), ('4. Łazienka', '5,92', 4.67, 5.56, 6.79, 9.0, 'l'),
           ('5. Pokój', '12,47', 0, 5.56, 4.67, 9.0, 'n'), ('6. Sypialnia', '13,62', 0, 0, 3.47, 4.24, 'n'), ('6. Sypialnia', '', 0, 4.24, 2.22, 5.56, 'n'), ('7. Pokój', '12,06', 3.47, 0, 6.79, 4.24, 'n'), ('8. Łazienka', '4,08', 6.79, 2.07, 8.91, 4.24, 'l'),
           ('9. Spiżarnia', '3,20', 6.79, 0, 8.91, 2.07, 'g'), ('10. Pokój dzienny z aneksem kuchennym', '46,24', 8.91, 0, 16.08, 4.24, 'd'), ('10. Pokój dzienny z aneksem kuchennym', '', 9.60, 4.24, 16.08, 5.56, 'd'), ('10. Pokój dzienny z aneksem kuchennym', '', 11.38, 5.56, 16.08, 9.0, 'd')],
    rear_terrace=(8.9, -3.4, 14.0, 0), side_terrace=(16.08, .5, 18.58, 8.5), entrance=(10.50, 9.0), garage_door=None)

# P.21: na rysunku producenta front jest z lewej; (u, v) z rysunku -> x = v, y = 21,68 - u
def _p21():
    D=21.68; r=lambda v:round(v,2); P=lambda u,v:(r(v),r(D-u)); RC=lambda u0,v0,u1,v1:(r(v0),r(D-u1),r(v1),r(D-u0))
    V=lambda v,u0,u1,s,hh,k,o:O('x',r(v),r(D-u1),r(D-u0),s,hh,k,o); U=lambda u,v0,v1,s,hh,k,o:O('y',r(D-u),v0,v1,s,hh,k,o)
    R=[('0.1 Wiatrołap','7,65',(7.5,8.49,11.65,10.6),'k'),('0.2 Garderoba','2,88',(7.5,6.77,9.77,8.49),'g'),('0.3 Pralnia','2,82',(9.77,6.77,11.65,8.49),'t'),('0.4 Pokój gościnny','9,20',(7.5,4.15,11.65,6.77),'n'),
       ('0.5 Sypialnia','14,28',(8.97,0,12.97,4.15),'n'),('0.6 Garderoba','4,08',(6,2.4,8.97,4.5),'g'),('0.7 Łazienka','4,67',(6,0,8.97,2.4),'l'),('0.8 Pokój 1','11,41',(12.97,0,16.19,4.15),'n'),('0.9 Łazienka','6,47',(16.19,0,18.11,4.15),'l'),
       ('0.10 Pokój 2','11,41',(18.11,0,21.68,4.15),'n'),('0.11 Korytarz','6,12',(11.65,4.15,21.68,5.82),'k'),('0.11 Korytarz','',(11.65,5.82,13.35,10.6),'k'),('0.12 Pokój dzienny z kuchnią','48,75',(9.12,12.01,20.02,16.16),'d'),
       ('0.12 Pokój dzienny z kuchnią','',(11.72,10.6,20.02,12.01),'d'),('0.13 Toaleta','2,87',(9.12,10.6,11.72,12.01),'l'),('0.14 Pomieszczenie techniczne','7,97',(6.31,10.34,9.12,13.89),'t'),('0.15 Spiżarnia','4,73',(6.31,13.89,9.12,16.16),'g'),('0.16 Garaż','28,85',(0,10.34,6.31,16.16),'gar')]
    return dict(key='p21', name='P.21', maker='P.Homes (phomes.pl)', url='https://phomes.pl/projekty/p21/', use='174,16 m² (z garażem 28,85 m²)', build='232,10 m²', dims='16,16 × 21,68 m', roof='dwa skrzydła dwuspadowe 40°, łącznik płaski', ridge='5,89 m',
        W=16.16, D=D, hp=(-0.7, 14.4), covered=None, posts=[], walls=[dict(poly=[P(*q) for q in((6,0),(21.68,0),(21.68,5.82),(13.35,5.82),(13.35,10.34),(20.02,10.34),(20.02,16.16),(0,16.16),(0,10.34),(7.5,10.34),(7.5,4.5),(6,4.5))], h=3.45)],
        roofs=[dict(type='slab', rect=(5.0, 8.33, 10.9, 15.68), z=3.0, th=.45), GR(0, 0, 5.82, 15.68, 3.45, 40, .05, 'y'), GR(10.34, 1.66, 16.16, 21.68, 3.45, 40, .05, 'y')],
        openings=[V(0,9.97,12.37,0,2.35,'hs',-1),V(0,13.87,15.07,0,2.35,'hs',-1),V(0,16.57,17.77,1.15,1.2,'win',-1),V(0,19.27,20.47,0,2.35,'hs',-1),U(21.68,1.54,3.94,0,2.35,'hs',-1),U(21.68,4.17,5.07,0,2.35,'hs',-1),V(5.82,13.62,14.52,0,2.35,'hs',1),
                  U(13.35,9.15,10.05,0,2.35,'hs',-1),U(7.5,4.83,5.93,0,2.13,'hs',1),U(7.5,9.05,9.95,0,2.05,'door',1),V(10.34,13.63,16.63,0,2.35,'hs',-1),U(20.02,11.05,14.05,0,2.35,'hs',-1),V(16.16,9.88,11.33,0,2.35,'hs',1),V(16.16,13.43,16.43,0,2.35,'hs',1),U(0,11.75,14.75,0,2.1,'garage',1)],
        rooms=[(n,a,*RC(*q),z) for n,a,q,z in R], rear_terrace=(5.82, 1.66, 10.34, 8.33), side_terrace=(10.34, -1.4, 16.16, 1.66), terrace_names=['w patio między skrzydłami', 'na tarasie za salonem'], entrance=(9.5, 14.18), garage_door=(11.75, 14.75, 21.68))
HOUSES['p21'] = _p21()
