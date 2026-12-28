# CLAUDE.md – portal „Dom w Garwolinie”

## Status
- Wersja 5.4 z 28.12.2026 na https://domgarwolin.azureme.pl (Astro, publikacja przez `.github/workflows/publikacja.yml` po każdym commicie w `main`).
- GitHub Settings > Pages > Source: „GitHub Actions” (od 22.12.2026). Domena: `public/CNAME`, rekordy CNAME i TXT w OVH bez zmian.
- Poprzednia wersja 2.4 (jeden plik `index.html`): commit `d839e49`.

## Zasady
- Bez danych osobowych i finansowych rodziny – w tekście i na obrazach. Autor: Piotr Wiśniewski, bez nazwy pracodawcy.
- Treść poprawiać w `src/tresc/`; po zmianie `npm run build` i `python3 tools/kontrola.py`.
- Każda zmiana treści: nowy wiersz w `src/tresc/historia.html` oraz `WERSJA` i `DATA` w `src/data/portal.js`.
- Do czytelnika „Wy”; skróty wyjaśniać przy pierwszym użyciu; tabela skrótów w `src/tresc/skroty.html`.
- Wizualizacje: wymiary domów i działek z danych, ogród i ogrodzenie to propozycja – zawsze z podpisem „poglądowa”.
- Kopie zapasowe: C:\Users\piowis\Documents\ClaudeBackups\Backups\

## Telefon i tablet
- Układ: `src/styles/telefon.css` (do 1020 px; osobny blok dla telefonu trzymanego poziomo). Jeden pasek menu, nic sterującego na widoku 3D, przyciski min. 40–44 px.
- Po każdej zmianie wyglądu: `python3 tools/test_mobile.py dist KATALOG` (pion, mały telefon, poziom, tablet) i obejrzeć zrzuty.

## Model 3D i wizualizacje
- Scena: `wizualizacje/scena.py <dom> <A|B|C|D> <lot|ulica|ogrod> 1600 1067 22 plik.png` (Blender/bpy); `glb` jako widok eksportuje model, potem `tools/modele.sh`.
- Strony domu: wszystkie wizualizacje i modele muszą być zgodne z rzutem (garaż i salon po tej samej stronie). Scena Blendera `HX()` jest lustrzana, dlatego obrazy A i C są odbijane po renderowaniu, a modele A i C w `okno3d.js` (`stan.odb` = lustrzane odbicie na życzenie). Raport (tabele słońca i stare rysunki `photo_*`, `plan_*`) liczył wariant A dla odbicia: `RAPORT` w `naslonecznienie.js`; symulator używa `USTAWIENIA`.
- Elewacje (okładziny, kolory stolarki, kominy, daszki, blacha): `wizualizacje/elewacje.py`; otwarty szczyt `otw` i materiały szczytów `sz` w `houses_data.py`. Nowy materiał `x_<nazwa>` dodać też w `materialy()` w `okno3d.js`. Nowy dom porównać z rzutem i wizualizacją producenta: strona garażu, okna narożne, okładziny, kominy.
- Rzut na stronie domu: `src/components/Rzut.astro` rysuje ściany i drzwi z klasy `Dom` (`bryla.js`) przy budowaniu. Po zmianie okna: `python3 tools/test3d.py dist KATALOG`.
- Dane domów: tylko w `wizualizacje/houses_data.py`; `python3 tools/dane.py` tworzy `rzuty.json` i `slonce-domy.json` oraz sprawdza sumy powierzchni.
- Nowy dom: wpis w `houses_data.py`, wpis w `DOMY` (`src/data/portal.js`), kolumna w tabelach `domy-tabela-ph.html` i `zgodnosc-ph.html`, rendery `nowe_<dom>_A_lot|A_ulica|A_ogrod|C_lot`, modele (`tools/modele.sh`).
- Podpisy na `locator.jpg`, `gesut_media.jpg` i `teren.jpg`: `python3 tools/poprawki_map.py` (podkłady w `wizualizacje/podklady/`), potem usunąć `public/img/<nazwa>-*` i `node tools/obrazy.mjs`. Napisy muszą mieścić się w ramce rysunku.
- Wersje domu: wpis w `DOMY` z polem `wg` (id domu głównego) i `wer` (nazwa na przycisku); nie ma ich w menu ani na kartach, są na stronie domu, w spacerze i symulatorze (`FIRMYW`). Dane w `houses_data.py`: `_garaz()`.
- Projekty gotowe (ARCHON+, Extradom): tabele `domy-tabela-gp.html` i `zgodnosc-gp.html`.
- Tekstury i modele roślin do renderów: `wizualizacje/get.py` (Poly Haven) i ambientCG `https://ambientcg.com/get?file=<nazwa>_1K-JPG.zip` do `/home/claude/r3d/tex/`; Blender: `pip install bpy`.
- Domy P.Homes: własne rysunki, bez kopiowania kart budynków (prawa producenta).

## Spacer po domu (/spacer/)
- Dane ręczne (drzwi, role pokoi, kuchnie, salony): `src/skrypty/wnetrze/dane.js`; ściany: `bryla.js`; modele mebli: `meble.js`; scena: `scena.js`; okno: `spacer.js`.
- Kolejność po zmianie danych lub mebli: `node tools/spacer/ustaw.mjs` (musi dać „uwag: 0”) → `gcc -O3 -march=native -ffast-math -fopenmp tools/spacer/swiatlo.c -o /tmp/swiatlo -lm` → `node tools/spacer/swiatlo.mjs 90` (ok. 2 min na dom) → `npm run build` → `python3 tools/spacer/zdjecia.py` (zdjęcia do `obrazy/`) → `python3 tools/spacer/test.py KATALOG p1 [komputer|pion|poziom]` → usunąć `public/img/spacer_*` i `node tools/obrazy.mjs`. Plik światła musi mieć tyle punktów, ile geometria; inaczej konsola pokaże „swiatlo nie pasuje”.
- Drzwi wszystkich domów są z rzutów producentów. Wyjątki: przejście z garażu w Padiglione 4 (`zr: 'garaz'`) i garaże przy Domu w alokazjach (`dolaczony`, `osobny`) to nasza propozycja. `osobno` w `dane.js` = garaż bez połączenia z domem.
- Role pokoi nazywać ogólnie (pokój ucznia, pokój małego dziecka), bez informacji o rodzinie.

## Wnętrza i rzuty 3D (Blender)
- `node tools/spacer/eksport.mjs /home/claude/r3d/wn` (układ ze spaceru) → `python3 wizualizacje/get_wn.py /home/claude/r3d` (modele Poly Haven) → `python3 wizualizacje/auto.py podglad /tmp` (tworzy `mod/auto.blend`) → `python3 wizualizacje/wnetrza.py <dom> gora 1600 1100 40 rzut3d_<dom>.png`; kadr pokoju: `<dom> x,y,z,cx,cy,cz,ogniskowa 1600 1067 72 plik.png` (układ domu). Zmienne: `OPASKA` (podświetlany pas sufitu, prostokąty), `EKSP`, `LAMPY`, `DZIEN`, `TLO`, `SLONCE`.
- Tekstury ambientCG: WoodFloor051, Wood049, Fabric030, Fabric061, Carpet013, Marble012, Concrete034, Plaster001, Leather026, Grass004. Ładne modele mebli: słownik `WL` w `wnetrza.py`; reszta idzie z `meble.js`.
- Obrazy: `obrazy/rzut3d_<dom>.jpg` i `obrazy/wnetrze_<dom>_<kadr>.jpg`; dom z kadrami ma pole `wn` w `portal.js`. Po każdej zmianie układu mebli (`ustaw.mjs`) wyrenderować rzut 3D na nowo.
- Samochód: własny projekt kombi bez znaków marki, gabaryt 4,70 × 1,83 × 1,47 m. Siatka do spaceru: `python3 wizualizacje/auto_siatka.py` → `auto-siatka.js`, potem światło od nowa.

## Nowy dom krok po kroku (od zera)
0. Nowe środowisko: sklonować repo, `bash wizualizacje/przygotuj.sh` (Blender, tekstury, modele, samochód, program światła).
1. Źródło: strona projektu – metraże wszystkich pomieszczeń, wymiary, dach, koszty; obejrzeć rzut z wymiarami, 4 elewacje i wizualizacje. Grafik producenta nie zapisywać w repo ani nie publikować.
2. Skala rzutu: obrys w pikselach / wymiary w metrach. Układ: x w prawo, y w dół (front = największe y), (0, 0) w lewym górnym rogu obrysu. Linie między pokojami to osie ścianek (rysują się po 6 cm z każdej strony), ściana zewnętrzna ma grubość `t` do środka obrysu. Przy wnęce lub schodku pokój dostaje drugi prostokąt z pustym metrażem, żeby ściana wyszła na całą grubość.
3. `wizualizacje/houses_data.py`: obrys, dachy (`er` = kalenica niższego skrzydła), otwory `O(oś, linia, od, do, parapet, wysokość, rodzaj, zwrot)`, pomieszczenia, tarasy (oba wymagane), wejście, brama. `tools/dane.py`: suma metraży w `SUMY`.
4. `wizualizacje/elewacje.py`: kolory stolarki, okładziny, kominy z wizualizacji producenta.
5. `src/skrypty/wnetrze/dane.js`: `t`, role pokoi, `otw` (przejścia bez drzwi), drzwi `[oś ściany, linia, środek, szerokość]`, ciągi kuchenne, wyspa, meble salonu.
6. `src/data/portal.js` (`DOMY`, `WERSJA`, `DATA`), tabele `domy-tabela-*.html` i `zgodnosc-*.html`, `zrodla-ogolne.html`, `tech-kto.html`, liczby domów na stronie głównej i w spacerze, `historia.html`, `metryczka.html`, ten plik.
7. Szybki podgląd: `scena.py <dom> A ulica 760 507 6` i `wnetrza.py <dom> gora 1200 960 12`. Porównać z producentem: strona garażu, okna narożne, drzwi, okładziny, kominy. Dopiero potem `bash tools/nowy_dom.sh <dom>` w tle.
8. Testy: `test_slonce.mjs`, `test_mobile.py`, `test.py`, `test3d.py`, skan danych prywatnych; commit, push do `main`, porównanie plików na żywo, kopia zip + bundle do ClaudeBackups z kontrolą SHA-256.
Nie zmieniać `meble.js` ani `auto-siatka.js` w trakcie liczenia światła: plik światła musi pasować do geometrii.

## Symulator nasłonecznienia (/slonce/)
- Obliczenia: `src/skrypty/naslonecznienie.js`; dane domów: `src/data/slonce-domy.json`; widok 3D: `symulator3d.js`; sterowanie: `symulator.js`.
- Po zmianie: `node tools/test_slonce.mjs` (musi dać „ZGODNE Z RAPORTEM”) i `python3 tools/test_symulator.py dist KATALOG`.
- Cztery strony wejścia (330/60/150/240°, ściany równoległe do granic): `strona()` wybiera lepszą wersję, zwykłą lub odbitą; `miejsce()` ustawia dom na działce.
- Własne narzędzie i własny wygląd; kryteria oceny są opisane na stronie i nie są normą.

## Dalszy plan
1. Galerie B i D na stronach działek. 2. Sąsiednie domy w modelu 3D, żeby liczyć ich cień. 3. Wnętrza.

## Historia zmian
| Data | Zmiana |
|---|---|
| 22.12.2026 | Portal 3.0: podział treści na strony, 16 nowych wizualizacji, wyszukiwarka, układ na telefon, workflow publikacji. |
| 22.12.2026 | 3.2: autor w stopce; publikacja czeka na zakończenie starej. |
| 22.12.2026 | Źródło publikacji przełączone na GitHub Actions; usunięte pliki wersji 2.4 z katalogu głównego. |
| 22.12.2026 | 3.3: komplet wizualizacji A–D (48), model 3D z cieniem i godziną, rzut z pomieszczeniami. |
| 22.12.2026 | 3.3: wyraźne podświetlenie menu, ikon i przycisków pod kursorem; bieżąca strona zaznaczona w menu. |
| 23.12.2026 | 3.4: dział „Słońce” z symulatorem nasłonecznienia. |
| 23.12.2026 | 3.4.1: nazwa „Symulator nasłonecznienia”. |
| 23.12.2026 | 3.5: symulator – automatyczna zmiana pór roku, tempo animacji, sekcja „Co radzimy” (`miary()`, `dopasuj()`). |
| 23.12.2026 | 4.0: domy P.Homes P.1, P.2, P.13, P.14, P.21 (dane, strony, modele 3D, symulator). |
| 23.12.2026 | 4.0.1: napis „Etap” w stopce zamiast „Status”. |
| 23.12.2026 | 4.1: „Wróć” i ścieżka na każdej podstronie, menu domów wg producentów (`FIRMY`), poprawione podpisy na trzech rysunkach. |
| 24.12.2026 | 4.2: nowy układ na telefon i tablet (`telefon.css`, `tools/test_mobile.py`), długość podziałek na trzech mapach. |
| 27.12.2026 | 5.0: spacer po wszystkich domach (`src/skrypty/wnetrze/`, `tools/spacer/`), galerie wnętrz, kąt dachu Padiglione 4 wg producenta 30°. |
| 27.12.2026 | 5.1: Dom w alokazjach (3 wersje garażu), Domena 124 A, nowy obrys i dach 30° Padiglione 4, drzwi FLiXHOME i Vizji z rzutów, ceny Abakon i Vizja. |
| 27.12.2026 | 5.2: wizualizacje, modele 3D i symulator zgodne z rzutami (koniec z odbiciem w A), elewacje według projektów, nowe rzuty ze ścianami i drzwiami, przełącznik odbicia. |
| 28.12.2026 | 5.3: rzuty 3D wszystkich domów (`wnetrza.py`), wizualizacje wnętrz Domeny 124 A, nowy samochód kombi (`auto.py`). |
| 28.12.2026 | 5.4: dom Domena 163 A1 (`domena163`). |
