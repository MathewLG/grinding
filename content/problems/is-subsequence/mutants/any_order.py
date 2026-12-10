class Solution:
    def isSubsequence(self, s: str, t: str) -> bool:
        left = list(t)
        for ch in s:
            if ch not in left:
                return False
            left.remove(ch)
        return True
