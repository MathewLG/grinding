class Solution:
    def lastStoneWeightII(self, stones: list[int]) -> int:
        n = len(stones)
        best = sum(stones)
        for mask in range(1 << n):  # every split into two groups
            side = sum(stones[i] for i in range(n) if mask >> i & 1)
            best = min(best, abs(sum(stones) - 2 * side))
        return best
