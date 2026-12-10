class Solution:
    def minEatingSpeed(self, piles: List[int], h: int) -> int:
        l, r = 1, max(piles)  # the answer is in [l, r]: max(piles) is always fast enough
        while l < r:
            k = (l + r) // 2
            hours = sum((p + k - 1) // k for p in piles)  # ceil(p / k) hours per pile
            if hours <= h:
                r = k  # k works, so the answer is k or slower
            else:
                l = k + 1  # k is too slow, so the answer is faster
        return l
