import heapq


class Solution:
    def maxProbability(self, n: int, edges: list[list[int]], succProb: list[float], start_node: int, end_node: int) -> float:
        adj = [[] for _ in range(n)]
        for (a, b), p in zip(edges, succProb):
            adj[a].append((b, p))
            adj[b].append((a, p))  # edges work in both directions
        best = {}  # node -> highest success probability, final once popped
        heap = [(-1.0, start_node)]  # negated, so heapq pops the most likely route first
        while heap:
            neg, node = heapq.heappop(heap)
            if node in best:
                continue  # already reached by a more likely route
            best[node] = -neg
            if node == end_node:
                return -neg
            for nxt, p in adj[node]:
                if nxt not in best:
                    heapq.heappush(heap, (neg * p, nxt))  # probabilities multiply along a path
        return 0.0  # end_node can't be reached
