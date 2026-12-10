class Solution:
    def maxSlidingWindow(self, nums: List[int], k: int) -> List[int]:
        dq = deque()
        out = []
        for r, x in enumerate(nums):
            while dq and nums[dq[-1]] <= x:
                dq.pop()
            dq.append(r)
            if dq[0] < r - k:
                dq.popleft()
            if r >= k - 1:
                out.append(nums[dq[0]])
        return out
