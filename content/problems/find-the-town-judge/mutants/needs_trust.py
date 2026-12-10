class Solution:
    def findJudge(self, n: int, trust: list[list[int]]) -> int:
        if not trust:
            return -1  # nobody trusts anybody: no judge?
        score = [0] * (n + 1)  # score[p] = (people trusting p) - (people p trusts)
        for a, b in trust:
            score[a] -= 1  # a trusts someone: a can't be the judge
            score[b] += 1
        for p in range(1, n + 1):
            if score[p] == n - 1:  # trusted by all n - 1 others and trusts nobody
                return p
        return -1
