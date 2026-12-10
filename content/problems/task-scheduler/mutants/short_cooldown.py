import heapq
from collections import Counter, deque


class Solution:
    def leastInterval(self, tasks: list[str], n: int) -> int:
        heap = [-c for c in Counter(tasks).values()]  # max-heap of how many copies each task type has left
        heapq.heapify(heap)
        cooling = deque()  # (time it may run again, -copies left), in the order they ran
        time = 0
        while heap or cooling:
            time += 1
            if heap:
                left = heapq.heappop(heap) + 1  # run one copy of the type with the most copies left
                if left:
                    cooling.append((time + n - 1, left))
            else:
                time = cooling[0][0]  # nothing is ready: idle until the first cooldown ends
            if cooling and cooling[0][0] == time:
                heapq.heappush(heap, cooling.popleft()[1])  # its cooldown is over: it may run next
        return time
