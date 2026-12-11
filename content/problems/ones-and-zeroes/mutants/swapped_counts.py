class Solution:
    def findMaxForm(self, strs: list[str], m: int, n: int) -> int:
        best = [[0] * (n + 1) for _ in range(m + 1)]  # best[z][o]: most strings that fit in z zeros and o ones
        for s in strs:
            zeros, ones = s.count("1"), s.count("0")
            for z in range(m, zeros - 1, -1):  # downward, so s is used at most once
                for o in range(n, ones - 1, -1):
                    best[z][o] = max(best[z][o], best[z - zeros][o - ones] + 1)  # skip s, or take it
        return best[m][n]
