class Solution:
    def longestPalindrome(self, s: str) -> str:
        best = s[0]
        for i in range(len(s)):  # every substring, checked letter by letter: O(n³)
            for j in range(i + len(best), len(s)):
                a, b = i, j
                while a < b and s[a] == s[b]:
                    a += 1
                    b -= 1
                if a >= b:
                    best = s[i:j + 1]
        return best
