# drzewa filogenetyczne (newick)

program w pythonie do wczytywania, parsowania, modyfikacji etykiet liści oraz wizualizacji drzew filogenetycznych w formacie newick.

## wymagania i instalacja

```bash
python3 -m venv .venv
source .venv/bin/activate  # windows: .venv\scripts\activate
pip install -r requirements.txt
```

## użycie

program wymaga podania **dokładnie jednej** opcji wejściowej (`-t` albo `-f`):

* drzewo przekazane jako argument:
  ```bash
  python3 src/cli.py -t "((a,c),b);"
  ```
* drzewo wczytane z pliku tekstowego:
  ```bash
  python3 src/cli.py -f in.txt
  ```
* zmiana etykiety liścia (opcje `-o` i `-n` muszą być podane razem):
  ```bash
  python3 src/cli.py -f in.txt -o a -n z
  ```
* parsowanie za pomocą własnego parsera (domyślnie parser z biopythona):
  ```bash
  python3 src/cli.py -f in.txt -p
  ```
* zapis interaktywnej wizualizacji drzewa do pliku html:
  ```bash
  python3 src/cli.py -f in.txt --output out
  ```

## format wyjściowy i wizualizacja

* **domyślnie (`stdout`):** program wypisuje drzewo w formacie newick oraz czytelną tekstową strukturę drzewa w konsoli.
* **opcja `--output out`:** program buduje graf skierowany (`networkx`) i zapisuje interaktywną wizualizację kladogramu w pliku **html** (`out.html`) przy użyciu biblioteki `plotly`.

## parser i struktura danych

* `src/core.py` — własny parser newick budujący słownik poddrzew, walidacja formatu, wyznaczanie ścieżki do liścia oraz zmiana etykiety liścia.
* `src/phylo_parser.py` — alternatywny parser wykorzystujący `bio.phylo` z biblioteki biopython, zwracający tę samą strukturę słownika.
* `src/visualizer.py` — obsługa wypisywania na `stdout` oraz eksportu wizualizacji do html (`networkx` + `plotly`).

## założenia projektu

* Drzewo Newick, które przyjmujemy nie zawiera etykiet, długości krawędzi, ani pustych nazw.
* Nazwy liści mogą składać się tylko ze słów zawierających litery angielskiego alfabetu (w tym pojedyncze litery).
* Nie ma liści o tych samych nazwach. Jest to też uwzględnione przy zmianie nazwy liścia, nie pozwalając na duplikaty.
* Parser biopythona finalnie zwraca drzewo w takim samym formacie co własny parser.

## testy jednostkowe

```bash
pytest
```
