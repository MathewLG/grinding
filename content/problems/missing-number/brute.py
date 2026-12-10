class Solution:
    def missingNumber(self, nums: list[int]) -> int:
        for k in range(len(nums) + 1):
            found = False
            for x in nums:  # scan the whole list for k: O(n²)
                if x == k:
                    found = True
                    break
            if not found:
                return k
        return -1
