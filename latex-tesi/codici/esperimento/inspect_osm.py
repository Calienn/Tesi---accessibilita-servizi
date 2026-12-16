
#TEST DI PROVA DA NON CONSIDERARE

import osmnx as ox
import networkx as nx
from math import isfinite, isclose
from numbers import Real
from pathlib import Path

CENTER = (45.0703, 7.6869)
DISTANCE = 1000

graph = ox.graph.graph_from_point (
    center_point= CENTER,
    dist= DISTANCE,
    dist_type="bbox",
    network_type="walk",
    simplify=True,
    retain_all=True
)

print("Tipo:", type(graph))
print("Numero di nodi:", graph.number_of_nodes())
print("Numero di archi:", graph.number_of_edges())
print("Orientato:", graph.is_directed())
print("Multigrafo:", graph.is_multigraph())
print("CRS:", graph.graph.get("crs"))

#analisi nodo
node_id, node_data = next(iter(graph.nodes(data=True)))

print("\n ANALISI NODO ")
print("ID:",node_id)
print("Attributi:", node_data)

#analisi arco

u,v,key,edge_data = next(iter(graph.edges(keys=True,data=True)))

print("\n ANALISI ARCO")
print("Nodo di partenza",u)
print("Nodo di arrivo",v)
print("Chiave",key)
print("Attributi",edge_data)

print ("\n Analisi arco inverso")
print(graph.get_edge_data(v,u))

#controllo arco con geometria

for u1,v1,k1,data in graph.edges(keys=True, data= True):
    if "geometry" in data:
        print ("\nArco con geometria")
        print(data)
        break



componets = list ( nx.weakly_connected_components(graph))
componet_sizes = sorted([len(component) for component in componets], reverse=True)

print("\nAnalisi componenti connesse")
print("num di componenti:", len(componets))
print("Dim delle componenti:", componet_sizes)


largest_size = componet_sizes[0]
percentage= largest_size / graph.number_of_nodes()*100

print("nodi nella componente principale", largest_size)
print(f"percentuale componente principale:{percentage:.2f}%")
print("num di componenti fortemente connesse", nx.number_strongly_connected_components(graph))

invalid_weights =[]
for u,v,key, data in graph.edges(keys=True, data=True):

    cost = data.get("length")   #modificabile 

    if( 
        isinstance(cost, bool)
        or not isinstance(cost,Real)
        or not isfinite(cost)
        or cost <0
    ): invalid_weights.append((u,v,key,cost))

print("\nAnalisi Pesi")
print("Archi con peso non valido", len(invalid_weights))

if invalid_weights:
    print("Esempi:", invalid_weights[:5])
    raise ValueError("il grafo contiene pesi non validi")

min_weights={}

for u,v,key, data in graph.edges(keys=True, data=True):
    cost = data["length"]
    if (u,v) not in min_weights:
        min_weights[(u,v)]= cost
    else:
        min_weights[(u,v)] = min ( min_weights[(u,v)], cost)


print("\n Analisi delle connessioni")
print("numero di coppie orientate", len(min_weights))


missing_reverse = []
asymmetric_weights = []

for (u,v), cost in min_weights.items():
    if (v,u) not in min_weights:
        missing_reverse.append((u,v))

    else:
        reverse_cost = min_weights[(v,u)]

        if not isclose(cost, reverse_cost,rel_tol= 1e-9,abs_tol= 1e-6):
            asymmetric_weights.append((u,v,cost,reverse_cost))

print("\n ANALISI DELLA BIDIREZIONALITA")
print("coppie senza connessione inversa:", len(missing_reverse))
print("coppie con costi minimi asimmetrici:", len(asymmetric_weights))

if missing_reverse:
    print("esempi:", missing_reverse[:5])

if asymmetric_weights:
    print("esempi:", asymmetric_weights[:5])
    

project_root = Path(__file__).resolve().parents[1]

graph_path = ( 
    project_root
    / "data"
    / "graphs"
    / "torino_wal_1000m.graphml"
)

graph_path.parent.mkdir( parents = True, exist_ok=True)

ox.io.save_graphml(graph, filepath=graph_path)
print("\nGrafo salvato in:", graph_path)

loaded_graph = ox.io.load_graphml(filepath=graph_path)

print("Analisi grafo caricato")
print("tipo:", type(loaded_graph))
print("Nodi:", loaded_graph.number_of_nodes())
print("Archi:", loaded_graph.number_of_edges())
print("CRS:", loaded_graph.graph.get("crs"))


