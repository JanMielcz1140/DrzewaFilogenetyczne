import sys
from pathlib import Path

import pytest


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from core import (
    czytaj_drzewo,
    parsuj_drzewo,
    ścieżka_do_liścia,
    zmień_nazwę_liścia,
)


@pytest.mark.parametrize(
    "drzewo",
    [
        "(A,B);",
        "(A,(B,C));",
        " ((A, B), C); ",
    ],
)
def test_czytaj_drzewo_poprawne_formaty(drzewo):
    assert czytaj_drzewo(drzewo) == drzewo


@pytest.mark.parametrize(
    "drzewo",
    [
        "A;",
        "(A);",
        "(A,B",
        "A,B;",
        "(A,,B);",
        "((A,B),C",
    ],
)
def test_czytaj_drzewo_odrzuca_niepoprawny_format(drzewo):
    with pytest.raises(ValueError, match="Niepoprawny format drzewa Newick"):
        czytaj_drzewo(drzewo)


@pytest.mark.parametrize(
    "drzewo",
    [
        "(A,A);",
        "((A,B),A);",
    ],
)
def test_czytaj_drzewo_odrzuca_powtorzone_liscie(drzewo):
    with pytest.raises(ValueError, match="unikalne nazwy"):
        czytaj_drzewo(drzewo)


def test_parsuj_drzewo_dla_prostej_struktury():
    assert parsuj_drzewo("(A,(B,C));") == {
        "(B,C)": ["B", "C"],
        "(A,(B,C))": ["A", "(B,C)"],
    }


def test_parsuj_drzewo_dla_trzech_poziomow():
    wynik = parsuj_drzewo("((A,B),(C,D));")

    assert wynik["(A,B)"] == ["A", "B"]
    assert wynik["(C,D)"] == ["C", "D"]
    assert wynik["((A,B),(C,D))"] == ["(A,B)", "(C,D)"]


@pytest.mark.parametrize("lisc", ["", "   "])
def test_sciezka_do_liscia_odrzuca_pusta_nazwe(lisc):
    with pytest.raises(ValueError, match="Liść nie może być pusty"):
        ścieżka_do_liścia("(A,(B,C));", lisc)


def test_sciezka_do_liscia_dla_liscia_wewnetrznej_galezi():
    assert ścieżka_do_liścia("(A,(B,C));", "C") == [
        "(A,(B,C))",
        "(B,C)",
        "C",
    ]


def test_sciezka_do_liscia_dla_prostej_galezi():
    assert ścieżka_do_liścia("(A,B);", "A") == ["(A,B)", "A"]


def test_sciezka_do_liscia_odrzuca_nieistniejacego_liscia():
    with pytest.raises(ValueError, match="Nie ma liścia"):
        ścieżka_do_liścia("(A,B);", "C")


def test_zmien_nazwe_liscia_z_zachowaniem_formatu():
    assert zmień_nazwę_liścia("((A,B),C);", "A", "X") == "((X,B),C);"


def test_zmien_nazwe_liscia_usuwa_biale_znaki_z_nazw():
    assert zmień_nazwę_liścia("(A,B);", " A ", " X ") == "(X,B);"


@pytest.mark.parametrize(
    ("stara", "nowa"),
    [
        ("A1", "X"),
        ("A", "X1"),
        ("", "X"),
        ("A", ""),
        ("A!", "X"),
    ],
)
def test_zmien_nazwe_liscia_odrzuca_niedozwolone_nazwy(stara, nowa):
    with pytest.raises(ValueError, match="tylko z liter"):
        zmień_nazwę_liścia("(A,B);", stara, nowa)


def test_zmien_nazwe_liscia_odrzuca_taka_sama_nazwe():
    with pytest.raises(ValueError, match="musi być różna"):
        zmień_nazwę_liścia("(A,B);", "A", "A")


def test_zmien_nazwe_liscia_odrzuca_nieistniejacego_liscia():
    with pytest.raises(ValueError, match="Nie znaleziono liścia"):
        zmień_nazwę_liścia("(A,B);", "C", "X")