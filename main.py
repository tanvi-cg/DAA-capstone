"""Mini-Courier Planner - command line demo.

Usage:
    python main.py                       # runs on the small dataset
    python main.py --dataset medium --capacity 100
    python main.py --parcels my_p.csv --roads my_r.csv --capacity 40
"""
import argparse
import os
from data_gen import load_csv
from planner import plan_trip
from knapsack import print_dp_table, knapsack_greedy


def main():
    ap = argparse.ArgumentParser(description="Mini-Courier Planner")
    ap.add_argument("--dataset", choices=["small", "medium", "large"], default="small")
    ap.add_argument("--parcels"); ap.add_argument("--roads")
    ap.add_argument("--capacity", type=int, default=30, help="van capacity in kg")
    a = ap.parse_args()

    pf = a.parcels or os.path.join("data", f"{a.dataset}_parcels.csv")
    rf = a.roads or os.path.join("data", f"{a.dataset}_roads.csv")
    parcels, edges = load_csv(pf, rf)
    r = plan_trip(parcels, edges, a.capacity)

    print("=" * 70)
    print(f"MINI-COURIER PLANNER   parcels={len(parcels)}  capacity={a.capacity} kg")
    print("=" * 70)

    print("\n[Phase 2] Parcels sorted by deadline, then priority (Merge Sort)")
    print(f"{'ID':>4} {'Wt':>4} {'Prio':>5} {'Deadline':>9} {'Dest':>5}")
    for p in r["sorted"][:15]:
        print(f"{p['id']:>4} {p['weight']:>4} {p['priority']:>5} {p['deadline']:>9} {p['destination']:>5}")
    if len(r["sorted"]) > 15:
        print(f"  ... ({len(r['sorted']) - 15} more)")

    if len(parcels) <= 12:
        print()
        print_dp_table(r["sorted"], r["dp"], a.capacity)

    gv, _ = knapsack_greedy(parcels, a.capacity)
    print(f"\n[Phase 2] Knapsack DP result: value={r['best_value']}  load={r['load']}/{a.capacity} kg"
          f"  (greedy would give {gv})")
    print("Selected parcels:", [p["id"] for p in r["chosen"]])

    print("\n[Phase 3] Nearest-Neighbour route (using Dijkstra road distances)")
    print("Route :", " -> ".join(map(str, r["route"])))
    for u, v, d, path in r["legs"]:
        print(f"  {u:>3} -> {v:<3} {d:6.1f} km   via {path}")
    print(f"Total route length: {r['distance']:.1f} km")

    print("\n[Phase 4] Stage runtimes (ms)")
    for k, v in r["timings"].items():
        print(f"  {k:<14} {v * 1000:8.3f}")


if __name__ == "__main__":
    main()
