class Solution:
    def findDuplicate(self, nums: list[int]) -> int:
        l, r = 1, len(nums) - 1
        while l < r:
            mid = (l + r) // 2
            count = sum(1 for x in nums if x <= mid)
            if count > mid + 1:
                r = mid
            else:
                l = mid + 1
        return l
