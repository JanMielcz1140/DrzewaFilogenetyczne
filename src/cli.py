import argparse

from core import czytaj_drzewo, parsuj_drzewo, znajdz_sciezke_do_liscia

def main() -> str:
    parser = argparse.ArgumentParser(prog="PhyloTree")
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument("-t", "--tree", help="Drzewo w formacie Newick")
    input_group.add_argument("-f", "--file", help="Plik tekstowy zawierający jedno drzewo")
    parser.add_argument("-o", "--old", help="Stara nazwa gałęzi, która ma zostać zmieniona")
    parser.add_argument("-n", "--new", help="Nowa nazwa gałęzi, która ma zostać zmieniona")
    parser.add_argument("--output", help="Ścieżka do pliku, w którym zostanie zapisane drzewo")
    args = parser.parse_args()

    if bool(args.old) != bool(args.new):
            raise ValueError("Oba argumenty --old i --new muszą być podane razem lub nie podawane wcale.")

    if args.file:#Wpuszczanie drzewa do czytaj_drzewo
        with open(args.file, encoding="utf-8") as tree_file:
            return czytaj_drzewo(tree_file.read())
    #return czytaj_drzewo(args.tree)

    return print(parsuj_drzewo(args.tree))


if __name__ == "__main__":
    main()
