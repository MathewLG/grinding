class Solution:
    def countSubstrings(self, s: str) -> int:
        count = 0
        for center in range(2 * len(s) - 1):  # len(s) centers on letters, len(s) - 1 between letters
            l, r = center // 2, (center + 1) // 2
            if s[l] == s[r]:
                count += 1  # bug: a center can hold several nested palindromes, not just one
        return count
