class Solution:
    def majorityElement(self, nums: List[int]) -> int:
        candidate, count = None, 0
        for x in nums:
            if x == candidate:
                count += 1
            else:
                candidate, count = x, 1
        return candidate
