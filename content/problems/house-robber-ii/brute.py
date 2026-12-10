class Solution:
    def rob(self, nums: list[int]) -> int:
        if len(nums) == 1:
            return nums[0]
        return max(self.line(nums[1:]), self.line(nums[:-1]))

    def line(self, houses: list[int]) -> int:
        def best(i):  # best loot from the first i houses, recomputed from scratch every time
            if i <= 0:
                return 0
            return max(best(i - 1), best(i - 2) + houses[i - 1])

        return best(len(houses))
