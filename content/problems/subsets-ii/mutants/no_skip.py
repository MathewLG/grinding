class Solution:
    def subsetsWithDup(self, nums: list[int]) -> list[list[int]]:
        nums = sorted(nums)  # equal values become neighbours
        out = []
        path = []

        def backtrack(start):  # path is a subset; extend it with values from nums[start:]
            out.append(path[:])  # every path built this way is a new subset
            for j in range(start, len(nums)):
                path.append(nums[j])
                backtrack(j + 1)
                path.pop()

        backtrack(0)
        return out
