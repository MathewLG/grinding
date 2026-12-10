class Solution:
    def longestDiverseString(self, a: int, b: int, c: int) -> str:
        heap = [(-n, ch) for n, ch in ((a, "a"), (b, "b"), (c, "c")) if n > 0]
        heapq.heapify(heap)
        out = []
        while heap:
            n, ch = heapq.heappop(heap)
            if len(out) >= 2 and out[-1] == out[-2] == ch:
                if not heap:
                    break  # only this letter is left, and a third copy isn't allowed
                n2, ch2 = heapq.heappop(heap)  # use the runner-up once instead
                out.append(ch2)
                if n2 + 1 < 0:
                    heapq.heappush(heap, (n2 + 1, ch2))
                heapq.heappush(heap, (n, ch))
            else:
                out.append(ch)
                if n + 1 < 0:
                    heapq.heappush(heap, (n + 1, ch))
        return "".join(out)
