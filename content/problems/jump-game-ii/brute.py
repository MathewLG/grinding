class Solution:
    def jump(self, nums: list[int]) -> int:
        n = len(nums)
        fewest = [0] + [n] * (n - 1)  # fewest[j]: fewest jumps to land on j
        for i in range(n):
            for j in range(i + 1, min(n, i + nums[i] + 1)):  # relax every landing spot: O(n²) with long jumps
                fewest[j] = min(fewest[j], fewest[i] + 1)
        return fewest[-1]
