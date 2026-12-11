import networkx as nx
from random import Random

def generate_grid(rows, cols, seed=42):
    """Genera un grafo sintetico a griglia con archi pesati

    Args:
        rows: numero di righe della griglia
        cols: numero di colonne della griglia
        seed: seed del generatore pseudocasuale, per rendere riproducibile l'assegnazione dei pesi.

    Returns:
        grafo non orientato con pesi degli archi compresi tra 50 e 150
    """
    rng = Random(seed)

    graph = nx.grid_2d_graph(rows, cols)

    for u, v in graph.edges:
        graph[u][v]["length"] = rng.randint(50,150)

    return graph


