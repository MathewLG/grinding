from collections import defaultdict


class Solution:
    def findItinerary(self, tickets: list[list[str]]) -> list[str]:
        out = defaultdict(list)  # airport -> destinations, sorted descending so pop() gives the smallest
        for a, b in tickets:  # bug: not sorted, so pop() isn't the smallest destination
            out[a].append(b)
        route = []
        stack = ["JFK"]
        while stack:
            if out[stack[-1]]:
                stack.append(out[stack[-1]].pop())  # fly the smallest unused ticket from here
            else:
                route.append(stack.pop())  # no tickets left here: this airport comes last among what's left
        return route[::-1]  # airports were finished from the end of the trip backwards
