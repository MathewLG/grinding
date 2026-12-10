class Solution:
    def longestDiverseString(self, a: int, b: int, c: int) -> str:
        heap = [(-n, ch) for n, ch in ((a, "a"), (b, "b"), (c, "c")) if n > 0]
        heapq.heapify(heap)
        out = []
        while heap:
            n, ch = heapq.heappop(heap)
            if len(out) >= 2 and out[-1] == out[-2] == ch:
                break
            else:
                out.append(ch)
                if n + 1 < 0:
                    heapq.heappush(heap, (n + 1, ch))
        return "".join(out)
