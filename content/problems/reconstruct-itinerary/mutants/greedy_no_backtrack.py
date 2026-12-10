from collections import defaultdict


class Solution:
    def findItinerary(self, tickets: list[list[str]]) -> list[str]:
        out = defaultdict(list)
        for a, b in sorted(tickets, reverse=True):
            out[a].append(b)
        route = ["JFK"]
        while out[route[-1]]:  # bug: always the smallest ticket, even if it leads to a dead end too early
            route.append(out[route[-1]].pop())
        return route
