class Solution:
    def findMedianSortedArrays(self, nums1: list[int], nums2: list[int]) -> float:
        A, B = nums1, nums2
        if len(A) > len(B):
            A, B = B, A  # binary search the shorter array
        total = len(A) + len(B)
        half = (total + 1) // 2  # size of the left half
        l, r = 0, len(A)
        while l <= r:
            i = (l + r) // 2  # take i elements from A
            j = half - i  # and the rest of the left half from B
            a_left = A[i - 1] if i > 0 else float("-inf")
            a_right = A[i] if i < len(A) else float("inf")
            b_left = B[j - 1] if j > 0 else float("-inf")
            b_right = B[j] if j < len(B) else float("inf")
            if a_left <= b_right and b_left <= a_right:
                if total % 2:
                    return float(max(a_left, b_left))
                return (max(a_left, b_left) + min(a_right, b_right)) / 2
            if a_left > b_right:
                r = i - 1  # took too many from A
            else:
                l = i + 1  # took too few from A
        return 0.0
