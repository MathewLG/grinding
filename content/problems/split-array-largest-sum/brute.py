class Solution:
    def splitArray(self, nums: List[int], k: int) -> int:
        n = len(nums)
        prefix = [0]
        for x in nums:
            prefix.append(prefix[-1] + x)
        INF = float("inf")
        # best[j][i] = smallest possible largest sum when nums[:i] is split into j parts
        best = [[INF] * (n + 1) for _ in range(k + 1)]
        best[0][0] = 0
        for j in range(1, k + 1):
            for i in range(1, n + 1):
                for s in range(j - 1, i):
                    cand = max(best[j - 1][s], prefix[i] - prefix[s])
                    if cand < best[j][i]:
                        best[j][i] = cand
        return best[k][n]
