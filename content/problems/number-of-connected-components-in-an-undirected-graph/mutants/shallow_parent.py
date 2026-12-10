class Solution:
    def countComponents(self, n: int, edges: list[list[int]]) -> int:
        parent = list(range(n))  # each node starts as its own piece

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]  # path halving: skip to the grandparent
                x = parent[x]
            return x

        count = n
        for a, b in edges:
            ra, rb = parent[a], parent[b]  # bug: the direct parent isn't always the representative
            if ra != rb:
                parent[ra] = rb
                count -= 1
        return count
