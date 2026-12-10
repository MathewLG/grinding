class Solution:
    def subsets(self, nums: list[int]) -> list[list[int]]:
        out = []
        path = []

        def backtrack(i):  # decide, one by one, whether each of nums[i:] joins path
            out.append(path[:])
            if i == len(nums):
                return
            path.append(nums[i])  # choice 1: take nums[i]...
            backtrack(i + 1)  # ...and decide the rest with it
            path.pop()  # undo the choice
            backtrack(i + 1)  # choice 2: skip nums[i]

        backtrack(0)
        return out
