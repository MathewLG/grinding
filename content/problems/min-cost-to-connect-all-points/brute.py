class Solution:
    def minCostConnectPoints(self, points: list[list[int]]) -> int:
        n = len(points)
        in_tree = {0}
        total = 0
        while len(in_tree) < n:  # rescan every (tree, outside) pair for the cheapest link: O(n²) per step
            d, j = min((abs(points[i][0] - points[j][0]) + abs(points[i][1] - points[j][1]), j)
                       for i in in_tree for j in range(n) if j not in in_tree)
            in_tree.add(j)
            total += d
        return total
