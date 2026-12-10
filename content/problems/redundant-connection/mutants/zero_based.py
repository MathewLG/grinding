class Solution:
    def findRedundantConnection(self, edges: list[list[int]]) -> list[int]:
        parent = list(range(len(edges)))  # bug: nodes are 1..n, so node n is out of range

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]  # path halving: skip to the grandparent
                x = parent[x]
            return x

        for a, b in edges:
            ra, rb = find(a), find(b)
            if ra == rb:  # a and b are already connected: this edge closes the cycle
                return [a, b]
            parent[ra] = rb
        return []
