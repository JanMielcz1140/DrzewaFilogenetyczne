from pathlib import Path
import networkx as nx
import plotly.graph_objects as go


def zbuduj_graf(slownik_drzewa: dict[str, list[str]]) -> tuple[nx.DiGraph, str]:
    """
    Przekształca słownik poddrzew (z core.py / phylo_parser.py) na graf skierowany networkx
    oraz wyznacza węzeł korzenia (root).
    """
    if not slownik_drzewa:
        raise ValueError("Słownik drzewa jest pusty.")

    graf = nx.DiGraph()
    wszystkie_dzieci: set[str] = set()

    for rodzic, dzieci in slownik_drzewa.items():
        graf.add_node(rodzic, is_leaf=False)
        for dziecko in dzieci:
            wszystkie_dzieci.add(dziecko)
            is_leaf = dziecko not in slownik_drzewa
            graf.add_node(dziecko, is_leaf=is_leaf)
            graf.add_edge(rodzic, dziecko)

    korzenie = [wezel for wezel in slownik_drzewa if wezel not in wszystkie_dzieci]
    if len(korzenie) != 1:
        raise ValueError("Nie udało się jednoznacznie wyznaczyć korzenia drzewa.")

    return graf, korzenie[0]


def wypisz_na_stdout(slownik_drzewa: dict[str, list[str]]) -> str:
    """
    Wypisuje czytelny schemat drzewa oraz jego zapis Newick na standardowe wyjście (stdout).
    Zwraca wygenerowany tekst (ułatwia to pisanie testów jednostkowych).
    """
    graf, korzen = zbuduj_graf(slownik_drzewa)
    linie: list[str] = [f"Drzewo (Newick): {korzen};", "Struktura:"]

    def _rysuj_galaz(wezel: str, prefiks: str = "", czy_ostatni: bool = True, czy_korzen: bool = True):
        etykieta = wezel if graf.nodes[wezel].get("is_leaf") else "[węzeł]"
        if czy_korzen:
            linie.append(f"  {etykieta}")
        else:
            znacznik = "└── " if czy_ostatni else "├── "
            linie.append(f"  {prefiks}{znacznik}{etykieta}")

        dzieci = list(graf.successors(wezel))
        nowy_prefiks = prefiks + ("    " if czy_korzen or czy_ostatni else "│   ")
        for idx, dziecko in enumerate(dzieci):
            _rysuj_galaz(dziecko, nowy_prefiks, idx == len(dzieci) - 1, czy_korzen=False)

    _rysuj_galaz(korzen)
    wynik = "\n".join(linie)
    print(wynik)
    return wynik


def zapisz_wizualizacje_html(slownik_drzewa: dict[str, list[str]], sciezka_wyjsciowa: str) -> Path:
    """
    Tworzy interaktywną wizualizację drzewa przy użyciu networkx i plotly,
    a następnie zapisuje ją do pliku HTML.
    """
    graf, korzen = zbuduj_graf(slownik_drzewa)

    # Obliczanie współrzędnych (x = głębokość, y = pozycja w pionie)
    pozycje: dict[str, tuple[float, float]] = {}
    licznik_lisci = 0

    def _oblicz_pozycje(wezel: str, glebokosc: int = 0) -> float:
        nonlocal licznik_lisci
        dzieci = list(graf.successors(wezel))
        if not dzieci:
            y = float(licznik_lisci)
            licznik_lisci += 1
            pozycje[wezel] = (float(glebokosc), y)
            return y

        wspolrzedne_y = [_oblicz_pozycje(dziecko, glebokosc + 1) for dziecko in dzieci]
        y_srodek = sum(wspolrzedne_y) / len(wspolrzedne_y)
        pozycje[wezel] = (float(glebokosc), y_srodek)
        return y_srodek

    _oblicz_pozycje(korzen)

    # Krawędzie (linie prostokątne typu kladogram)
    edge_x: list[float | None] = []
    edge_y: list[float | None] = []
    for rodzic, dziecko in graf.edges():
        x0, y0 = pozycje[rodzic]
        x1, y1 = pozycje[dziecko]
        edge_x.extend([x0, x0, x1, None])
        edge_y.extend([y0, y1, y1, None])

    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        mode="lines",
        line=dict(color="#555555", width=2),
        hoverinfo="none",
    )

    # Węzły i etykiety liści
    node_x = [pozycje[w][0] for w in graf.nodes()]
    node_y = [pozycje[w][1] for w in graf.nodes()]
    etykiety = [w if graf.nodes[w].get("is_leaf") else "" for w in graf.nodes()]
    kolory = ["#2E86AB" if graf.nodes[w].get("is_leaf") else "#A23B72" for w in graf.nodes()]

    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers+text",
        text=etykiety,
        textposition="middle right",
        textfont=dict(size=14),
        marker=dict(size=12, color=kolory),
        hovertext=[w for w in graf.nodes()],
        hoverinfo="text",
    )

    fig = go.Figure(data=[edge_trace, node_trace])
    fig.update_layout(
        title="Wizualizacja drzewa filogenetycznego",
        showlegend=False,
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-0.5, max(node_x) + 1.0]),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        plot_bgcolor="white",
    )

    sciezka = Path(sciezka_wyjsciowa)
    if sciezka.suffix.lower() != ".html":
        sciezka = sciezka.with_suffix(".html")

    fig.write_html(str(sciezka))
    return sciezka
