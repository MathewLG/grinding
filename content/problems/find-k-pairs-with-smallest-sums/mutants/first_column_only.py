class Solution:
    def kSmallestPairs(self, nums1: List[int], nums2: List[int], k: int) -> List[List[int]]:
        out = []
        i = j = 0
        while len(out) < k and i < len(nums1) and j < len(nums2):
            out.append([nums1[i], nums2[j]])
            if i + 1 < len(nums1) and (j + 1 >= len(nums2) or nums1[i + 1] + nums2[j] <= nums1[i] + nums2[j + 1]):
                i += 1
            else:
                j += 1
        return out
