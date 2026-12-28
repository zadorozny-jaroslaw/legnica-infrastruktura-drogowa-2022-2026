# Korekty i aktualizacja

Zgłoszenia powinny dotyczyć konkretnych danych, źródeł lub metodologii.

## Jak zgłosić rozbieżność

1. Wskaż stronę raportu, plik CSV lub nazwę wskaźnika oraz rok/okres.
2. Podaj wartość obecną i proponowaną korektę lub przyczynę wątpliwości.
3. Dołącz odnośnik do źródła, jego datę, wersję, stronę i wiersz tabeli.
4. Wyjaśnij, czy różnica dotyczy definicji, okresu, błędu przepisywania czy obliczenia.

## Aktualizacja danych

1. Zachowaj poprzednią wersję oraz datę okresu. Dopisz nowe źródło do `data/zrodla.csv` i `SOURCES.md`.
2. Dodaj dane wejściowe z odpowiednimi numerami źródeł. Nie zastępuj nieznanych wartości zerami. Porównuj te same okresy i kategorie.
3. Zaktualizuj funkcje modelu, jeśli zmienia się zakres lat, klasyfikacja lub definicja. Uruchom testy agregacji.
4. Odtwórz wyniki i wykresy. Zaktualizuj tekst raportu, daty, opisy, przykłady, wnioski, README i metodologię. Generator zawiera część tekstową ustaloną dla wersji 1.0.0, dlatego wymaga przeglądu przy nowej wersji.
5. Sprawdź każdy wykres i PDF; zachowaj oddzielnie poprzednie wydanie. Skopiuj zweryfikowany PDF, wykresy i wyniki z katalogu `build/` do katalogów publikacyjnych.
6. Zaktualizuj oczekiwane wartości testów, `CHANGELOG.md` oraz sumy kontrolne przez `python analysis/manifest.py --write`. Utwórz tag / wydanie dla spójnego zestawu plików.

Dyskusja powinna rozdzielać interpretację polityki budżetowej od zweryfikowanych faktów. Nie należy traktować nakładów, komunikatów o rozpoczęciu robót ani stanu zasobu jako samodzielnego pomiaru efektywności.
