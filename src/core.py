import re

_GRUPA_WEZLOW = re.compile(r"\(([^();]*)\)")

def czytaj_drzewo(drzewo: str):
    tekst = drzewo.strip()
    while True:
        grupy = list(_GRUPA_WEZLOW.finditer(tekst))
        if not grupy:
            break
        if any(
            grupa.group(1).count(",") == 0
            or re.search(r"(^|,)\s*(?:,|$)", grupa.group(1))
            for grupa in grupy
        ):
            raise ValueError("Niepoprawny format drzewa Newick.")
        tekst = _GRUPA_WEZLOW.sub("X", tekst)

    if tekst != "X;":
        raise ValueError("Niepoprawny format drzewa Newick.")

    liście = re.findall(r"(?:\(|,)\s*([A-Za-z]+)\s*(?=,|\))", drzewo.strip())
    if len(liście) != len(set(liście)):
        raise ValueError("Liście drzewa muszą mieć unikalne nazwy.")

    return drzewo

'''
Drzewo po sparsowaniu (w obydwu przypadkach) ma następującą strukturę:
{
    "Węzeł1": ["Dziecko1", "Dziecko2", ..., "DzieckoN"],
    "Węzeł2": ["Dziecko1", "Dziecko2", ..., "DzieckoN"],
    ...
}
Pamiętając o tym że węzeł może być też dzieckiem innego węzła.
Inaczej
W słowniku, kluczami są węzły drzewa a wartościami ich BEZPOŚREDNIE dzieci.
'''

def parsuj_drzewo(drzewo: str):
    drzewo_Newick = czytaj_drzewo(drzewo).strip()
    pary = []
    otwarte_nawiasy = []

    for pozycja, znak in enumerate(drzewo_Newick):
        if znak == "(":
            otwarte_nawiasy.append(pozycja)
        elif znak == ")":
            początek = otwarte_nawiasy.pop()
            pary.append(drzewo_Newick[początek:pozycja + 1])

    słownik = {}

    for para in pary:
        zawartość = para[1:-1]
        dzieci = []
        początek = 0
        poziom = 0

        for indeks, znak in enumerate(zawartość):
            if znak == "(":
                poziom += 1
            elif znak == ")":
                poziom -= 1
            elif znak == "," and poziom == 0:
                dzieci.append(zawartość[początek:indeks].strip())
                początek = indeks + 1

        dzieci.append(zawartość[początek:].strip())
        słownik[para] = dzieci

    return słownik

'''
def ścieżka_do_liścia(drzewo: str, liść: str):
    liść = liść.strip()
    if not liść:
        raise ValueError("Liść nie może być pusty.")
    słownik = parsuj_drzewo(drzewo)
    ścieżka = [liść]
    korzeń = [x for x in słownik][-1] # Ostatni klucz to korzeń drzewa

    def znajdź_ścieżkę(aktualny_węzeł):
        for węzeł, dzieci in słownik.items():
            if aktualny_węzeł in dzieci:
                ścieżka.append(węzeł)
                return
        raise ValueError("Nie ma liścia w drzewie.")

    while ścieżka[-1] != korzeń:
        znajdź_ścieżkę(ścieżka[-1])

    return ścieżka[::-1]  # Odwrócenie kolejności, aby uzyskać ścieżkę od korzenia do liścia 
'''

def zmień_nazwę_liścia(drzewo: str, stara_nazwa: str, nowa_nazwa: str):
    stara_etykieta = stara_nazwa.strip()
    nowa_etykieta = nowa_nazwa.strip()
    if not re.match(r"^[A-Za-z]+$", stara_etykieta) or not re.match(r"^[A-Za-z]+$", nowa_etykieta):
        raise ValueError("Nazwy liści mogą składać się tylko z liter.")

    if stara_etykieta == nowa_etykieta:
        raise ValueError("Nowa nazwa liścia musi być różna od starej nazwy.")

    nowe_drzewo = drzewo.strip()
    liście = re.findall(r"(?:\(|,)\s*([A-Za-z]+)\s*(?=,|\))", nowe_drzewo)
    if stara_etykieta not in liście:
        raise ValueError("Nie znaleziono liścia o podanej nazwie w drzewie.")

    wzorzec = rf"(?:(?<=\()|(?<=,))\s*{re.escape(stara_etykieta)}\s*(?=,|\))"
    nowe_drzewo, liczba_zamian = re.subn(wzorzec, nowa_etykieta, nowe_drzewo)
    if liczba_zamian == 0:
        raise ValueError("Nie znaleziono liścia o podanej nazwie w drzewie.")

    return czytaj_drzewo(nowe_drzewo)