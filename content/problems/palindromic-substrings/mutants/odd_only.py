class Solution:
    def countSubstrings(self, s: str) -> int:
        count = 0
        for center in range(len(s)):  # bug: only centers on letters, so even-length palindromes are missed
            l, r = center, center
            while l >= 0 and r < len(s) and s[l] == s[r]:
                count += 1  # s[l:r + 1] is a palindrome; the next one around this center needs a matching outer pair
                l -= 1
                r += 1
        return count
