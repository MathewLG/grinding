class Solution:
    def search(self, nums: List[int], target: int) -> int:
        l, r = 0, len(nums) - 1  # target, if present, is somewhere in nums[l..r]
        while l <= r:
            mid = (l + r) // 2
            if nums[mid] == target:
                return mid
            if nums[mid] < target:
                l = mid + 1  # nums[mid] and everything left of it are too small
            else:
                r = mid - 1  # nums[mid] and everything right of it are too big
        return -1
