import csv
import matplotlib.pyplot as plt

from pathlib import Path
from collections import defaultdict
from statistics import median


BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "scalability_results.csv"
PLOTS_DIR = BASE_DIR / "plots"

ALGORITHMS = {
    "repeated": "Repeated Dijkstra",
    "single_source" : "Single_source Dijkstra" ,
    "early_stop": "Early_stop Dijkstra" ,
    "multi_source": "Multi_source Dijkstra"
}

EXPERIMENTS = {

    "poi_scaling" : (
        "pois",
        "Number of POIS",
        "Scalability with respect to POIS"
    ),

    "origins_scaling" : (
        "origins",
        "Number of origins",
        "Scalability with respect to origins"
    ),

    "graph_scaling" : (
        "nodes",
        "Number of nodes",
        "Scalability with respect to graph size"
    )
}


def load_results():
    """Carica le misurazioni sperimentali del file CSV

    Returns:
        lista di dizionari
    
    Raises:
        FileNotFoundError: se il file CSV non esiste
    
    """

    with open(CSV_PATH,"r",newline="") as file:
        reader = csv.DictReader(file) #rappresento ogni riga del CSV come un dizionario
        return list(reader)


def group_results(records,experiment,x_field):
    """Raggruppa le misurazioni relative a un esperimento

    Args:
        records: lista delle righe lette dal file CSV
        experiment: nome dell'esperimento da analizzare
        x_field: colonna del CSV contenente il parametetro di scalabilità analizzato

    Returns:
        dizionario che associa a ogni coppia algoritmo-valore la lista dei tempi di esecuzione
    
    Raises:
        ValueError: se non sono presenti misurazioni relativo all'esperimento richiesto
    """
    grouped = defaultdict(list)

    for record in records:
        if record["experiment"] != experiment:
            continue

        algorithm = record["algorithm"]
        x=int(record[x_field])
        time_ms = float(record["time_ms"])
        grouped[algorithm,x].append(time_ms)

    if not grouped:
        raise ValueError(
            f"No results found for experiment: {experiment}"
        )

    return grouped


def plot_experiment(records, experiment):
    """Genera il grafico relativo a un esperimento di scalabilità
        Rappresenta la mediana dei tempi di esecuzione di ciascun algoritmo

    Args:
        records: lista delle righe lette dal file CSV
        expreriment: nome dell'esperimento da rappresentare
    
    """
    x_field, x_label, title = EXPERIMENTS[experiment]
    grouped = group_results(records, experiment, x_field)

    fig, ax = plt.subplots(figsize=(10, 6))

    for algorithm, label in ALGORITHMS.items():
        x_values = sorted(
            x for name, x in grouped
            if name == algorithm
        )

        medians = []
        lower_errors =[]
        upper_errors =[]

        for x in x_values:

            measurements = grouped[(algorithm,x)]
            med = median (measurements)
            medians.append(med)

            lower_errors.append(med - min(measurements))

            upper_errors.append(  max(measurements) - med)

        ax.errorbar(
            x_values,
            medians,
            yerr=[lower_errors,upper_errors],
            marker ="o",
            capsize=4,
            linewidth=1.5,
            label = label
        )

    ax.set_xlabel(x_label)
    ax.set_ylabel("Execution time (ms)")
    ax.set_title(title)
    ax.set_yscale("log")
    ax.grid(True, which="both", alpha=0.25)
    ax.legend()

    fig.tight_layout()
    fig.savefig(
        PLOTS_DIR / f"{experiment}.png",
        dpi = 300
    )

    plt.close(fig)


def analyze_experiment(records, experiment):

    x_field, _, title = EXPERIMENTS[experiment]

    grouped = group_results(
        records, experiment, x_field
    )

    x_values = sorted({
        x for _, x in grouped
    })

    print(f"\n{'=' * 65}")
    print(title)
    print("=" * 65)

    for x in x_values:

        baseline = median(
            grouped[("repeated", x)]
        )

        results = {}

        print(f"\n{x_field}: {x}")

        print(
            f"{'Algorithm':18s}"
            f"{'Median':>10s}"
            f"{'Min':>10s}"
            f"{'Max':>10s}"
            f"{'Speedup':>12s}"
        )

        for algorithm in ALGORITHMS:

            measurements = grouped[(algorithm, x)]

            med = median(measurements)
            speedup = baseline / med

            results[algorithm] = med

            print(
                f"{algorithm:18s}"
                f"{med:10.3f}"
                f"{min(measurements):10.3f}"
                f"{max(measurements):10.3f}"
                f"{speedup:11.2f}x"
            )

        best = min(results, key=results.get)

        print(f"\nBest algorithm: {best}")



def main():
    PLOTS_DIR.mkdir(
        parents=True,
        exist_ok= True
    )
    records = load_results()

    for experiment in EXPERIMENTS:
        plot_experiment (records, experiment)

        analyze_experiment(records, experiment)

    print("\nPlots saved in",PLOTS_DIR)

if __name__ == "__main__":
    main()