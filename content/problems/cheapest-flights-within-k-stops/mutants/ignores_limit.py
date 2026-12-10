import heapq


class Solution:
    def findCheapestPrice(self, n: int, flights: list[list[int]], src: int, dst: int, k: int) -> int:
        out = [[] for _ in range(n)]
        for a, b, p in flights:
            out[a].append((b, p))
        done = set()
        heap = [(0, src)]
        while heap:  # bug: plain Dijkstra finds the cheapest route, ignoring how many stops it makes
            spent, city = heapq.heappop(heap)
            if city == dst:
                return spent
            if city in done:
                continue
            done.add(city)
            for nxt, p in out[city]:
                heapq.heappush(heap, (spent + p, nxt))
        return -1
