"""Phase 3 - Customer graph, Dijkstra shortest paths and Nearest-Neighbour TSP.

Graph format : adjacency list  {node: [(neighbour, distance_km), ...]}
Node 0 is always the DEPOT (warehouse). Roads are undirected.
"""
import heapq
import math


def load_graph(rows):
    """Build an undirected adjacency list from (u, v, w) edges."""
    g = {}
    for u, v, w in rows:
        g.setdefault(u, []).append((v, w))
        g.setdefault(v, []).append((u, w))
    return g


def dijkstra(graph, source):
    """Single-source shortest paths with a binary heap. O((V+E) log V)."""
    dist = {n: math.inf for n in graph}
    prev = {n: None for n in graph}
    dist[source] = 0
    pq = [(0, source)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue                      # stale entry
        for v, w in graph[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v], prev[v] = nd, u
                heapq.heappush(pq, (nd, v))
    return dist, prev


def path_to(prev, target):
    """Rebuild the node sequence from the predecessor map."""
    path = []
    while target is not None:
        path.append(target)
        target = prev[target]
    return path[::-1]


def nearest_neighbour_tsp(graph, depot, stops):
    """Approximate TSP tour (depot -> stops -> depot) using Nearest Neighbour.

    Distances between stops are real road distances from Dijkstra, so the
    metric is the shortest-path metric of the graph.
    Time: O(k * (V+E) log V) for k stops.  Not optimal; typically 15-25 % longer
    than the optimum on random instances (no constant-factor guarantee in
    general, but it is simple and fast).
    Returns (ordered_stops_including_depot, total_distance, leg_details).
    """
    stops = sorted(set(stops) - {depot})
    cache = {}                                    # one Dijkstra per visited node

    def sp(u):
        if u not in cache:
            cache[u] = dijkstra(graph, u)
        return cache[u]

    route, total, legs = [depot], 0, []
    current, unvisited = depot, set(stops)
    while unvisited:
        dist, prev = sp(current)
        nxt = min(unvisited, key=lambda s: (dist[s], s))   # nearest, ties by id
        legs.append((current, nxt, dist[nxt], path_to(prev, nxt)))
        total += dist[nxt]
        route.append(nxt)
        unvisited.remove(nxt)
        current = nxt
    dist, prev = sp(current)                      # return to depot
    legs.append((current, depot, dist[depot], path_to(prev, depot)))
    total += dist[depot]
    route.append(depot)
    return route, total, legs


def brute_force_tsp(graph, depot, stops):
    """Exact TSP for tiny inputs (<= 8 stops) - used to measure NN quality."""
    from itertools import permutations
    stops = sorted(set(stops) - {depot})
    d = {u: dijkstra(graph, u)[0] for u in [depot] + stops}
    best = math.inf
    for perm in permutations(stops):
        seq = [depot, *perm, depot]
        best = min(best, sum(d[a][b] for a, b in zip(seq, seq[1:])))
    return best
