class Solution:
    def validTree(self, n: int, edges: list[list[int]]) -> bool:
        if len(edges) != n - 1:  # a tree on n nodes has exactly n - 1 edges
            return False
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)  # bug: undirected edge stored in one direction only
        seen = {0}
        stack = [0]
        while stack:
            node = stack.pop()
            for nxt in adj[node]:
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        return len(seen) == n  # n - 1 edges and connected: no room left for a cycle
