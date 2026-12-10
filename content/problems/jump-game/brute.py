class Solution:
    def canJump(self, nums: list[int]) -> bool:
        n = len(nums)
        ok = [False] * n
        ok[0] = True
        for i in range(n):
            if ok[i]:
                for j in range(i + 1, min(n, i + nums[i] + 1)):  # mark every landing spot: O(n²) with big jumps
                    ok[j] = True
        return ok[-1]
