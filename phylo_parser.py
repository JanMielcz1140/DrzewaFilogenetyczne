from io import StringIO
from Bio import Phylo


def parsuj_drzewo_biopython(drzewo: str) -> dict[str, list[str]]:
    """
    Wczytuje drzewo w formacie Newick za pomocą biblioteki Bio.Phylo
    i przekształca je do struktury słownika poddrzew kompatybilnej z core.py.
    """
    tekst = drzewo.strip()
    if not tekst.endswith(";"):
        raise ValueError("Niepoprawny format drzewa Newick (brak średnika na końcu).")

    try:
        tree = Phylo.read(StringIO(tekst), "newick")
    except Exception as exc:
        raise ValueError(f"Błąd parsowania Newick w Bio.Phylo: {exc}") from exc

    slownik: dict[str, list[str]] = {}

    def _przetworz_wezel(clade) -> str:
        if clade.is_terminal():
            if not clade.name:
                raise ValueError("Liść drzewa musi posiadać etykietę.")
            return clade.name.strip()

        dzieci = [_przetworz_wezel(child) for child in clade.clades]
        klucz = f"({','.join(dzieci)})"
        slownik[klucz] = dzieci
        return klucz

    _przetworz_wezel(tree.root)
    return slownik


def wczytaj_obiekt_phylo(drzewo: str):
    """Zwraca natywny obiekt Tree z biblioteki Bio.Phylo (np. do rysowania ASCII)."""
    tekst = drzewo.strip()
    if not tekst.endswith(";"):
        raise ValueError("Niepoprawny format drzewa Newick.")
    return Phylo.read(StringIO(tekst), "newick")
