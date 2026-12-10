class Solution:
    def summaryRanges(self, nums: List[int]) -> List[str]:
        out = []
        l = 0
        for r in range(len(nums)):
            if r + 1 == len(nums) or nums[r + 1] != nums[r] + 1:
                out.append(str(nums[l]) if l == r else f"{nums[l]}->{nums[r]}")
                l = r + 1
        return out
