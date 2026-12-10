class Solution:
    def hIndex(self, citations: list[int]) -> int:
        n = len(citations)
        count = [0] * (n + 1)  # count[k]: papers with exactly k citations (k = n means n or more)
        for c in citations:
            count[min(c, n)] += 1  # h can't exceed n, so bigger counts all behave like n
        papers = 0  # papers with at least h citations
        for h in range(n, -1, -1):
            papers += count[h]
            if papers >= h:
                return h  # the first (largest) h with enough papers
        return 0
