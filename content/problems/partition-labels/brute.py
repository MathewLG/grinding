class Solution:
    def partitionLabels(self, s: str) -> list[int]:
        n = len(s)
        sizes = []
        start = end = 0
        for i in range(n):
            far = i
            for j in range(i, n):  # rescan the rest of s for the last copy of s[i]: O(n²)
                if s[j] == s[i]:
                    far = j
            end = max(end, far)
            if i == end:
                sizes.append(end - start + 1)
                start = i + 1
        return sizes
