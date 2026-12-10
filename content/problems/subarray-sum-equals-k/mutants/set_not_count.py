class Solution:
    def subarraySum(self, nums: List[int], k: int) -> int:
        seen = {0}
        total = 0
        found = 0
        for x in nums:
            total += x
            if total - k in seen:
                found += 1
            seen.add(total)
        return found
