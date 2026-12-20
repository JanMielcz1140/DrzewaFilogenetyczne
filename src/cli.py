import argparse

def main() -> str:
    parser = argparse.ArgumentParser(prog="PhyloTree")
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument("-t", "--tree", help="Drzewo w formacie Newick")
    input_group.add_argument("-f", "--file", help="Plik tekstowy zawierający jedno drzewo")
    parser.add_argument("-p", "--parser", help="Użyj własnego parsera do drzewa Newick (domyślnie używany jest parser z biblioteki Biopython)", action="store_true")
    parser.add_argument("-o", "--old", help="Stara nazwa gałęzi, która ma zostać zmieniona")
    parser.add_argument("-n", "--new", help="Nowa nazwa gałęzi, która ma zostać zmieniona")
    parser.add_argument("--output", help="Ścieżka do pliku, w którym zostanie zapisane drzewo")
    args = parser.parse_args()

    czy_podano_stara_nazwe = args.old is not None
    czy_podano_nowa_nazwe = args.new is not None
    if czy_podano_stara_nazwe != czy_podano_nowa_nazwe:
        parser.error("Argumenty --old i --new muszą być podane razem.")

    if args.file is not None:
        with open(args.file, encoding="utf-8") as tree_file:
            drzewo = tree_file.read()
    else:
        drzewo = args.tree

    if czy_podano_stara_nazwe and czy_podano_nowa_nazwe:
        from core import zmień_nazwę_liścia
        drzewo = zmień_nazwę_liścia(drzewo, args.old, args.new)

    if args.parser is not None:
        from core import parsuj_drzewo
        drzewo_sparsowane = parsuj_drzewo(drzewo)
    from phylo_parser import parsuj_drzewo_biopython
    drzewo_sparsowane = parsuj_drzewo_biopython(drzewo)
    

    if args.output is not None:
        from visualizer import zapisz_wizualizacje_html
        zapisz_wizualizacje_html(drzewo_sparsowane, args.output)
        return

    from visualizer import wypisz_na_stdout
    wypisz_na_stdout(drzewo_sparsowane)


if __name__ == "__main__":
    main()
