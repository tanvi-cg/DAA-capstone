"""Phase 4 - Performance testing. Produces runtime charts in outputs/."""
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from data_gen import generate_dataset
from sorting import merge_sort, insertion_sort
from knapsack import knapsack_dp, knapsack_greedy
from graph import load_graph, dijkstra, nearest_neighbour_tsp


def timeit(fn, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        t = time.perf_counter(); fn(); best = min(best, time.perf_counter() - t)
    return best * 1000  # ms


def main():
    # ---- 1. sorting comparison
    sizes = [100, 500, 1000, 2000, 4000]
    ms, ins = [], []
    for n in sizes:
        p, _ = generate_dataset(n)
        ms.append(timeit(lambda: merge_sort(p)))
        ins.append(timeit(lambda: insertion_sort(p)))
    plt.figure(figsize=(6, 4))
    plt.plot(sizes, ms, "o-", label="Merge Sort  O(n log n)")
    plt.plot(sizes, ins, "s-", label="Insertion Sort  O(n²)")
    plt.xlabel("Number of parcels"); plt.ylabel("Time (ms)"); plt.title("Sorting runtime")
    plt.legend(); plt.grid(alpha=.3); plt.tight_layout()
    plt.savefig("outputs/chart_sorting.png", dpi=150); plt.close()

    # ---- 2. knapsack DP vs greedy (DP grows with n*W)
    ks = [20, 50, 100, 200, 400]
    cap = 200
    dp_t, gr_t, gap = [], [], []
    for n in ks:
        p, _ = generate_dataset(n)
        dp_t.append(timeit(lambda: knapsack_dp(p, cap), 2))
        gr_t.append(timeit(lambda: knapsack_greedy(p, cap)))
        gap.append(knapsack_dp(p, cap)[0] - knapsack_greedy(p, cap)[0])
    plt.figure(figsize=(6, 4))
    plt.plot(ks, dp_t, "o-", label=f"DP Knapsack  O(nW), W={cap}")
    plt.plot(ks, gr_t, "s-", label="Greedy  O(n log n)")
    plt.xlabel("Number of parcels"); plt.ylabel("Time (ms)"); plt.title("Box-filling runtime")
    plt.legend(); plt.grid(alpha=.3); plt.tight_layout()
    plt.savefig("outputs/chart_knapsack.png", dpi=150); plt.close()

    # ---- 3. Dijkstra / TSP vs graph size
    nodes = [20, 50, 100, 200, 400]
    dj, tsp = [], []
    for v in nodes:
        _, edges = generate_dataset(v, n_nodes=v)
        g = load_graph(edges)
        stops = list(range(1, min(v, 30)))
        dj.append(timeit(lambda: dijkstra(g, 0)))
        tsp.append(timeit(lambda: nearest_neighbour_tsp(g, 0, stops), 2))
    plt.figure(figsize=(6, 4))
    plt.plot(nodes, dj, "o-", label="Dijkstra (1 source)")
    plt.plot(nodes, tsp, "s-", label="NN-TSP (29 stops)")
    plt.xlabel("Number of graph nodes"); plt.ylabel("Time (ms)"); plt.title("Routing runtime")
    plt.legend(); plt.grid(alpha=.3); plt.tight_layout()
    plt.savefig("outputs/chart_routing.png", dpi=150); plt.close()

    # ---- 4. full pipeline stage comparison on three datasets
    from planner import plan_trip
    labels, stages = [], {"sort": [], "knapsack": [], "graph_build": [], "dijkstra+tsp": []}
    for name, n, c in [("small (10)", 10, 30), ("medium (50)", 50, 100), ("large (200)", 200, 400)]:
        p, e = generate_dataset(n)
        res = plan_trip(p, e, c)
        labels.append(name)
        for k in stages:
            stages[k].append(res["timings"][k] * 1000)
    plt.figure(figsize=(7, 4))
    bottom = [0] * len(labels)
    for k, vals in stages.items():
        plt.bar(labels, vals, bottom=bottom, label=k)
        bottom = [b + v for b, v in zip(bottom, vals)]
    plt.ylabel("Time (ms)"); plt.title("Pipeline stage runtime by dataset size")
    plt.legend(); plt.tight_layout()
    plt.savefig("outputs/chart_pipeline.png", dpi=150); plt.close()

    # ---- text results table
    with open("outputs/benchmark_results.txt", "w") as f:
        f.write("SORTING (ms)\nn,merge,insertion\n")
        for n, a, b in zip(sizes, ms, ins): f.write(f"{n},{a:.3f},{b:.3f}\n")
        f.write("\nKNAPSACK (ms), capacity=200\nn,dp,greedy,value_gap(dp-greedy)\n")
        for n, a, b, g in zip(ks, dp_t, gr_t, gap): f.write(f"{n},{a:.3f},{b:.3f},{g}\n")
        f.write("\nROUTING (ms)\nnodes,dijkstra,nn_tsp\n")
        for n, a, b in zip(nodes, dj, tsp): f.write(f"{n},{a:.3f},{b:.3f}\n")
        f.write("\nPIPELINE STAGES (ms)\ndataset," + ",".join(stages) + "\n")
        for i, l in enumerate(labels):
            f.write(l + "," + ",".join(f"{stages[k][i]:.3f}" for k in stages) + "\n")
    print(open("outputs/benchmark_results.txt").read())


if __name__ == "__main__":
    main()
