import heapq


class Solution:
    def minInterval(self, intervals: list[list[int]], queries: list[int]) -> list[int]:
        intervals = sorted(intervals)  # by left end
        best = {}
        heap = []  # (size, right end) of every interval that starts at or before the current query
        i = 0
        for q in sorted(set(queries)):  # answer queries from left to right
            while i < len(intervals) and intervals[i][0] <= q:  # starts by q: a candidate from now on
                l, r = intervals[i]
                heapq.heappush(heap, (r - l + 1, r))
                i += 1
            while heap and heap[0][1] < q:  # ended before q; later queries are larger, so drop it for good
                heapq.heappop(heap)
            best[q] = heap[0][0] if heap else -1
        return [best[q] for q in queries]  # back to the original order
