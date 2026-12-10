class Solution:
    def findMin(self, nums: List[int]) -> int:
        l, r = 0, len(nums) - 1  # the minimum is somewhere in nums[l..r]
        while l < r:
            mid = (l + r) // 2
            if nums[mid] > nums[r]:
                l = mid + 1  # the drop, and so the minimum, is right of mid
            else:
                r = mid  # nums[mid..r] is sorted, so the minimum is at mid or left of it
        return nums[l]
