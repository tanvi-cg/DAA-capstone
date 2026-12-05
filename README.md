# Mini-Courier Planner
**Course:** Design & Analysis of Algorithms (ETCCDA302) – Capstone Assignment
**Student:** <your name> | **Roll No:** <your roll no> | **Faculty:** Dr. Shweta Agarwal

Given a list of parcels and a road network, the planner (1) prioritises parcels,
(2) picks the best set that fits one van trip, (3) finds shortest road distances,
and (4) builds an ordered delivery route – then benchmarks every stage.

---------------------------------------------------------------------------
## How to run
```bash
pip install -r requirements.txt
python data_gen.py                                   # (re)create sample datasets in data/
python main.py --dataset small  --capacity 30        # demo with DP table
python main.py --dataset medium --capacity 100
python main.py --dataset large  --capacity 400
python main.py --parcels my_parcels.csv --roads my_roads.csv --capacity 50   # your own data
python benchmark.py                                  # runtime charts -> outputs/
python -m unittest discover tests -v                 # correctness tests
```

## Project structure
| File | Purpose |
|---|---|
| `sorting.py` | Merge Sort (used) + Insertion Sort (baseline) |
| `knapsack.py` | 0/1 Knapsack DP, back-tracking, greedy baseline, DP-table printer |
| `graph.py` | Adjacency list, Dijkstra (heap), Nearest-Neighbour TSP, brute-force TSP (checker) |
| `data_gen.py` | Reproducible random datasets + CSV load/save |
| `planner.py` | Integrates all stages and times each one |
| `main.py` | Command-line demo / output traces |
| `benchmark.py` | Phase 4 runtime experiments and charts |
| `tests/test_all.py` | 9 unit tests (correctness evidence) |
| `data/` | `small` (10 parcels), `medium` (50), `large` (200) CSVs |
| `outputs/` | run traces, `benchmark_results.txt`, 4 runtime charts |

---------------------------------------------------------------------------
## Phase 1 – Problem design and planning
**Problem.** A courier starts at a depot (node 0) with a van of limited weight capacity.
Many parcels are waiting. Choose which parcels to load, then find a short route that
visits every chosen destination and returns to the depot.

**Data design**
* `parcels.csv`: `id, weight (kg), priority (1-10), deadline (hours), destination (graph node)`
* `roads.csv`: `from, to, distance_km` – undirected, weighted, connected graph; node 0 = depot.
* Graph format: adjacency list `{node: [(neighbour, km), ...]}` – efficient for sparse road networks (O(V+E) space).

**Pipeline design**
```
parcels.csv ──► Merge Sort (deadline, priority) ──► 0/1 Knapsack DP (capacity) ──► chosen parcels
                                                                                     │ destinations
roads.csv ───► adjacency list ──► Dijkstra from every stop ──► Nearest-Neighbour TSP ─┴─► route + km
                                                      └────────────► runtime of each stage (benchmark)
```
**Why these techniques**
| Sub-problem | Technique | Reason |
|---|---|---|
| Order parcels | Merge Sort | O(n log n) in all cases, stable (ties keep input order) |
| Choose parcels for the van | 0/1 Knapsack DP | Parcels can't be split; greedy isn't always optimal; DP is exact – O(nW) |
| Distance between places | Dijkstra | Non-negative road lengths; O((V+E) log V) with a heap |
| Visit all stops | Nearest-Neighbour TSP | TSP is NP-hard; NN is a fast O(k²)-style heuristic giving good (not optimal) tours |

**Assumptions:** one van, one trip, integer weights, non-negative distances, graph is connected,
value of a parcel = its priority score, all chosen parcels are delivered in one tour.

---------------------------------------------------------------------------
## Phase 2 – Prioritisation and box filling
* Sort key = `(deadline, -priority, id)` → earliest deadline first, then more important first.
* Knapsack recurrence:
  `dp[i][c] = max(dp[i-1][c],  dp[i-1][c-w_i] + v_i)` if `w_i ≤ c`, else `dp[i-1][c]`.
  The answer is `dp[n][W]`; walking back from `(n, W)` and checking where `dp[i][c] != dp[i-1][c]` recovers the chosen parcels.
* Evidence: DP table and selection printed in `outputs/run_small.txt`.

**Small dataset result (capacity 30 kg):** selected parcels `[4, 5, 7, 3, 8, 10]`, load 30/30 kg, total priority 36.

> **Honest note for viva:** the knapsack maximises priority *regardless of order*, so sorting
> does not change *which* parcels are chosen. Sorting is used to produce the dispatch/loading order
> (urgent deadlines first) and to break ties deterministically. If asked, you can extend it:
> first reserve all parcels whose deadline is within X hours, then run DP on the remaining capacity.

## Phase 3 – Route maker
* Dijkstra gives true road distance between any two nodes (and the actual path, e.g. `6 -> 0 -> 2`).
* Nearest-Neighbour: start at depot → repeatedly go to the closest unvisited stop (distance from Dijkstra) → return to depot.
* Small dataset: route `0 → 3 → 6 → 2 → 5 → 0`, **67.0 km**. Medium: 167.0 km (see `outputs/run_*.txt`).
* Quality check (unit test): on 15 random graphs with 6 stops, NN tour averaged **1.058×** the optimum
  (brute-force) and was at worst **1.207×**.

## Phase 4 – Performance testing (`outputs/benchmark_results.txt`)
| Experiment | Result | Chart |
|---|---|---|
| Sorting 100 → 4000 parcels | Merge: 0.15 → 10.5 ms; Insertion: 0.38 → 706 ms (≈67× slower at n=4000) | `chart_sorting.png` |
| Knapsack, W=200 | DP time grows linearly in n (0.28 → 5.5 ms); greedy is ~100× faster but can be sub-optimal (value gap of 2 at n=100) | `chart_knapsack.png` |
| Routing 20 → 400 nodes | Dijkstra 0.01 → 0.38 ms; NN-TSP with 29 stops 0.24 → 10 ms (one Dijkstra per stop) | `chart_routing.png` |
| Whole pipeline, 10/50/200 parcels | For large data, knapsack and Dijkstra+TSP dominate; sorting and graph building are negligible | `chart_pipeline.png` |

**Correctness evidence:** `python -m unittest discover tests -v` → 9 tests OK
(sort equals Python's `sorted`; DP equals brute-force over all subsets; DP ≥ greedy; capacity never exceeded;
Dijkstra on a hand-made graph; route starts/ends at depot and visits exactly the chosen destinations).

**Optimisation ideas**
1. Knapsack: keep only two rows (O(W) space) if the DP table isn't needed; use bitset/NumPy for speed.
2. Dijkstra: run it once per *stop* only (already cached), or use Floyd–Warshall if many queries on a small graph.
3. TSP: improve the NN tour with **2-opt**, or use Christofides (1.5-approximation, needs a metric graph).
4. Multiple vans: cluster destinations (k-means / regions) and plan a route per van.
5. Add real-world constraints: delivery time windows, traffic-dependent edge weights.

## Complexity summary
| Stage | Time | Space |
|---|---|---|
| Merge Sort | O(n log n) | O(n) |
| Knapsack DP | O(nW) | O(nW) (O(W) possible) |
| Dijkstra (heap) | O((V+E) log V) | O(V) |
| NN-TSP, k stops | O(k·(V+E) log V) | O(k·V) for cached results |

---------------------------------------------------------------------------
## Phase 5 – Result explanation and demonstration
* Screenshots: take a screenshot of your terminal after running the commands in "How to run"
  (`main.py` small/medium/large, `benchmark.py`, and the unit tests) and paste them into `screenshots/`.
  Text traces of the same runs are already in `outputs/`.
* **Demo script (2 min):** run `main.py --dataset small` → point out sorted table → DP table → selected parcels →
  route and km → stage runtimes. Then run `benchmark.py` and show the charts.
* **Limitations:** NN is not optimal; one trip only; weights must be integers for the DP table; random data, not real maps.
