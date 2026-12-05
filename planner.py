"""Integrated pipeline: sort -> knapsack -> Dijkstra graph -> NN-TSP route."""
import time
from sorting import merge_sort
from knapsack import knapsack_dp
from graph import load_graph, nearest_neighbour_tsp


def plan_trip(parcels, edges, capacity, depot=0, verbose=False):
    """Run all stages and return results + per-stage timings (seconds)."""
    timings = {}

    t = time.perf_counter()
    sorted_parcels = merge_sort(parcels)
    timings["sort"] = time.perf_counter() - t

    t = time.perf_counter()
    best_value, chosen, dp = knapsack_dp(sorted_parcels, capacity)
    timings["knapsack"] = time.perf_counter() - t

    t = time.perf_counter()
    graph = load_graph(edges)
    timings["graph_build"] = time.perf_counter() - t

    t = time.perf_counter()
    stops = [p["destination"] for p in chosen]
    route, dist, legs = nearest_neighbour_tsp(graph, depot, stops)
    timings["dijkstra+tsp"] = time.perf_counter() - t

    return {
        "sorted": sorted_parcels, "chosen": chosen, "best_value": best_value,
        "dp": dp, "route": route, "distance": dist, "legs": legs,
        "graph": graph, "timings": timings,
        "load": sum(p["weight"] for p in chosen),
    }
