class Solution:
    def permute(self, nums: list[int]) -> list[list[int]]:
        out = []
        path = []
        used = [False] * len(nums)  # used[j]: nums[j] is already in path

        def backtrack(start=0):
            if len(path) == len(nums):
                out.append(path[:])  # every value is placed: one full order
                return
            for j in range(start, len(nums)):
                if used[j]:
                    continue  # already placed earlier in this order
                used[j] = True
                path.append(nums[j])
                backtrack(j + 1)
                path.pop()
                used[j] = False  # free it again for the other orders

        backtrack()
        return out
