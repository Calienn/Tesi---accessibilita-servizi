import osmnx as ox
import networkx as nx
from math import isfinite


def build_osm_graph(area:str | tuple[float,float],*, distance:float| None= None, network_type: str = "walk", simplify: bool = True, retain_all: bool = True) -> nx.MultiDiGraph:
    """Costruisce una rete stradale utilizzando i dati geografici di OSM

    Args:
        area: nome di una località oppure coordinate geografiche del punto centrale, espresse come coppia( latitudine, longitudine)
        distance: distanza in metri dal punto centrale utilizzata per delimitare l'area geografica
        network:type: modalità di trasporto della rete, ad esempio walk, drive, bike ecc..
        simplify: indica se applicare o meno la semplificazione topologica del grafo
        retain_all: indica se mantenere tutte le componenti oppure soltato la componente debolmente connessa più grande

    Returns: 
        MultiDiGraph contenente la rete stradale i relativi attributi geografici e i pesi

    Raises:
        ValueError: se la distanza è mancante, non valida.
    """

    if isinstance(area, str):
        if distance is not None:
            raise ValueError("la distanza non è necessaria quando si specifica una località")


        return ox.graph.graph_from_place(
            query=area,
            network_type=network_type,
            simplify=simplify,
            retain_all=retain_all
        )

    if( distance is None or not isfinite(distance) or distance <= 0):
        raise ValueError("specificare una distanza positiva e finita")

    return ox.graph_from_point(
        center_point= area,
        dist= distance,
        dist_type="bbox",
        network_type=network_type,
        simplify=simplify,
        retain_all=retain_all
    )



def get_graph_statistics(graph: nx.MultiDiGraph)-> dict[str,int | float]:
    """Calcola le statistiche principali di una rete stradale orientata

    Args: 
        graph: multigrafo orientato da analizzare
    
    Returns: 
        Dizionario contenente il numero di nodi, archi, componenti debolmente connesse,
        la dimensione della componente principale e la relativa percentuale
    Raises:
        ValueError: se il grafo non contiene nodi
    """

    num_edges = graph.number_of_edges()
    num_nodes = graph.number_of_nodes()

    if num_nodes == 0:
        raise ValueError("il grafo è vuoto")

    num_components = 0
    largest_size = 0

    for component in nx.weakly_connected_components(graph):
        num_components += 1
        largest_size = max(largest_size, len(component))

    percentage = largest_size / num_nodes * 100

    return{
        "num_nodes" : num_nodes,
        "num_edges" : num_edges,
        "num_components" : num_components,
        "largest_component_size": largest_size,
        "largest_component_percentage": percentage
    }


