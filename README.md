# Infrastruktura drogowa Legnicy 2022–2026

Analiza porównawcza wydatków budżetowych, inwestycji drogowych, efektów rzeczowych oraz efektywności nakładów na infrastrukturę drogową Legnicy w latach 2022–2026, oparta na publicznie dostępnych dokumentach źródłowych.

**Wersja 1.0.0 • Stan analizy: 28 grudnia 2026 r., godz. 15:39 CET**

> [**Przejdź do pełnego raportu PDF (12 stron)**](raport.pdf) · [Źródła](SOURCES.md) · [Metodologia](METODOLOGIA.md) · [Dane](data/README.md)

## Cel i zakres

Celem jest porównanie dostępnych informacji o nakładach finansowych i efektach rzeczowych, z uwzględnieniem zmian cen, długości sieci, rodzaju robót oraz wieloletniego cyklu inwestycyjnego. Analiza nie utożsamia wielkości budżetu z efektywnością ani nie przypisuje automatycznie całego przedsięwzięcia administracji sprawującej urząd w roku jego rozliczenia.

Finanse obejmują pełne lata 2022–2025 oraz stan na **30 listopada 2026 r.**; dane rzeczowe obejmują raporty roczne do 2025 r. i komunikaty dotyczące programu w 2026 r. Rok 2024 jest rokiem przejściowym (zmiana prezydenta 7 maja).

## Najważniejsze wyniki

| Rok | Wykonanie §4270 (mln zł) | Inwestycje¹ (mln zł) | Wszystkie wydatki w trzech rozdziałach² (mln zł) |
|---|---:|---:|---:|
| 2022 | 2,12 | 75,31 | 85,25 |
| 2023 | 3,01 | 102,59 | 114,97 |
| 2024 | 5,48 | 57,92 | 76,73 |
| 2025 | 10,25 | 63,60 | 92,39 |
| 2026 (I–XI) | 9,64 | 42,71 | 68,20 |

¹ §6050, 6057, 6059 i 6370. ² Rozdziały 60015, 60016 i 60017, nie cały dział Transport i łączność. Źródła [1–4, 7]. Rok 2026 nie jest pełnym rokiem i nie należy bez zastrzeżeń porównywać go z wynikiem całorocznym.

![Struktura wydatków w pełnych latach](wykresy/mix.png)

Wydatki na usługi remontowe w 2025 r. były 3,40 razy wyższe nominalnie oraz ok. 3,09 razy wyższe realnie niż w 2023 r. W tym samym czasie suma wszystkich wydatków trzech rozdziałów drogowych była o 19,6% niższa. Wzrost finansowania w §4270 nie przesądza o proporcjonalnej zmianie liczby ukończonych prac.

![Porównanie identycznych okresów – I–XI 2025 i 2026](wykresy/matched.png)

Rzetelna ocena efektywności wymaga jednolitej ewidencji odebranych odcinków, powierzchni robót, rodzaju prac, kosztów jednostkowych oraz ich jakości. Dostępne szeregi rzeczowe mają odmienne definicje, dlatego raport zachowuje rozróżnienie między budową, przebudową, remontem i objęciem drogi programem.

## Zawartość repozytorium

| Element | Zawartość |
|---|---|
| [raport.pdf](raport.pdf) | Wersja publikacyjna raportu z aktywnymi odnośnikami do źródeł |
| [data/](data/) | Dane wejściowe CSV, w tym 65 wybranych wierszy Rb-28S, plany wczesne, infrastruktura, projekty i rejestr 25 źródeł |
| [wyniki/](wyniki/) | Obliczone agregaty, porównania, koszty, statusy i scenariusze |
| [wykresy/](wykresy/) | 10 wykresów PNG z raportu |
| [analysis/](analysis/) | Kod agregacji (Decimal), eksportu wyników i odtworzenia PDF |
| [tests/](tests/) | Testy danych, obliczeń i spójności wydania |
| [METODOLOGIA.md](METODOLOGIA.md) | Definicje, wzory i ograniczenia |
| [SOURCES.md](SOURCES.md) | Pełny wykaz źródeł i bezpośrednie odnośniki |
| [CHANGELOG.md](CHANGELOG.md) | Historia wersji |
| [SHA256SUMS](SHA256SUMS) | Sumy kontrolne opublikowanych plików danych i wyników |

## Jak odtworzyć wyniki

Python 3.12; kod agregacji i eksportu wykorzystuje wyłącznie bibliotekę standardową. Odtworzenie wykresów i raportu wymaga pakietów z `requirements.txt`.

```bash
python -m venv .venv
# Linux / macOS:
source .venv/bin/activate
# Windows PowerShell (zamiast poprzedniego polecenia):
# .\.venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python analysis/export_results.py
python analysis/generate_report.py
```

Pliki wynikowe zostaną wygenerowane w katalogu `build/`; wersja publikacyjna PDF i wykresy pozostają niezmienione. Na sprawdzonym środowisku wszystkie wykresy odtworzyły się identycznie pikselowo, a tekst wygenerowanego PDF-u był zgodny z tekstem wersji publikacyjnej. Niezależnie od tego metadane PDF, wersje fontów lub środowisko renderowania mogą wpłynąć na identyczność bajtową.

Wersja 1.0.0 jest zamrożonym stanem analizy. Przy nowych danych wymagana jest redakcja części opisowej raportu, dat i wniosków; sam generator nie wyciąga automatycznie nowych wniosków.

## Aktualizacje i korekty

Zgłoszenia merytoryczne, uwagi do danych i informacje o nowych dokumentach można przekazać przez [Issues](https://github.com/zadorozny-jaroslaw/legnica-infrastruktura-drogowa-2022-2026/issues). Wskazówki dotyczące dokumentowania zmian znajdują się w [CONTRIBUTING.md](CONTRIBUTING.md). Pełne rozliczenie 2026 r. wymaga odrębnej aktualizacji po udostępnieniu odpowiednich sprawozdań.

**Sugerowany zapis przy cytowaniu:** „Infrastruktura drogowa Legnicy 2022–2026”, wersja 1.0.0, stan na 28.12.2026 r., [repozytorium](https://github.com/zadorozny-jaroslaw/legnica-infrastruktura-drogowa-2022-2026), odpowiednia strona raportu lub numer źródła.

Informacja o materiałach źródłowych i licencji: [RIGHTS.md](RIGHTS.md).
