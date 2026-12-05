"""Phase 2b - Box filling with 0/1 Knapsack (Dynamic Programming).

Each parcel has a weight (kg) and a priority score (the "value" we want to
maximise). The delivery van/box has a weight capacity. Every parcel is either
taken or left (0/1), so the greedy approach is not guaranteed optimal; DP is.

Time  : O(n * W)      Space : O(n * W) (full table kept so we can back-track
and show the DP table as evidence).
"""


def knapsack_dp(parcels, capacity):
    """Return (best_value, selected_parcels, dp_table)."""
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        w, v = parcels[i - 1]["weight"], parcels[i - 1]["priority"]
        for c in range(capacity + 1):
            dp[i][c] = dp[i - 1][c]                       # skip parcel i
            if w <= c and dp[i - 1][c - w] + v > dp[i][c]:
                dp[i][c] = dp[i - 1][c - w] + v           # take parcel i

    # back-track to recover which parcels were chosen
    selected, c = [], capacity
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            selected.append(parcels[i - 1])
            c -= parcels[i - 1]["weight"]
    selected.reverse()
    return dp[n][capacity], selected, dp


def knapsack_greedy(parcels, capacity):
    """Value/weight greedy - fast but NOT always optimal (used for comparison)."""
    chosen, load, value = [], 0, 0
    for p in sorted(parcels, key=lambda p: p["priority"] / p["weight"], reverse=True):
        if load + p["weight"] <= capacity:
            chosen.append(p); load += p["weight"]; value += p["priority"]
    return value, chosen


def print_dp_table(parcels, dp, capacity, max_cols=21):
    """Pretty-print (part of) the DP table as evidence."""
    cols = min(capacity, max_cols - 1)
    print("DP table (rows = parcels considered, cols = capacity 0.." + str(cols) + ")")
    print("        " + " ".join(f"{c:3d}" for c in range(cols + 1)))
    for i, row in enumerate(dp):
        label = "none" if i == 0 else f"P{parcels[i-1]['id']}"
        print(f"{label:>6}: " + " ".join(f"{x:3d}" for x in row[:cols + 1]))
