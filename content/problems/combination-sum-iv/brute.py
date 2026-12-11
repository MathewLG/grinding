class Solution:
    def combinationSum4(self, nums: list[int], target: int) -> int:
        if target == 0:
            return 1
        # every choice of the first number, recomputing the same remainders again and again
        return sum(self.combinationSum4(nums, target - x) for x in nums if x <= target)
