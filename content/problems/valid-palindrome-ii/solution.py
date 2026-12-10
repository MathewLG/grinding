class Solution:
    def validPalindrome(self, s: str) -> bool:
        def is_pal(l, r):
            while l < r:
                if s[l] != s[r]:
                    return False  # this deletion fails
                l, r = l + 1, r - 1
            return True  # the rest is a palindrome

        l, r = 0, len(s) - 1
        while l < r:
            if s[l] != s[r]:
                return is_pal(l + 1, r) or is_pal(l, r - 1)
            l, r = l + 1, r - 1  # both ends match
        return True  # no mismatch at all
