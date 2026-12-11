import networkx as nx
from accessibilità.distance import (
    nearest_poi,
    nearest_poi_single_source,
    nearest_poi_early_stop,
    nearest_poi_multi_source
)
graph = nx.Graph()  #crea grafo non orientato

graph.add_edge("A", "B", length=100)
graph.add_edge("A", "C", length=200)
graph.add_edge("B", "C", length=150)
graph.add_edge("B", "D", length=250)
graph.add_edge("C", "E", length=300)
graph.add_edge("D", "E", length=100)
graph.add_node("F")

origins = "A","B","C","D","E","F" #punto d'origine

pois = ["D", "E"] #punti di interesse

#print("nodi:", graph.nodes())
#print("archi:", graph.edges(data=True))

results = nearest_poi_multi_source(
    graph,
    origins,
    pois,
    weight="length"
)

print("\nMulti-source Dijkstra:")
for origin, result in results.items():
    nearest, cost = result
    print(
        f"Origine:{origin},"
        f"POI:{nearest},"
        f"Costo:{cost}"
    )

# Prima implementazione
nearest_v1, cost_v1 = nearest_poi(
    graph, origin, pois, weight="length"
)

# Seconda implementazione
nearest_v2, cost_v2 = nearest_poi_single_source(
    graph, origin, pois, weight="length"
)

# Terza implementazione
nearest_v3, cost_v3 = nearest_poi_early_stop(
    graph, origin, pois, weight="length"
)

print("Dijkstra ripetuto:")
print("POI più vicino:", nearest_v1)
print("Distanza minima:", cost_v1)

print()

print("Single-source Dijkstra:")
print("POI più vicino:", nearest_v2)
print("Distanza minima:", cost_v2)

print()

print("Early-stop Dijkstra:")
print("POI più vicino:", nearest_v3)
print("Distanza minima:", cost_v3)


algorithms = [
    nearest_poi,
    nearest_poi_single_source,
    nearest_poi_early_stop    
]

test_cases = [
    ("A", ["D", "E"], ("D", 350)),
    ("B", ["D", "E"], ("D", 250)),
    ("C", ["D", "E"], ("E", 300)),
    ("A", ["E"], ("E", 450)),
    ("A", ["A", "D"], ("A", 0)),
    ("A", [], (None, float("inf"))),
    ("A", ["F"], (None, float("inf"))),
    ("A", ["F", "D"], ("D", 350))
]


for algorithm in algorithms:

    print(f"\nTest: {algorithm.__name__}")

    for test_origin, test_pois, exprected in test_cases:

        result = algorithm(
            graph,
            test_origin,
            test_pois
        )

        assert result == exprected, (
            f"Atteso: {exprected},"
            f"Ottenuto: {result}"
        )

        print (f"test superato: {result}")

print("\nTutti i test sono stati superati")


directed_graph = nx.DiGraph()

directed_graph.add_edge("A", "B", length=100)
directed_graph.add_edge("B", "D", length=250)
directed_graph.add_edge("D", "E", length=50)

results = nearest_poi_multi_source(
    directed_graph,
    origins=["A", "B", "D", "E"],
    pois=["D"]
)

print(results)