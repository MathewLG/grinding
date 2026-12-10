class Solution:
    def permuteUnique(self, nums: list[int]) -> list[list[int]]:
        nums = sorted(nums)  # equal values become neighbours
        out = []
        path = []
        used = [False] * len(nums)  # used[j]: nums[j] is already in path

        def backtrack():
            if len(path) == len(nums):
                out.append(path[:])  # every value is placed: one distinct order
                return
            for j in range(len(nums)):
                if used[j]:
                    continue  # already placed earlier in this order
                if j > 0 and nums[j] == nums[j - 1] and not used[j - 1]:
                    continue  # equal copies are placed left to right only, so each order appears once
                used[j] = True
                path.append(nums[j])
                backtrack()
                path.pop()
                used[j] = False  # free it again for the other orders

        backtrack()
        return out
