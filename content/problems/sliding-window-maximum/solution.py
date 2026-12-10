class Solution:
    def maxSlidingWindow(self, nums: List[int], k: int) -> List[int]:
        dq = deque()  # indices; their values decrease from front to back
        out = []
        for r, x in enumerate(nums):
            while dq and nums[dq[-1]] <= x:
                dq.pop()  # smaller values can never be a maximum again
            dq.append(r)
            if dq[0] <= r - k:
                dq.popleft()  # the front slid out of the window
            if r >= k - 1:
                out.append(nums[dq[0]])
        return out
