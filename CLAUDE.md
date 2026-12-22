# CLAUDE.md – portal „Dom w Garwolinie”

## Status
- Wersja 3.2 z 22.12.2026 na https://domgarwolin.azureme.pl (Astro, publikacja przez `.github/workflows/publikacja.yml` po każdym commicie w `main`).
- GitHub Settings > Pages > Source: jeszcze „Deploy from a branch” – docelowo „GitHub Actions”; do tego czasu workflow czeka na starą publikację, a w katalogu głównym zostają `index.html`, `img/` i `CNAME` wersji 2.4. Domena: `public/CNAME`, rekordy CNAME i TXT w OVH bez zmian.
- Poprzednia wersja 2.4 (jeden plik `index.html`): commit `d839e49`.

## Zasady
- Bez danych osobowych i finansowych rodziny – w tekście i na obrazach. Autor: Piotr Wiśniewski, bez nazwy pracodawcy.
- Treść poprawiać w `src/tresc/`; po zmianie `npm run build` i `python3 tools/kontrola.py`.
- Każda zmiana treści: nowy wiersz w `src/tresc/historia.html` oraz `WERSJA` i `DATA` w `src/data/portal.js`.
- Do czytelnika „Wy”; skróty wyjaśniać przy pierwszym użyciu; tabela skrótów w `src/tresc/skroty.html`.
- Wizualizacje: wymiary domów i działek z danych, ogród i ogrodzenie to propozycja – zawsze z podpisem „poglądowa”.
- Kopie zapasowe: C:\Users\piowis\Documents\ClaudeBackups\Backups\

## Dalszy plan
1. Model 3D do obracania (model-viewer). 2. Przełączniki dzień/wieczór i wariantów, cień godzina po godzinie. 3. Interaktywny rzut z pokojami. 4. Wizualizacje wariantów B i D.

## Historia zmian
| Data | Zmiana |
|---|---|
| 22.12.2026 | Portal 3.0: podział treści na strony, 16 nowych wizualizacji, wyszukiwarka, układ na telefon, workflow publikacji. |
| 22.12.2026 | 3.2: autor w stopce; publikacja czeka na zakończenie starej. |
