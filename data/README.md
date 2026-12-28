# Dane wejściowe

Wersja 1.0.0. Daty w formacie ISO 8601, liczby bez separatorów tysięcy, kropka dziesiętna, CSV rozdzielany przecinkami, UTF-8. Puste pole = brak wartości albo brak zastosowania; nie oznacza zera. Identyfikator `source_id` wskazuje [zrodla.csv](zrodla.csv) oraz [SOURCES.md](../SOURCES.md), a `source_ids` jest listą oddzieloną średnikami.

## Pliki i słownik

| Plik | Zakres i jednostki |
|---|---|
| `rb28s_wiersze.csv` | 65 wybranych wierszy sprawozdań; rozdział, paragraf, plan (kol. 5), wykonanie (kol. 7), niewygasające (kol. 12), strona PDF; wszystkie kwoty w PLN. |
| `plany_wczesne.csv` | Wiersze §4270 z dokumentów kwartalnych lub miesięcznych jako stan wczesny; PLN, data okresu i strona. |
| `ceny_gus.csv` | Zmiana średnioroczna w %, rok 2022 bazowy, brak indeksu 2026. |
| `infrastruktura.csv` | Stan zasobu na koniec roku; długość dróg w km, powierzchnia dróg twardych w tys. m², oświetlenie w szt., mieszkańcy zameldowani w osobach, strefy uspokojonego ruchu w km. |
| `budowa_przebudowa.csv` | Km budowy i przebudowy w jednolitej serii 2017–2023. |
| `bezpieczenstwo.csv` | Liczba kolizji i wypadków wg jednej serii danych KMP, 2020–2024. |
| `program_drogowy.csv` | Założenia i podsumowania programu; `relation=gt` to „ponad”, `eq` wartość podana wprost; pola okres, data, jednostka, definicja. |
| `projekty.csv` | Wartości zadań i dofinansowania w PLN; długość w m, pow. asfaltowa w m²; `cost_basis` określa rodzaj wartości. |
| `zadania_2025.csv` | Własna klasyfikacja pozycji rzeczowych rozdz. 5.2.1 (23 pozycje), bez utożsamiania statusu opisowego z protokołem odbioru. |
| `rowery_2025.csv` | Trzy składowe przyrostu sieci rowerowej, km. |
| `kontekst_czasowy.csv` | Daty i etapy wybranych wydarzeń, w tym wieloletniej inwestycji ZDP. Pusta dokładna data znaczy, że opis dotyczy całego roku. |
| `zrodla.csv` | Rejestr 25 dokumentów z numeracją zgodną z raportem, tytułem, lokalizatorem, URL, rodzajem i datą dostępu. |

### Ważne reguły dla Rb-28S

- `record_type=chapter_total` – wiersz oficjalnej sumy rozdziału (pole `paragraph` puste), obejmujący także paragrafy poza szczegółowym zakresem.
- `record_type=paragraph` – wiersz wybranego paragrafu; nie dodajemy go do sumy rozdziału. Do inwestycji wliczamy tylko 6050, 6057, 6059, 6370.
- `period_end` to koniec okresu narastająco od 1 stycznia. Plan dotyczy całego roku w danym stanie dokumentacji, nie tylko miesięcy do daty okresu.
- Brak wiersza §4270 w rozdz. 60017 w 2022 r. nie jest brakującym pomiarem – w źródłowym zakresie nie wykazano tego paragrafu. Tylko przy agregacji tego zakresu jego wkład wynosi 0.
- `nonexp_pln` pozostaje puste w raportach listopadowych. Nie przypisuje się im wartości rocznych.

### Wskaźniki pochodne

Wyniki generuje `analysis/export_results.py`. Opublikowane [wyniki/](../wyniki/) zawierają wartości nominalne, realne, intensywności, dynamiki, scenariusze i udziały finansowania. Liczby o większej precyzji niż źródłowe są wynikiem obliczeń, nie dodatkowym pomiarem. Pełne wzory: [METODOLOGIA.md](../METODOLOGIA.md).
