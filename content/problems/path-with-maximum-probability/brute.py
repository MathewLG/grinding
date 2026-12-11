class Solution:
    def maxProbability(self, n: int, edges: list[list[int]], succProb: list[float], start_node: int, end_node: int) -> float:
        best = [0.0] * n
        best[start_node] = 1.0
        for _ in range(n - 1):  # Bellman-Ford style: improve along every edge, up to n - 1 rounds
            changed = False
            for (a, b), p in zip(edges, succProb):
                if best[a] * p > best[b]:
                    best[b] = best[a] * p
                    changed = True
                if best[b] * p > best[a]:
                    best[a] = best[b] * p
                    changed = True
            if not changed:
                break
        return best[end_node]
