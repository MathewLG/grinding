class Solution:
    def splitArray(self, nums: List[int], k: int) -> int:
        def parts_needed(limit):
            parts, total = 1, 0
            for x in nums:
                if total + x > limit:
                    parts += 1  # start a new part with x
                    total = 0
                total += x
            return parts

        l, r = sum(nums) // k, sum(nums)
        while l < r:
            mid = (l + r) // 2
            if parts_needed(mid) <= k:
                r = mid  # mid is achievable; try smaller
            else:
                l = mid + 1
        return l
