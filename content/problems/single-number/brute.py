class Solution:
    def singleNumber(self, nums: list[int]) -> int:
        for x in nums:
            seen = 0
            for y in nums:  # count each value by rescanning: O(n²)
                if y == x:
                    seen += 1
            if seen == 1:
                return x
        return 0
