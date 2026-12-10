class Solution:
    def findMaximizedCapital(self, k: int, w: int, profits: List[int], capital: List[int]) -> int:
        projects = sorted(zip(capital, profits))  # cheapest first
        available = []  # max-heap (negated) of profits we can afford
        i = 0
        for _ in range(k):
            while i < len(projects) and projects[i][0] <= w:
                heapq.heappush(available, (projects[i][0], -projects[i][1]))
                i += 1
            if not available:
                break  # nothing affordable, and capital can't grow
            w -= heapq.heappop(available)[1]
        return w
