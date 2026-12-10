class Solution:
    def trap(self, height: List[int]) -> int:
        l, r = 0, len(height) - 1
        left_max = right_max = 0  # tallest bar seen from each side so far
        water = 0
        while l < r:
            if height[l] < height[r]:
                left_max = max(left_max, height[l])
                water += left_max - height[l]  # the right side is guaranteed taller
                l += 1
            else:
                right_max = max(right_max, height[r])
                water += right_max - height[r]  # the left side is guaranteed at least as tall
                r -= 1
        return water
