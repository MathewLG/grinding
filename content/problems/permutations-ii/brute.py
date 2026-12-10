class Solution:
    def permuteUnique(self, nums: list[int]) -> list[list[int]]:
        seen = set()
        path = []
        used = [False] * len(nums)

        def backtrack():  # every order of the positions, duplicates included
            if len(path) == len(nums):
                seen.add(tuple(path))  # the set drops the repeated orders
                return
            for j in range(len(nums)):
                if not used[j]:
                    used[j] = True
                    path.append(nums[j])
                    backtrack()
                    path.pop()
                    used[j] = False

        backtrack()
        return [list(p) for p in seen]
