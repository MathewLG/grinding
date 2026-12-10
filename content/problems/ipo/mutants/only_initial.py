class Solution:
    def findMaximizedCapital(self, k: int, w: int, profits: List[int], capital: List[int]) -> int:
        projects = sorted(zip(capital, profits))  # cheapest first
        available = []  # max-heap (negated) of profits we can afford
        i = 0
        while i < len(projects) and projects[i][0] <= w:
            heapq.heappush(available, -projects[i][1])
            i += 1
        for _ in range(k):
            if not available:
                break  # nothing affordable, and capital can't grow
            w -= heapq.heappop(available)  # take the most profitable one
        return w
