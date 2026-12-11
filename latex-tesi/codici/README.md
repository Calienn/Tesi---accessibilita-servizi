# Confronto di strategie per il POI più vicino

## 1. Obiettivo

Valutare la scalabilità di 4 differenti strategie che calcolano tutte la distanza minima da un origine a un punto di interesse(POI)
    
Per un'origine 'o' e un insieme di POI $P$, la misura è $\min{p \in  P} \\ d_G(o,p)$, dove $d_G$ è il costo del percorso minimo sul grafo originale. I pesi sono additivi e non negativi.

L'attributo predefinito per confrontare i pesi è la lunghezza $lenght$. Si vuole resituire un POI ottimo e il suo relativo costo oppure (None, inf) nel caso nessun POI è raggiungibile

Per ora per poter costruire i grafi e testare non sono stati utilizzati dati reali ma una costruzione di un grafo artificiale.


# 2. Installazione ed esecuzione

Requisiti: Python 3, NetworkX e Matplotlub

Esempio di esecuzione su Windows PowerShell
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install networkx matplotlib
```

Su Linux/macOS, l'attivazione è 'source .venv/bin/activate'. Se si usa un ambiente già configurato è sufficiente selezionarlo

Per eseguire il coddice correttamente seguire il seguente ordine

'''bash
    python -m benchmarks.scalability
    python -m benchmarks.plot_results
'''

**Importante:**: il benchmark apre il CSV in modalità 'w' e sovrasceve ogni volta i risultati dell'analisi precedente. È importante salvare una copia prima di lanciare una nuova misurazione se si desidera fare confronti.
Lo script dei vari grafici non riesegue gli algoritmi e sovrascrive solo i PNG.


## 3. Strategie computazionali 

| Strategia | Idea| ricerche Dijkstra |
| --- | --- | ---:| 
| 'repeated' | calcola il percorso minimo per ogni coppia origine-POI e seleziona il minimo. | N x P |
| 'single_source' | calcola tutte le distanze raggiungibili da ogni origine e seleziona il minimo tra i POI . | N |
| 'early_stop' | Parte da un origine e interrompe la ricerca al primo POI estratto validamente dalla coda di priorità. | N |
| 'multi_source' | Effettua una ricerca condivisa dai POI alle origini. | 1 |

N = numero di origini, P = numero di POI

## 4. Metodologia sperimentali

Si crea una griglia non orientata e connessa. Gli archi collegano solo vicini orizzontali e verticali e ogni arco riceve un peso intero pseudocasuale tra 50 e 150

### Scenari
| Esperimento | Nodi  | Origini | POI |
|---|---:|---:|---:|
| 'poi_scaling' | 400  | 5 | 1,5,10,20,50 |
| 'origins_scaling' | 400  | 1,5,10,20,50 | 10 |
| 'graph_scaling' | 100,400,1600  | 5 | 10 |


## 5. Limiti, verifiche

Un solo seed e sette misure per scenario sono limitanti : non si può usare la configurazione come una generalizzazione della scalabilità. Si potrebbe valutare l'uso di più seed, ripetizioni o altri metodi di test.

Grafi piccoli, regolari , connessi e non orientati: non sono stati testati i casi limiti o casi più complessi simili a una rete stradale vera e propria

Il multi-source attuale esplora l'intera grafo, si potrebbe optare per una variante con early-stop

Si è misurato solo il tempo di esecuzione, non la memoria occupata, i numeri di nodi finalizzati o gli archi esaminati.

