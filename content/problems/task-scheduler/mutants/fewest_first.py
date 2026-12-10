import heapq
from collections import Counter, deque


class Solution:
    def leastInterval(self, tasks: list[str], n: int) -> int:
        heap = list(Counter(tasks).values())  # min-heap: the type with the FEWEST copies runs first
        heapq.heapify(heap)
        cooling = deque()
        time = 0
        while heap or cooling:
            time += 1
            if heap:
                left = heapq.heappop(heap) - 1
                if left:
                    cooling.append((time + n, left))
            else:
                time = cooling[0][0]
            if cooling and cooling[0][0] == time:
                heapq.heappush(heap, cooling.popleft()[1])
        return time
