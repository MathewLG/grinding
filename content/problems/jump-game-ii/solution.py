class Solution:
    def jump(self, nums: list[int]) -> int:
        jumps = 0
        end = far = 0  # end: the last index reachable with `jumps` jumps; far: the farthest with one more
        for i in range(len(nums) - 1):  # the last index needs no jump out of it
            far = max(far, i + nums[i])
            if i == end:  # every index reachable with `jumps` jumps has been seen
                jumps += 1
                end = far  # the next jump can land anywhere up to far
        return jumps
