import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from phylo_parser import parsuj_drzewo_biopython, wczytaj_obiekt_phylo
from visualizer import zbuduj_graf, wypisz_na_stdout, zapisz_wizualizacje_html


def test_parsuj_drzewo_biopython_zwraca_poprawny_slownik():
    wynik = parsuj_drzewo_biopython("((a,c),b);")
    assert wynik == {
        "(a,c)": ["a", "c"],
        "((a,c),b)": ["(a,c)", "b"],
    }


def test_parsuj_drzewo_biopython_odrzuca_brak_srednika():
    with pytest.raises(ValueError, match="brak średnika"):
        parsuj_drzewo_biopython("((a,c),b)")


def test_wczytaj_obiekt_phylo_zwraca_drzewo_biopython():
    tree = wczytaj_obiekt_phylo("((a,c),b);")
    terminale = [clade.name for clade in tree.get_terminals()]
    assert terminale == ["a", "c", "b"]


def test_zbuduj_graf_wyznacza_korzen_i_liscie():
    slownik = {"(a,c)": ["a", "c"], "((a,c),b)": ["(a,c)", "b"]}
    graf, korzen = zbuduj_graf(slownik)
    assert korzen == "((a,c),b)"
    assert graf.nodes["a"]["is_leaf"] is True
    assert graf.nodes["(a,c)"]["is_leaf"] is False


def test_zbuduj_graf_odrzuca_pusty_slownik():
    with pytest.raises(ValueError, match="pusty"):
        zbuduj_graf({})


def test_wypisz_na_stdout_zawiera_newick_i_liscie(capsys):
    slownik = {"(z,c)": ["z", "c"], "((z,c),b)": ["(z,c)", "b"]}
    wynik = wypisz_na_stdout(slownik)
    captured = capsys.readouterr()

    assert "((z,c),b);" in captured.out
    assert "z" in captured.out
    assert "c" in captured.out
    assert "b" in captured.out
    assert wynik.strip() == captured.out.strip()


def test_zapisz_wizualizacje_html_tworzy_plik(tmp_path):
    slownik = {"(a,c)": ["a", "c"], "((a,c),b)": ["(a,c)", "b"]}
    wyjscie = tmp_path / "wykres"
    sciezka = zapisz_wizualizacje_html(slownik, str(wyjscie))

    assert sciezka.exists()
    assert sciezka.suffix == ".html"
    tresc = sciezka.read_text(encoding="utf-8")
    assert "Wizualizacja drzewa filogenetycznego" in tresc
