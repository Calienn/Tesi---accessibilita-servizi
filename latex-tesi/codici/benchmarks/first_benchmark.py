import networkx as nx

from random import Random
from time import perf_counter
from statistics import median
from math import isclose

from accessibilità.distance import run_batch
from accessibilità.validation import validate_inputs
from benchmarks.synthetic import generate_grid


ROWS = 20
COLS = 20

N_ORIGINS = 5
POI_COUNTS = [1,5,10,20,50]

REPETITIONS = 7
SEED = 42

ALGORITHMS = [
    "repeated",
    "single_source",
    "early_stop",
    "multi_source"
]



graph = generate_grid(ROWS,COLS,SEED)

rng = Random(SEED)
nodes = list(graph.nodes)

sample = rng.sample(nodes, N_ORIGINS+ max(POI_COUNTS))

origins = sample[:N_ORIGINS]
poi_pool = sample[N_ORIGINS:]

print("num di nodi:", graph.number_of_nodes())
print("num di archi:", graph.number_of_edges())
print("num di origini:", len(origins))


for n_pois in POI_COUNTS:

    pois = poi_pool[:n_pois]

    origins, pois = validate_inputs(
        graph, origins, pois
    )

    print("Origini:", len(origins))
    print("POI effettivi:", len(pois))

    assert len(origins) == N_ORIGINS
    assert len(pois) == n_pois
    assert not set(origins).intersection(pois)

    print(f"\nNumero di POI: {n_pois}")

    # Risultato di riferimento
    expected = run_batch(
        graph, origins, pois, "repeated"
    )

    for algorithm in ALGORITHMS:

        # Verifica della correttezza
        result = run_batch(
            graph, origins, pois, algorithm
        )

        assert result.keys() == expected.keys()

        for origin, (poi, cost) in result.items():

            assert isclose(cost, expected[origin][1])
            assert poi in pois

            actual_cost = nx.dijkstra_path_length(
                graph, origin, poi, weight="length"
            )

            assert isclose(cost, actual_cost)

        # Misurazione delle prestazioni
        times = []

        for _ in range(REPETITIONS):

            start = perf_counter()

            run_batch(
                graph, origins, pois, algorithm
            )

            end = perf_counter()

            times.append(end - start)

        median_time = median(times) * 1000

        print(
            f"{algorithm:20s}: "
            f"{median_time:.3f} ms"
        )