class Solution:
    def hIndex(self, citations: list[int]) -> int:
        n = len(citations)
        count = [0] * (max(citations) + 1)  # count[k]: papers with exactly k citations
        for c in citations:
            count[c] += 1
        papers = 0  # papers with at least h citations
        for h in range(min(n, max(citations)), -1, -1):
            papers += count[h]
            if papers >= h:
                return h  # the first (largest) h with enough papers
        return 0
