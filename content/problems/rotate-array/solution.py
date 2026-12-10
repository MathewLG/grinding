class Solution:
    def rotate(self, nums: List[int], k: int) -> None:
        n = len(nums)
        k %= n

        def reverse(l, r):
            while l < r:
                nums[l], nums[r] = nums[r], nums[l]
                l += 1
                r -= 1

        reverse(0, n - 1)  # the last k values move to the front, backwards
        reverse(0, k - 1)  # fix the order of the first k
        reverse(k, n - 1)  # fix the order of the rest
