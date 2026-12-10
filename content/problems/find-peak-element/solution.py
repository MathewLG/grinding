class Solution:
    def findPeakElement(self, nums: List[int]) -> int:
        l, r = 0, len(nums) - 1  # some peak lies in nums[l..r]
        while l < r:
            mid = (l + r) // 2
            if nums[mid] < nums[mid + 1]:
                l = mid + 1  # uphill to the right: a peak is ahead
            else:
                r = mid  # downhill: mid or something left of it is a peak
        return l
