class Solution:
    def merge(self, nums1: List[int], m: int, nums2: List[int], n: int) -> None:
        size = m
        for x in nums2:
            pos = size
            while pos > 0 and nums1[pos - 1] > x:
                nums1[pos] = nums1[pos - 1]
                pos -= 1
            nums1[pos] = x
            size += 1
