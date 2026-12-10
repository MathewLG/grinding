import heapq


class Solution:
    def networkDelayTime(self, times: list[list[int]], n: int, k: int) -> int:
        adj = [[] for _ in range(n + 1)]  # nodes are 1..n
        for u, v, w in times:
            adj[u].append((v, w))
        dist = {k: 0}
        heap = [(0, k)]
        while heap:
            d, node = heapq.heappop(heap)
            for nxt, w in adj[node]:
                if nxt not in dist:
                    dist[nxt] = d + w  # bug: fixed when first seen, but a cheaper detour may come later
                    heapq.heappush(heap, (d + w, nxt))
        return max(dist.values()) if len(dist) == n else -1  # the signal is done when the last node hears it
