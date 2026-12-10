class Solution:
    def trap(self, height: List[int]) -> int:
        left_max = 0
        water = 0
        for h in height:
            left_max = max(left_max, h)
            water += left_max - h
        return water
