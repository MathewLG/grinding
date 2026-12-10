class Solution:
    def containsNearbyDuplicate(self, nums: List[int], k: int) -> bool:
        window = set()
        for i, x in enumerate(nums):
            if x in window:
                return True  # a copy within the last k positions
            window.add(x)
            if len(window) > k:
                window.remove(nums[i - k])  # slid out of range
        return False
