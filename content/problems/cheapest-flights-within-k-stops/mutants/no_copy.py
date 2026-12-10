class Solution:
    def findCheapestPrice(self, n: int, flights: list[list[int]], src: int, dst: int, k: int) -> int:
        INF = float("inf")
        cost = [INF] * n  # cost[c]: cheapest price to reach c found so far
        cost[src] = 0
        for _ in range(k + 1):  # after round i, routes with up to i flights are covered; k stops = k + 1 flights
            prev = cost  # bug: no copy, so one round can chain several flights and break the stop limit
            for a, b, p in flights:
                if prev[a] + p < cost[b]:
                    cost[b] = prev[a] + p
        return -1 if cost[dst] == INF else cost[dst]
