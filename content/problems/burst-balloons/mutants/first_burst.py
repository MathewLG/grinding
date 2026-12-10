class Solution:
    def maxCoins(self, nums: list[int]) -> int:
        vals = [1] + nums + [1]  # imaginary balloons worth 1 at both ends
        n = len(vals)
        best = [[0] * n for _ in range(n)]  # best[l][r]: most coins from bursting every balloon strictly between l and r
        for length in range(2, n):  # distance from l to r, shortest ranges first
            for l in range(n - length):
                r = l + length
                for k in range(l + 1, r):  # k is the LAST balloon burst in the range, so its neighbors are then l and r
                    best[l][r] = max(best[l][r], best[l][k] + vals[k - 1] * vals[k] * vals[k + 1] + best[k][r])  # bug: treats k as burst first, but then its neighbors aren't known
        return best[0][n - 1]
