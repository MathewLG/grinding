class Solution:
    def findJudge(self, n: int, trust: list[list[int]]) -> int:
        for p in range(1, n + 1):  # test each person against the whole trust list
            trusts_someone = any(a == p for a, b in trust)
            trusted_by = sum(1 for a, b in trust if b == p)
            if not trusts_someone and trusted_by == n - 1:
                return p
        return -1
