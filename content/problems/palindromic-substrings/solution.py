class Solution:
    def countSubstrings(self, s: str) -> int:
        count = 0
        for center in range(2 * len(s) - 1):  # len(s) centers on letters, len(s) - 1 between letters
            l, r = center // 2, (center + 1) // 2
            while l >= 0 and r < len(s) and s[l] == s[r]:
                count += 1  # s[l:r + 1] is a palindrome; the next one around this center needs a matching outer pair
                l -= 1
                r += 1
        return count
