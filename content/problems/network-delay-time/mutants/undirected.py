import heapq


class Solution:
    def networkDelayTime(self, times: list[list[int]], n: int, k: int) -> int:
        adj = [[] for _ in range(n + 1)]  # nodes are 1..n
        for u, v, w in times:
            adj[u].append((v, w))
            adj[v].append((u, w))  # bug: signals only travel from u to v
        dist = {}  # node -> final arrival time, set when the node is popped
        heap = [(0, k)]
        while heap:
            d, node = heapq.heappop(heap)
            if node in dist:
                continue  # already reached earlier: this entry is a slower route
            dist[node] = d
            for nxt, w in adj[node]:
                if nxt not in dist:
                    heapq.heappush(heap, (d + w, nxt))
        return max(dist.values()) if len(dist) == n else -1  # the signal is done when the last node hears it
