"""Correctness evidence. Run:  python -m unittest discover tests -v"""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sorting import merge_sort, insertion_sort, parcel_key
from knapsack import knapsack_dp, knapsack_greedy
from graph import load_graph, dijkstra, path_to, nearest_neighbour_tsp, brute_force_tsp
from data_gen import generate_dataset
from planner import plan_trip


class TestSorting(unittest.TestCase):
    def test_matches_python_sorted(self):
        p, _ = generate_dataset(200, seed=1)
        self.assertEqual(merge_sort(p), sorted(p, key=parcel_key))
        self.assertEqual(insertion_sort(p), sorted(p, key=parcel_key))
    def test_empty_and_single(self):
        self.assertEqual(merge_sort([]), [])
        one = [{"id": 1, "deadline": 1, "priority": 1}]
        self.assertEqual(merge_sort(one), one)


class TestKnapsack(unittest.TestCase):
    def test_known_answer(self):
        # classic: weights 1,3,4,5  values 1,4,5,7  cap 7 -> best 9 (items 3+4)
        ps = [{"id": i, "weight": w, "priority": v} for i, (w, v) in enumerate([(1,1),(3,4),(4,5),(5,7)], 1)]
        val, sel, _ = knapsack_dp(ps, 7)
        self.assertEqual(val, 9)
        self.assertEqual(sum(p["weight"] for p in sel), 7)
    def test_dp_beats_or_equals_greedy_and_respects_capacity(self):
        for seed in range(20):
            p, _ = generate_dataset(15, seed=seed)
            val, sel, _ = knapsack_dp(p, 30)
            self.assertLessEqual(sum(x["weight"] for x in sel), 30)
            self.assertEqual(val, sum(x["priority"] for x in sel))
            self.assertGreaterEqual(val, knapsack_greedy(p, 30)[0])
    def test_brute_force(self):
        from itertools import combinations
        p, _ = generate_dataset(10, seed=7)
        best = max(sum(x["priority"] for x in c)
                   for r in range(len(p) + 1) for c in combinations(p, r)
                   if sum(x["weight"] for x in c) <= 25)
        self.assertEqual(knapsack_dp(p, 25)[0], best)


class TestGraph(unittest.TestCase):
    def setUp(self):
        #   0 -1- 1 -2- 2 ;  0 -10- 2 ; 2 -1- 3
        self.g = load_graph([(0,1,1),(1,2,2),(0,2,10),(2,3,1)])
    def test_dijkstra(self):
        d, prev = dijkstra(self.g, 0)
        self.assertEqual(d[2], 3); self.assertEqual(d[3], 4)
        self.assertEqual(path_to(prev, 3), [0, 1, 2, 3])
    def test_tsp_route_valid(self):
        route, total, _ = nearest_neighbour_tsp(self.g, 0, [1, 2, 3])
        self.assertEqual(route[0], 0); self.assertEqual(route[-1], 0)
        self.assertEqual(sorted(route[1:-1]), [1, 2, 3])
        self.assertGreaterEqual(total, brute_force_tsp(self.g, 0, [1, 2, 3]))
    def test_nn_close_to_optimal(self):
        ratios = []
        for seed in range(15):
            _, e = generate_dataset(10, n_nodes=12, seed=seed)
            g = load_graph(e)
            stops = [1, 3, 5, 7, 9, 11]
            ratios.append(nearest_neighbour_tsp(g, 0, stops)[1] / brute_force_tsp(g, 0, stops))
        self.assertTrue(all(r >= 0.999 for r in ratios))
        print(f"\n  NN/optimal ratio over 15 random graphs: avg={sum(ratios)/len(ratios):.3f} max={max(ratios):.3f}")


class TestPipeline(unittest.TestCase):
    def test_end_to_end(self):
        p, e = generate_dataset(50)
        r = plan_trip(p, e, 100)
        self.assertLessEqual(r["load"], 100)
        self.assertEqual(r["route"][0], 0); self.assertEqual(r["route"][-1], 0)
        self.assertEqual(set(r["route"][1:-1]), {x["destination"] for x in r["chosen"]})

if __name__ == "__main__":
    unittest.main()
