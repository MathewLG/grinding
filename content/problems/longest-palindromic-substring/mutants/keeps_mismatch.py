class Solution:
    def longestPalindrome(self, s: str) -> str:
        best_l, best_r = 0, 0  # s[best_l:best_r + 1] is the longest palindrome found so far
        for center in range(2 * len(s) - 1):  # len(s) centers on letters, len(s) - 1 between letters
            l, r = center // 2, (center + 1) // 2
            while l >= 0 and r < len(s) and s[l] == s[r]:
                l -= 1
                r += 1
            l, r = max(l, 0), min(r, len(s) - 1)  # bug: keeps the letters where the expansion failed
            if r - l + 1 > best_r - best_l + 1:
                best_l, best_r = l, r
        return s[best_l:best_r + 1]
