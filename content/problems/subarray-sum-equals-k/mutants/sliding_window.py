class Solution:
    def subarraySum(self, nums: List[int], k: int) -> int:
        l = 0
        total = 0
        found = 0
        for r in range(len(nums)):
            total += nums[r]
            while total > k and l < r:
                total -= nums[l]
                l += 1
            if total == k:
                found += 1
        return found
