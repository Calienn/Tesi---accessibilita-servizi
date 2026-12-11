import csv
import networkx as nx

from random import Random
from time import perf_counter
from statistics import median
from math import isclose
from accessibilità.distance import run_batch
from accessibilità.validation import validate_inputs
from benchmarks.synthetic import generate_grid


SEED = 42
REPETITIONS = 7
ALGORITHMS = [
    "repeated",
    "single_source",
    "early_stop",
    "multi_source"
]


def prepare_data( rows,cols,max_origins, max_pois, seed=SEED):
    
    """"Prepara i dati necessari per gli esperimenti di scalabilità
        Genera un grafo sintetico e seleziona casualmente origini e POI distinti, evitando sovrapposizioni tra i due insiemi.
                        
        Args: 
            rows: numero di righe per costruire il grafo
            cols: numero di colonne per costruire il grafo
            max_origins: numero di origini da selezionare
            max_pois: numero di POI da selezionare
            seed: seed del generatore pseudocasuale, per rendere riproducibile il grafo, le origini e i POI.
       
        Returns:  
            tupla contente: grafo, lista delle origini, lista POI
       
        Raises:
            ValueError: se il numero complessivo di origini e POI richiesti supera il numero di nodi disponibili nel grafo
            

    """
    graph=generate_grid(rows,cols,seed)
    rng=Random(seed)

    nodes=list(graph.nodes)
    sample= rng.sample(nodes,max_origins + max_pois)

    origin_pool = sample[:max_origins]
    poi_pool = sample[max_origins:]

    return graph, origin_pool, poi_pool


def benchmark(graph, origins, pois):

    """"Verifica che gli algoritmi restituiscano risultati corretti e misura i loro tempi di esecuzione

        Args: 
            graph: grafo sul quale vengono effettuati i test
            originis : collezione dei nodi di origine
            pois: collezione dei POI
        
        Returns:  
            dizionario che associa a ciascun algoritmo la lista dei tempi di esecuzione

        Raises: 
            AssertionError: se origini e POI si sovrappongono oppure se un controllo di correttezza fallisce
    """
    origins, pois = validate_inputs(graph, origins, pois)
    assert not set(origins).intersection(pois)


    expected = run_batch(graph, origins, pois, "repeated") #si usa repeated  per la sua semplicità

    for algorithm in ALGORITHMS:
        result = run_batch(graph,origins,pois, algorithm)

        assert result.keys()==expected.keys() #esegue gli algoritmi e controlla la correttezza


        for origin, (poi,cost) in result.items():
            assert isclose(cost,expected[origin][1])
            assert poi in pois

            actual_cost = nx.dijkstra_path_length(graph,origin,poi,weight="length")

            assert isclose(cost,actual_cost)

    times = {
        algorithm: []
        for algorithm in ALGORITHMS
    }

    rng= Random(SEED)

    for _ in range(REPETITIONS):
        execution_order = ALGORITHMS.copy()
        rng.shuffle(execution_order)

        for algorithm in execution_order:
            start = perf_counter()

            run_batch(graph,origins,pois,algorithm)
        
            end = perf_counter()
            times[algorithm].append(
                 (end-start) * 1000
                )
    return times

def run_experiment(name, graph, origins, pois, writer):
    """Esegue e registra un singolo scenario sperimentale

    Args:
        name: nome dell'esperimento di scalabilità
        graph: grafo sul quale vengono effettuati i test
        originis : collezione dei nodi di origine
        pois: collezione dei POI
        writer: oggetto csv.writer utilizato per salvare le misurazioni        
    
    """
    times = benchmark(graph, origins, pois)

    print(
        f"\n{name} | "
        f"Nodi: {graph.number_of_nodes()} | "
        f"Origini: {len(origins)} | "
        f"POI: {len(pois)}"
    )

    for algorithm, measurements in times.items():

        print(
            f"{algorithm:20s}: "
            f"{median(measurements):.3f} ms"
        )

        for repetition, elapsed in enumerate(measurements, start=1):

            writer.writerow([
                name,
                graph.number_of_nodes(),
                graph.number_of_edges(),
                len(origins),
                len(pois),
                algorithm,
                SEED,
                repetition,
                elapsed
            ])


def main():
    with open(
        "benchmarks/scalability_results.csv",
        "w",
        newline=""
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "experiment",
            "nodes",
            "edges",
            "origins",
            "pois",
            "algorithm",
            "seed",
            "repetition",
            "time_ms"
        ])

        #primo esperimento: POI scaling

        graph, origins, poi_pool = prepare_data(20,20,5,50)   #rete stradale 20*20, 5 origini, 50 POI
        
        for n_pois in [1, 5, 10, 20, 50]:

            run_experiment(
                "poi_scaling",
                graph,
                origins,
                poi_pool[:n_pois],
                writer
            )

        #secondo esperimento: origins scaling

        graph, origin_pool, pois = prepare_data(20,20,50,10)

        for n_origins in [1,5,10,20,50]:
            run_experiment(
                "origins_scaling",
                graph,
                origin_pool[:n_origins],
                pois,
                writer
            )

        #terzo esperimento: graph scaling

        for size in [10,20,40]:

            graph, origins, pois = prepare_data(size,size,5,10)

            run_experiment(
                "graph_scaling",
                graph,
                origins,
                pois,
                writer
            )

if __name__ == "__main__":
    main()