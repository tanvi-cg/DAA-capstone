"""Phase 2a - Parcel prioritisation using sorting.

Merge Sort is used for the planner because it is O(n log n) in the best,
average and worst case and is STABLE (parcels with equal keys keep their
original order). Insertion Sort is included only as a baseline for the
runtime comparison in Phase 4.
"""


def parcel_key(p):
    """Sort key: earliest deadline first, then highest priority, then lowest id."""
    return (p["deadline"], -p["priority"], p["id"])


def merge_sort(items, key=parcel_key):
    """Return a new list sorted by `key` using Merge Sort. O(n log n) time, O(n) space."""
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    return _merge(left, right, key)


def _merge(left, right, key):
    merged, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):   # <= keeps the sort stable
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def insertion_sort(items, key=parcel_key):
    """Baseline O(n^2) sort used only for benchmarking."""
    arr = list(items)
    for i in range(1, len(arr)):
        cur = arr[i]
        j = i - 1
        while j >= 0 and key(arr[j]) > key(cur):
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = cur
    return arr
