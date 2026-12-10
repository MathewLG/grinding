from collections import Counter


def check(inp, expected, actual):
    """Any k pairs with the k smallest sums are accepted (ties can be broken either way)."""
    a, b = inp["nums1"], inp["nums2"]
    if not isinstance(actual, list) or len(actual) != len(expected):
        return False
    c1, c2 = Counter(a), Counter(b)
    used = Counter()
    for p in actual:
        if not isinstance(p, list) or len(p) != 2:
            return False
        used[(p[0], p[1])] += 1
    for (u, v), times in used.items():
        if times > c1[u] * c2[v]:
            return False
    return sorted(u + v for u, v in actual) == sorted(u + v for u, v in expected)
