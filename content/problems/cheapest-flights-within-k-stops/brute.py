class Solution:
    def findCheapestPrice(self, n: int, flights: list[list[int]], src: int, dst: int, k: int) -> int:
        out = [[] for _ in range(n)]
        for a, b, p in flights:
            out[a].append((b, p))
        best = float("inf")
        stack = [(src, 0, 0, {src})]  # try every route with at most k + 1 flights: exponential
        while stack:
            city, spent, used, seen = stack.pop()
            if city == dst:
                best = min(best, spent)
                continue
            if used == k + 1:
                continue
            for nxt, p in out[city]:
                if nxt not in seen:
                    stack.append((nxt, spent + p, used + 1, seen | {nxt}))
        return -1 if best == float("inf") else best
