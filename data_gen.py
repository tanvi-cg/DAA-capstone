"""Dataset generation + CSV loading (parcels.csv, roads.csv)."""
import csv
import random


def generate_dataset(n_parcels, n_nodes=None, seed=42, max_weight=15):
    """Random connected road network + parcels. Reproducible via `seed`.
    Node 0 = depot, nodes 1..n_nodes-1 = customers."""
    rnd = random.Random(seed)
    n_nodes = n_nodes or max(6, n_parcels // 2 + 2)
    edges = set()
    # random spanning tree guarantees connectivity
    for v in range(1, n_nodes):
        u = rnd.randrange(0, v)
        edges.add((u, v, rnd.randint(2, 20)))
    # extra roads
    for _ in range(n_nodes * 2):
        u, v = rnd.sample(range(n_nodes), 2)
        if not any({u, v} == {a, b} for a, b, _ in edges):
            edges.add((min(u, v), max(u, v), rnd.randint(2, 25)))
    parcels = [{
        "id": i + 1,
        "weight": rnd.randint(1, max_weight),          # kg
        "priority": rnd.randint(1, 10),                # 10 = most urgent/valuable
        "deadline": rnd.randint(1, 48),                # hours from now
        "destination": rnd.randint(1, n_nodes - 1),
    } for i in range(n_parcels)]
    return parcels, sorted(edges)


def save_csv(parcels, edges, parcel_file, road_file):
    with open(parcel_file, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "weight", "priority", "deadline", "destination"])
        w.writeheader(); w.writerows(parcels)
    with open(road_file, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["from", "to", "distance_km"]); w.writerows(edges)


def load_csv(parcel_file, road_file):
    with open(parcel_file) as f:
        parcels = [{k: int(v) for k, v in r.items()} for r in csv.DictReader(f)]
    with open(road_file) as f:
        edges = [(int(r["from"]), int(r["to"]), float(r["distance_km"])) for r in csv.DictReader(f)]
    return parcels, edges


if __name__ == "__main__":
    for name, n in [("small", 10), ("medium", 50), ("large", 200)]:
        p, e = generate_dataset(n)
        save_csv(p, e, f"data/{name}_parcels.csv", f"data/{name}_roads.csv")
        print(f"wrote {name}: {len(p)} parcels, {len(e)} roads")
