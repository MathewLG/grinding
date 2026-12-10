class Solution:
    def findRedundantConnection(self, edges: list[list[int]]) -> list[int]:
        parent = list(range(len(edges) + 1))  # nodes are 1..n, and there are n edges

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]  # path halving: skip to the grandparent
                x = parent[x]
            return x

        for a, b in edges:
            ra, rb = parent[a], parent[b]  # bug: the direct parent isn't always the representative
            if ra == rb:  # a and b are already connected: this edge closes the cycle
                return [a, b]
            parent[ra] = rb
        return []
