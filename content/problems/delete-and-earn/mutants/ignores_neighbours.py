class Solution:
    def deleteAndEarn(self, nums: list[int]) -> int:
        points = [0] * (max(nums) + 1)  # points[v]: what taking every copy of v earns
        for x in nums:
            points[x] += x
        skip, take = 0, 0  # best totals over values < v, without / with taking v - 1
        for v in range(len(points)):
            skip, take = max(skip, take), max(skip, take) + points[v]  # taking v rules out taking v - 1
        return max(skip, take)
