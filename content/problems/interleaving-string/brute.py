class Solution:
    def isInterleave(self, s1: str, s2: str, s3: str) -> bool:
        if len(s1) + len(s2) != len(s3):
            return False

        def can(i, j):  # tries both sources at every letter: exponential
            if i == len(s1) and j == len(s2):
                return True
            k = i + j
            return ((i < len(s1) and s1[i] == s3[k] and can(i + 1, j))
                    or (j < len(s2) and s2[j] == s3[k] and can(i, j + 1)))

        return can(0, 0)
