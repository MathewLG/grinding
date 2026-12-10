class Solution:
    def containsNearbyDuplicate(self, nums: List[int], k: int) -> bool:
        return len(set(nums)) < len(nums)
