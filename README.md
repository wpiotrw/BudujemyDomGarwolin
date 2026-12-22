# Budujemy Dom – portal „Dom w Garwolinie”

Portal o wyborze działki (2221 lub 2224, obręb 0001 Miasto Garwolin) i domu parterowego. Autor: Piotr Wiśniewski.

## Budowa
Statyczna strona w generatorze [Astro](https://astro.build). Wymaga Node.js 22 lub nowszego.

| Polecenie | Działanie |
|---|---|
| `npm ci` | instaluje zależności |
| `npm run dev` | podgląd na komputerze: http://localhost:4321 |
| `npm run build` | buduje stronę do `dist/` |
| `npm run obrazy` | tworzy wersje AVIF i WebP z plików w `obrazy/` |
| `python3 tools/test3d.py dist KATALOG` | otwiera model 3D w przeglądarce testowej i zapisuje zrzuty |
| `python3 tools/kontrola.py STARY.html` | sprawdza kompletność treści, odsyłacze i dane osobowe |

## Katalogi
| Katalog | Zawartość |
|---|---|
| `src/tresc/` | treść raportu, jeden plik na temat – tu poprawia się teksty |
| `src/data/portal.js` | mapa portalu: który tekst jest na której stronie, karty domów, menu, wersja |
| `src/pages/`, `src/layouts/`, `src/components/` | szablony stron |
| `src/styles/portal.css`, `public/portal.js` | wygląd i zachowanie |
| `obrazy/` | oryginały obrazów; `public/img/` – wersje na stronę |
| `wizualizacje/` | scena 3D (Blender), eksport modeli (`glb.py`) i wymiary domów |
| `src/skrypty/` | okno 3D (three.js) i położenie słońca |
| `public/3d/` | modele domów i działek; tworzy je `tools/modele.sh` |
| `.github/workflows/publikacja.yml` | automatyczna publikacja na GitHub Pages |

© 2026 Piotr Wiśniewski. Wszelkie prawa zastrzeżone – patrz [COPYRIGHT.md](COPYRIGHT.md).
