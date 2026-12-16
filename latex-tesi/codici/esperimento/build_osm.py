import osmnx as ox
from pathlib import Path
from time import perf_counter

from data_sources.osm import (
    build_osm_graph,
    get_graph_statistics
)


CENTER = (45.0703, 7.6869)
DISTANCE = [1000, 2000, 5000]

NETWORK_TYPE = "walk"
OUTPUT_DIR = Path("data/graphs")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

for distance in DISTANCE:
    print(f"\n ---Distanza:{distance} m ---")
    start = perf_counter()

    graph =build_osm_graph(
        area = CENTER,
        distance= distance,
        network_type= NETWORK_TYPE,
        simplify= True,
        retain_all= True
    )

    build_time = perf_counter() - start
    statistics = get_graph_statistics(graph)

    for name, value in statistics.items():
        print(f"{name}: {value}")

    print(f"Tempo di acquisizione: {build_time:.2f}s")

    graph_path = OUTPUT_DIR / (f"torino_{NETWORK_TYPE}_{distance}m.graphml")

    if not graph_path.exists():
        ox.io.save_graphml(graph,filepath=graph_path)
        print(f"grafo salvato: {graph_path}")
    else:
        print(f"file già esistente: {graph_path}")
        print("il grafo precedente non viene sovrascritto")
