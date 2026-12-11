import networkx as nx
from heapq import heappush, heappop
from itertools import count
from math import inf


def nearest_poi(graph, origin, pois, weight="length"): 

    """ Calcola separatamente il percorso minimo dall'origine verso ciascun POI e seleziona quello con costo minore 

    Args: 
        graph: grafo usato per il calcolo
        origin: nodo di origine della ricerca
        pois: collezione di punti di interesse
        weight: attributo degli archi utilizzato come costo
    
    Returns:    
        il Poi più vicino e il relativo costo minimo. restituisce (None, inf) se nessun POI è raggiungibile
    """

    nearest = None
    min_cost = float("inf")

    for poi in pois:

        try:
            cost = nx.dijkstra_path_length(
                graph,
                source=origin,
                target=poi,
                weight=weight
            )

            if cost < min_cost:
                min_cost = cost
                nearest = poi

        except nx.NetworkXNoPath:
            continue
    return nearest, min_cost

def nearest_poi_single_source(graph, origin, pois, weight="length"):
    
    """ Calcola il POI più vicino mediante single-source Dijkstra, esegue una sola ricerca dall'origine verso tutti i nodi raggiungibili, seleziona successivamente il POI con costo minore
    
    Args: 
        graph: grafo usato per il calcolo
        origin: nodo di origine della ricerca
        pois: collezione di punti di interesse
        weight: attributo degli archi utilizzato come costo
    
    Returns:    
        il Poi più vicino e il relativo costo minimo. restituisce (None, inf) se nessun POI è raggiungibile
    """

    pois = list(pois)

    if not pois:
        return None, float("inf")

    distances = nx.single_source_dijkstra_path_length(
        graph,
        source=origin,
        weight=weight
    )

    nearest = None
    min_cost = float("inf")

    for poi in pois:

        cost = distances.get(poi, float("inf"))

        if cost < min_cost:
            min_cost = cost
            nearest = poi

    return nearest, min_cost


def nearest_poi_early_stop( graph, origin, pois, weight="length"):
    
    """Calcola il POI più vicino fermandosi al primo POI estratto validamente dalla coda di priorità
    
    Args: 
        graph: grafo usato per il calcolo
        origin: nodo di origine della ricerca
        pois: collezione di punti di interesse
        weight: attributo degli archi utilizzato come costo
    
    Returns:    
        il Poi più vicino e il relativo costo minimo. restituisce (None, inf) se nessun POI è raggiungibile
    """

    targets = set(pois)

    if not targets:
        return None, inf
        
    sequence = count()
    queue = [(0, next(sequence), origin)]    #ogni elemento una tupla, l'indice è usato solo nel caso parità tra i costi 
    distances = {origin: 0}

    multigraph = graph.is_multigraph()

    while queue:

        cost, _, node = heappop(queue)

        if cost != distances[node]: 
            continue 

        if node in targets: #early stop
            return node,cost

        for neighbor, data in graph[node].items():

            if multigraph:
                edge_cost = min(
                    attrs[weight]
                    for attrs in data.values()
                )
            else:
                edge_cost = data[weight]

            new_cost = cost + edge_cost

            if new_cost < distances.get(neighbor, inf):

                distances[neighbor] = new_cost

                heappush(
                    queue,
                    (new_cost, next(sequence), neighbor)
                )
    return None, inf


def nearest_poi_multi_source( graph, origins, pois, weight ="length"):

    """Calcola i POI più vicino per più origini, durante la ricerca memorizza per ciascun nodo il costo minimo e il POI a cui è associato
        
    Args: 
        graph: grafo usato per il calcolo
        origins: collezione dei nodo di origine della ricerca
        pois: collezione di punti di interesse
        weight: attributo degli archi utilizzato come costo
    
    Returns:    
        dizionario che associa a ogni origine una tupla con il POI più vicino e il relativo costo. Le origini che non possono raggiungere alcun POI sono associate a (None, inf)
    """
    origins = list(origins)
    targets = set(pois)

    if not targets or not origins:
        return {
            origin: (None, inf)
            for origin in origins
        }

    if graph.is_directed():
        search_graph = graph.reverse(copy=False)
    else:
        search_graph = graph


    sequence = count()
    queue = []
    distances ={}
    nearest = {}

    for poi in targets:
        distances[poi] = 0
        nearest[poi] = poi

        heappush(queue, (0,next(sequence),poi))

    multigraph = search_graph.is_multigraph()

    while queue:

        cost, _, node = heappop(queue)

        if cost != distances[node]:
            continue


        for neighbor, data in search_graph[node].items():

            if multigraph:
                edge_cost =min(
                    attrs[weight]
                    for attrs in data.values()
                )

            else: 
                edge_cost = data[weight]

            new_cost = cost + edge_cost

            if new_cost < distances.get(neighbor, inf):
                distances[neighbor] = new_cost

                nearest[neighbor] = nearest[node]

                heappush(
                    queue,
                    (new_cost, next(sequence), neighbor)
                )
    return{
        origin:(
            nearest.get(origin),
            distances.get(origin, inf)
        )
        for origin in origins
    }


def run_batch(graph, origins, pois, algorithm, weight = "length"):
    """Calcola l'accessibilità per più origini. Fornisce un'interfaccia comune alle diverse strategie.
    Presuppone che gli input siamo già stati validati.
    
   Args:
        graph: Grafo utilizzato per il calcolo.
        origins: Collezione dei nodi di origine.
        pois: Collezione riutilizzabile dei punti di interesse.
        algorithm: Strategia computazionale da utilizzare.
            Valori ammessi: repeated, single_source,
            early_stop e multi_source.
        weight: attributo degli archi utilizzato come costo

    Returns:
        dizionario che associa a ogni origine una tupla con il POI più vicino e il relativo costo. Le origini che non possono raggiungere alcun POI sono associate a (None, inf)

    Raises:
        KeyError: Se il nome dell'algoritmo non è valido.
    """

    algorithms = {
        "repeated": nearest_poi,
        "single_source": nearest_poi_single_source,
        "early_stop": nearest_poi_early_stop
    }

    if algorithm == "multi_source":
        return nearest_poi_multi_source(
            graph, origins, pois, weight
        )
    function = algorithms[algorithm]

    return{
        origin: function(graph, origin, pois, weight)
        for origin in origins
    }

