class Solution:
    def rob(self, nums: list[int]) -> int:
        def best(i):  # best loot from the first i houses, recomputed from scratch every time
            if i <= 0:
                return 0
            return max(best(i - 1), best(i - 2) + nums[i - 1])

        return best(len(nums))
