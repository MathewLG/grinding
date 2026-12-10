class Solution:
    def searchInsert(self, nums: List[int], target: int) -> int:
        l, r = 0, len(nums)  # the answer is somewhere in [l, r]
        while l < r:
            mid = (l + r) // 2
            if nums[mid] < target:
                l = mid + 1  # target goes after mid
            else:
                r = mid  # mid could be the answer
        return l
