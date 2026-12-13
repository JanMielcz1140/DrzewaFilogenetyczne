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

    return drzewo
