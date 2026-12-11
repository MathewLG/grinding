class Solution:
    def hIndex(self, citations: list[int]) -> int:
        n = len(citations)
        for h in range(n, -1, -1):  # try every h from the largest, recounting each time
            if sum(1 for c in citations if c >= h) >= h:
                return h
        return 0
