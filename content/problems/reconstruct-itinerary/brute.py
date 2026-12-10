from collections import defaultdict


class Solution:
    def findItinerary(self, tickets: list[list[str]]) -> list[str]:
        left = sorted(tickets)
        route = ["JFK"]
        while left:  # each step: the smallest ticket that still lets us use every remaining ticket
            cur, tried = route[-1], set()
            for i, (a, b) in enumerate(left):
                if a != cur or b in tried:
                    continue
                tried.add(b)
                rest = left[:i] + left[i + 1:]
                if self.reaches_all(b, rest):
                    left = rest
                    route.append(b)
                    break
        return route

    def reaches_all(self, start, rest):  # O(E): can every remaining ticket still be reached from start?
        adj = defaultdict(list)
        for a, b in rest:
            adj[a].append(b)
        seen, stack = {start}, [start]
        while stack:
            for nxt in adj[stack.pop()]:
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        return all(a in seen for a, _ in rest)
