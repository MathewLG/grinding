class Solution:
    def validTree(self, n: int, edges: list[list[int]]) -> bool:
        if len(edges) != n - 1:  # a tree on n nodes has exactly n - 1 edges
            return False
        return True  # bug: n - 1 edges, but never checks that they connect everything
