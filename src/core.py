import re

_GRUPA_WEZLOW = re.compile(r"\(([^();]*)\)")

def czytaj_drzewo(drzewo: str):
    tekst = drzewo.strip()
    while True:
        grupy = list(_GRUPA_WEZLOW.finditer(tekst))
        if not grupy:
            break
        if any(grupa.group(1).count(",") == 0 for grupa in grupy):
            raise ValueError("Niepoprawny format drzewa Newick.")
        tekst = _GRUPA_WEZLOW.sub("X", tekst)

    if tekst != "X;":
        raise ValueError("Niepoprawny format drzewa Newick.")

    liście = re.findall(r"(?:\(|,)\s*([A-Za-z]+)\s*(?=,|\))", drzewo.strip())
    if len(liście) != len(set(liście)):
        raise ValueError("Liście drzewa muszą mieć unikalne nazwy.")

    return drzewo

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
        zawarte_pary = [
            dziecko
            for dziecko in pary
            if dziecko != para and dziecko in para
        ]
        tekst_bez_poddrzew = para
        for poddrzewo in sorted(zawarte_pary, key=len, reverse=True):
            tekst_bez_poddrzew = tekst_bez_poddrzew.replace(poddrzewo, ",", 1)

        dzieci = zawarte_pary + re.findall(r"[A-Za-z]+", tekst_bez_poddrzew)
        słownik[para] = dzieci

    return słownik
