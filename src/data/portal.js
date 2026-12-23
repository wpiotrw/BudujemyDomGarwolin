// Mapa portalu: ktora czesc tresci (plik w src/tresc) jest na ktorej podstronie.
export const WERSJA = '3.4.1', DATA = '23.12.2026';
export const DOMY = [
  { id: 'sg1', slug: 'model-s-g1', nazwa: 'Model S+G1', firma: 'Domy i Dachy', kol: 1, metraz: '144,62 m²', obrys: '16,33 × 12,20 m', garaz: '18,98 m²', dach: '25°', cena: '438 000 zł', cenaOpis: 'stan zamknięty wykończony z zewnątrz; deweloperski 528 000 zł', sciany: 'szkielet drewniany', plan: 'no', planOpis: 'dach 25° – plan wymaga 30–45°', haslo: 'Największy z czwórki, z zadaszonym tarasem' },
  { id: 'abakon', slug: 'padiglione-4', nazwa: 'Padiglione 4', firma: 'Abakon', kol: 2, metraz: '127,72 m²', obrys: '13,40 × 13,55 m', garaz: '33,73 m²', dach: 'kąt niepodany', cena: '450 997 zł', cenaOpis: 'brutto, zakres oferty uproszczonej, bez garażu', sciany: 'keramzytobeton', plan: 'no', planOpis: 'płaski dach garażu – do zmiany', haslo: 'Dom w kształcie litery L z dużym garażem w opcji' },
  { id: 'flix', slug: 'dom-120', nazwa: 'Dom parterowy 120', firma: 'FLiXHOME', kol: 3, metraz: '122,73 m²', obrys: '16,95 × 8,72 m', garaz: '21,52 m²', dach: '35°', cena: 'wg konfiguratora', cenaOpis: 'producent nie podaje ceny na stronie', sciany: 'żelbet', plan: 'ok', planOpis: 'zgodny – po sprawdzeniu osi i linii zabudowy', haslo: 'Prosta bryła, jedyny zgodny z planem bez zmian' },
  { id: 'vizja', slug: 'dom-126', nazwa: 'Dom parterowy 126,89', firma: 'Vizja Development', kol: 4, metraz: '126,89 m²', obrys: '14,45 × 10,45 m', garaz: '16,22 m²', dach: 'kąt niepodany', cena: '475 000 zł', cenaOpis: 'stan surowy zamknięty; deweloperski 699 000 zł', sciany: 'keramzytobeton', plan: 'ck', planOpis: 'kąt dachu trzeba potwierdzić', haslo: 'Zwarty dom z salonem 32 m²' },
];
// t = tytul, o = opis, s = lista fragmentow [plik, id sekcji, krotka nazwa w spisie]
export const STRONY = {
  'domy': { t: 'Cztery domy', o: 'Porównanie wymiarów, dachów, garaży i cen oraz uwagi do materiałów producentów.', s: [['domy-tabela', 'c-domy', 'Porównanie'], ['zgodnosc', 'c-zgod', 'Zgodność z planem'], ['tech-wniosek', 't-wniosek', 'Wnioski i pytania'], ['domy-uwagi', 'domy-uwagi', 'Uwagi do materiałów']] },
  'dzialki': { t: 'Dwie działki', o: 'Działki 2221 i 2224 mają ten sam kształt, ale inną ulicę, słońce i dostęp do sieci.', s: [['dzialki-karty', 'karty', 'Karty działek'], ['porownanie', 'c-porownanie', 'Porównanie'], ['media-porownanie', 'c-media-por', 'Media przy działkach'], ['slonce', 'c-slonce', 'Słońce – zasady']] },
  'dzialki/2221': { t: 'Działka 2221', o: 'Wjazd od ul. Brzozowej, ogród od południa. Polecany wariant A.', nad: 'Dwie działki', s: [['dz2221-wnioski', '2221-w', 'Wnioski'], ['dz2221-ustawienia', '2221-u', 'Ustawienia domu'], ['dz2221-slonce', '2221-s', 'Słońce'], ['dz2221-media', '2221-m', 'Media'], ['dz2221-domy-wstep', '2221-d', 'Domy']], domy: '2221' },
  'dzialki/2224': { t: 'Działka 2224', o: 'Wjazd od ul. Świerkowej, prąd tuż przy granicy. Polecany wariant D, a dla Abakonu C.', nad: 'Dwie działki', s: [['dz2224-wnioski', '2224-w', 'Wnioski'], ['dz2224-ustawienia', '2224-u', 'Ustawienia domu'], ['dz2224-slonce', '2224-s', 'Słońce'], ['dz2224-media', '2224-m', 'Media'], ['dz2224-domy-wstep', '2224-d', 'Domy']], domy: '2224' },
  'plan-miejscowy': { t: 'Plan miejscowy', o: 'Co wolno zbudować na działkach 2221 i 2224 i które domy spełniają wymagania.', s: [['mpzp', 'mpzp', 'Ustalenia planu'], ['zgodnosc', 'c-zgod', 'Zgodność domów']] },
  'media': { t: 'Media i moc', o: 'Prąd, gaz, woda i kanalizacja: odległości, koszty i moc przyłączeniowa.', s: [['media-kto', 'c-media', 'Kto co buduje'], ['gesut', 'gesut', 'Przyłącza i koszty'], ['moc', 'moc', 'Moc i bezpiecznik']] },
  'media/wnioski': { t: 'Wnioski o przyłączenie', o: 'Wnioski do PGE, PWiK i PSG krok po kroku, z gotowymi odpowiedziami do formularza.', nad: 'Media i moc', s: [['krok-wnioski', 'k-wnioski', 'Podsumowanie'], ['wnioski-kroki', 'jak', 'Jak złożyć wnioski'], ['pge-formularz', 'pge-form', 'Formularz PGE']] },
  'technologia': { t: 'Technologia ścian', o: 'Z czego budują producenci, co mówią właściciele i co wybrać w Garwolinie.', s: [['tech-wstep', 'tech', 'Najważniejszy wniosek'], ['tech-kto', 't-kto', 'Kto w czym buduje'], ['tech-opinie', 't-opinie', 'Opinie właścicieli'], ['tech-lokalnie', 't-lokalnie', 'Rekomendacja'], ['tech-skandynawia', 't-skandynawia', 'Mit Skandynawii'], ['tech-praktyka', 't-praktyka', 'Szafki i elektryka'], ['tech-inne', 't-inne', 'Akustyka i trwałość']] },
  'technologia/energia': { t: 'Energia, zima i lato', o: 'Bilans ciepła, pobór mocy i przegrzewanie policzone dla czterech domów.', nad: 'Technologia ścian', s: [['tech-energia', 't-energia', 'Bilans i wykresy'], ['tech-zima', 't-zima', 'Zima'], ['tech-lato', 't-lato', 'Lato']] },
  'koszty': { t: 'Ogrzewanie i urządzenia', o: 'Pompa ciepła czy gaz, koszty roczne oraz porównanie urządzeń.', s: [['koszty-energia', 'f-energia', 'Pompa ciepła czy gaz'], ['koszty-urzadzenia', 'f-urzadzenia', 'Pompy i rekuperatory']] },
  'koszty/kredyt': { t: 'Kredyt na budowę', o: 'Raty, warunki banków i działka jako wkład własny.', nad: 'Koszty', s: [['koszty-kredyt', 'f-kredyt', 'Kredyt']] },
  'krok-po-kroku': { t: 'Krok po kroku', o: 'Od działki do zamieszkania: kolejność formalności i dokumenty.', s: [['krok-kroki', 'k-kroki', 'Kolejność kroków'], ['krok-producent', 'k-producent', 'Co dla producenta'], ['krok-drogi', 'k-drogi', 'Dojazd i zjazd']] },
  'krok-po-kroku/teren': { t: 'Teren, droga i podsypka', o: 'Wysokości terenu, poziom drogi i posadowienie domu.', nad: 'Krok po kroku', s: [['krok-teren', 'k-teren', 'Wysokości i droga']] },
  'informacje': { t: 'O raporcie', o: 'Skróty, założenia, źródła i historia zmian.', s: [['metryczka', 'metryczka', 'Metryczka'], ['skroty', 'skroty', 'Skróty i pojęcia'], ['tech-skroty', 'tech-skroty', 'Skróty techniczne'], ['zalozenia', 'zalozenia', 'Założenia'], ['zrodla-ogolne', 'zrodla', 'Źródła ogólne'], ['tech-zrodla', 't-zrodla', 'Źródła – technologia'], ['koszty-zrodla', 'f-zrodla', 'Źródła – koszty'], ['krok-zrodla', 'k-zrodla', 'Źródła – kroki'], ['historia', 'historia', 'Historia zmian']] },
};
export const MENU = [
  ['Domy', '/domy/', DOMY.map(d => [d.nazwa, `/domy/${d.slug}/`])],
  ['Słońce', '/slonce/', [['Symulator nasłonecznienia', '/slonce/'], ['Zasady dla obu działek', '/dzialki/#c-slonce'], ['Słońce na działce 2221', '/dzialki/2221/#2221-s'], ['Słońce na działce 2224', '/dzialki/2224/#2224-s']]],
  ['Działki', '/dzialki/', [['Działka 2221', '/dzialki/2221/'], ['Działka 2224', '/dzialki/2224/'], ['Plan miejscowy', '/plan-miejscowy/']]],
  ['Media', '/media/', [['Wnioski o przyłączenie', '/media/wnioski/']]],
  ['Technologia', '/technologia/', [['Energia, zima i lato', '/technologia/energia/']]],
  ['Koszty', '/koszty/', [['Kredyt na budowę', '/koszty/kredyt/']]],
  ['Krok po kroku', '/krok-po-kroku/', [['Teren, droga i podsypka', '/krok-po-kroku/teren/']]],
];
// id sekcji -> adres; uzywane w odsylaczach i w wyszukiwarce
export const GDZIE = {};
for (const [slug, p] of Object.entries(STRONY)) for (const [, id] of p.s) if (!(id in GDZIE) || (id === 'c-zgod' && slug === 'plan-miejscowy')) GDZIE[id] = `/${slug}/#${id}`;
GDZIE['mpzp-k'] = '/plan-miejscowy/#mpzp';
