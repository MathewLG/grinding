class Solution:
    def findMaxForm(self, strs: list[str], m: int, n: int) -> int:
        best = [[0] * (n + 1) for _ in range(m + 1)]  # best[z][o]: most strings that fit in z zeros and o ones
        for s in strs:
            zeros, ones = s.count("0"), s.count("1")
            for z in range(zeros, m + 1):
                for o in range(ones, n + 1):
                    best[z][o] = max(best[z][o], best[z - zeros][o - ones] + 1)  # skip s, or take it
        return best[m][n]
