class Solution:
    def validPalindrome(self, s: str) -> bool:
        l, r = 0, len(s) - 1
        skipped = False
        while l < r:
            if s[l] != s[r]:
                if skipped:
                    return False
                skipped = True
                l += 1
                continue
            l, r = l + 1, r - 1
        return True
