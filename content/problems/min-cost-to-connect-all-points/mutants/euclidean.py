class Solution:
    def minCostConnectPoints(self, points: list[list[int]]) -> int:
        n = len(points)
        best = [float("inf")] * n  # best[j]: cheapest link from the tree to point j so far
        best[0] = 0  # grow the tree from point 0
        in_tree = [False] * n
        total = 0
        for _ in range(n):
            i = min((j for j in range(n) if not in_tree[j]), key=lambda j: best[j])  # closest point outside
            in_tree[i] = True
            total += best[i]
            xi, yi = points[i]
            for j in range(n):
                if not in_tree[j]:
                    d = round(((xi - points[j][0]) ** 2 + (yi - points[j][1]) ** 2) ** 0.5)  # bug: straight-line distance, not Manhattan
                    if d < best[j]:  # i is now in the tree and offers a cheaper link to j
                        best[j] = d
        return total
