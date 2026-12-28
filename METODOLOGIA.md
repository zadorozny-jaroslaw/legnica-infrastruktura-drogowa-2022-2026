# Metodologia i zakres porównania

Stan analizy: **28 grudnia 2026 r.**  
Wersja: **1.0.0**. Numery źródeł odpowiadają [SOURCES.md](SOURCES.md).

## 1. Finanse

Zastosowano dane zbiorczych sprawozdań Rb-28S w trzech rozdziałach działu 600:

| Rozdział | Zakres |
|---|---|
| 60015 | Drogi publiczne w miastach na prawach powiatu (z wyłączeniem gminnych) |
| 60016 | Drogi publiczne gminne |
| 60017 | Drogi wewnętrzne |

**§4270** – zakup usług remontowych; kategoria obejmuje więcej niż samą naprawę nawierzchni. Wybrane **wydatki inwestycyjne** to §6050, §6057, §6059, §6370. Nie stanowią one pełnego zbioru możliwych wydatków majątkowych. Wszystkie wydatki w trzech rozdziałach to suma ich oficjalnych wierszy „Razem”; nie należy jej mylić z całym działem 600 ani dodawać do niej wierszy paragrafów.

W [data/rb28s_wiersze.csv](data/rb28s_wiersze.csv) ujęto wyłącznie wiersze kategorii wykorzystywanych w analizie i trzy sumy rozdziałów; pozostałych paragrafów nie przepisywano, gdyż zostały uwzględnione w sumach rozdziałów. Dane pochodzą z kolumn 5, 7 i 12 sprawozdań. Rok 2022–2025 – roczne korekty dostępne w BIP; ostatni okres 2026 r. – do 30.11.2026. W porównaniu I–XI zastosowano analogiczny okres w 2025 r.

Wczesne plany to plany po zmianach wg stanu na 31 marca 2022 i 2023 r. oraz 31 stycznia 2024, 2025 i 2026 r. Nie są to jednolicie pierwotne uchwały budżetowe.

| Wskaźnik | Obliczenie |
|---|---|
| Wykonanie planu | wykonanie / plan po zmianach × 100% |
| Zmiana planu | (późniejszy plan / wczesny plan − 1) × 100% |
| Dynamika nakładów | (wykonanie w roku B / wykonanie w roku A − 1) × 100% |
| Pozostałe wydatki | suma rozdziałów − usługi remontowe − wybrane inwestycje |
| Udział wydatków niewygasających | wydatki niewygasające / wykonanie tej samej kategorii × 100% |
| Intensywność remontów publicznych | §4270 w rozdz. 60015 i 60016 / km istniejących dróg publicznych |
| Remonty na mieszkańca | §4270 w trzech rozdziałach / liczba mieszkańców zameldowanych |

Wykonanie budżetu jest informacją księgową. Wydatków niewygasających nie dodano drugi raz do wykonania; nie utożsamia się ich z robotami odebranymi w danym roku. Różnica wykonania między listopadem a grudniem pokazuje koncentrację rozliczeń, nie kolejność fizycznego wykonywania prac.

## 2. Ceny stałe

Indeks ogólnopolski cen produkcji budowlano-montażowej przy budowie obiektów inżynierii lądowej i wodnej z GUS [8], podstawa 2022=1:

| Rok | Zmiana roczna | Indeks łańcuchowy |
|---|---:|---:|
| 2022 | — | 1,000000 |
| 2023 | 11,2% | 1,112000 |
| 2024 | 6,5% | 1,184280 |
| 2025 | 3,3% | 1,22336124 |

Wydatki realne = wydatki nominalne / indeks. Nie przypisano indeksu do niepełnego 2026 r. Indeks nie jest lokalnym koszykiem cen robót; zmiana nominalna ani realna nie stanowi pomiaru wolumenu.

## 3. Efekty rzeczowe

- Długość i powierzchnia sieci, oświetlenie i kanalizacja są stanami zasobu ewidencyjnego, a nie sumą robót wykonanych w roku.
- Szereg 2017–2023 to budowa i przebudowa według tab. 4.8 planu transportowego [14]; nie obejmuje wszystkich remontów cząstkowych. Komunikaty programu drogowego [15–17] mają inny zakres, nie łączy się ich w jeden szereg.
- Wykazy o realizacji programu wskazują odcinki objęte działaniami (również roboty w toku). Wartości „ponad” to granice, nie dokładne pomiary. Nie rozbija się podsumowania 2024–2025 na lata bez danych.
- Klasyfikacja 23 pozycji z rozdziału 5.2.1 raportu za 2025 r. [13] rozdziela pakiet sześciu przebudów na odcinki. Jest to klasyfikacja opisu zadania, nie liczba odbiorów formalnych ani ranking terminowości.
- Koszty wybranych inwestycji są wartościami całych zadań (ZDP – umowy początkowej), często wieloletnich; nie są wydatkiem pojedynczego roku. Ilorazy koszt/km i koszt/m² uwzględniają pełny zakres i nie są porównywalną ceną samego asfaltowania.
- Zdarzenia drogowe [20] analizowano w ramach jednej serii danych KMP za 2020–2024. Nie wyprowadzano związku przyczynowego z remontami.

## 4. Scenariusze kosztu jednostkowego

Hipotetyczna zmiana kosztu realnego na jednostkę = (relacja realnych nakładów 2025/2023 / hipotetyczna relacja wolumenu 2025/2023 − 1) × 100%.

To matematyczny test czułości przy założeniu porównywalnego zakresu, jakości i momentu rozliczenia. Nie zastępuje pomiaru faktycznego wolumenu prac ani rzeczywistego kosztu jednostkowego.

## 5. Kadencje i ograniczenia

Rozdziela się lata 2022–2023, 2024 (przejściowy), 2025 (pierwszy pełny rok kolejnej administracji) i niepełny 2026. Nie dzieli się budżetu roku przejściowego proporcjonalnie do liczby miesięcy sprawowania urzędu. Przy wieloletnich projektach istotne są daty przygotowania, pozyskania finansowania, zawarcia umowy, prac i odbioru.

Do pełnej oceny potrzebne są: roczne liczby odebranych zadań, wspólne jednostki km i m² w jednorodnych grupach robót, koszty porównywalne w czasie, udział finansowania zewnętrznego, jakość, gwarancje oraz harmonogramy. Braki nie są zastępowane zerami, interpolacją ani arbitralnym rankingiem administracji.

## 6. Obliczenia i weryfikowalność

Agregacja kwot wykorzystuje `Decimal`; prezentacja na wykresach i w PDF jest zaokrąglona. Pliki `wyniki/` zachowują większą precyzję obliczeniową, której nie należy utożsamiać z dokładnością pomiaru rzeczowego. Każdy wiersz wskazuje numer źródła. Testy kontrolują m.in. sumy źródłowe, brak rocznej inflacji i niewygasających wydatków za 2026 r., liczby pozycji oraz zgodność integralności wydania.
