import networkx as nx

from math import isfinite
from numbers import Real
def validate_inputs(graph, origins, pois, weight = "length"):
    """Valida gli input necessari al calcolo dell'accessibilità
    Verifica l'esistenza delle origini e dei POI. Controlla che tutti gli archi abbiano un peso numerico finito e non negativo

    Args:  
        graph: grafo utilizzato per il calcolo
        origins: collezione dei nodi di origine
        pois: collezione dei nodi di poi
        weight: attributo degli archi usato come costo
    
    Returns:
        tupla contenente le origini e i POI validati

    Raises:
        nx.NodeNotFound: Se un'origine o un POI non è presente nel grafo
        ValueError: se un arco non possiede l'attributo richiesto oppure presenta un peso non valido
    """
    origins = tuple(origins)
    pois = tuple(pois)

    for node in origins + pois:
        if node not in graph:
            raise nx.NodeNotFound(
                f"Nodo inesistente: {node}"
            )

    for u,v, data in graph.edges(data= True):
        if weight not in data:
            raise ValueError(
                F"Peso{weight} mancante: {u} -> {v}"
            )

        cost = data[weight]

        if(
            isinstance(cost, bool)
            or not isinstance( cost, Real)
            or not isfinite(cost)
            or cost < 0
        ):
            raise ValueError(
                f"Peso non valido: {u} -> {v} : {cost}"

            )

    return origins, pois