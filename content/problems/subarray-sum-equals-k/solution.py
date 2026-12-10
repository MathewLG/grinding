class Solution:
    def subarraySum(self, nums: List[int], k: int) -> int:
        count = {0: 1}  # the empty prefix
        total = 0
        found = 0
        for x in nums:
            total += x
            found += count.get(total - k, 0)
            count[total] = count.get(total, 0) + 1
        return found
