class Solution:
    def searchRange(self, nums: List[int], target: int) -> List[int]:
        def first_at_least(t):
            l, r = 0, len(nums)
            while l < r:
                mid = (l + r) // 2
                if nums[mid] < t:
                    l = mid + 1
                else:
                    r = mid
            return l

        start = first_at_least(target)
        if start == len(nums) or nums[start] != target:
            return [-1, -1]  # target isn't there
        end = first_at_least(target + 1) - 1  # last copy is just before the first bigger value
        return [start, end]
