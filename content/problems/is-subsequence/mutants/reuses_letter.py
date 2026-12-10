class Solution:
    def isSubsequence(self, s: str, t: str) -> bool:
        j = 0
        for ch in s:
            while j < len(t) and t[j] != ch:
                j += 1
            if j == len(t):
                return False
        return True
