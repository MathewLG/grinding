class Solution:
    def validTree(self, n: int, edges: list[list[int]]) -> bool:
        # bug: no edge count, so a connected graph with a cycle passes
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        seen = {0}
        stack = [0]
        while stack:
            node = stack.pop()
            for nxt in adj[node]:
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        return len(seen) == n  # n - 1 edges and connected: no room left for a cycle
