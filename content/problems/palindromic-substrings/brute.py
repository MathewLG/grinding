class Solution:
    def countSubstrings(self, s: str) -> int:
        count = 0
        for i in range(len(s)):  # every substring, checked letter by letter: O(n³)
            for j in range(i, len(s)):
                a, b = i, j
                while a < b and s[a] == s[b]:
                    a += 1
                    b -= 1
                if a >= b:
                    count += 1
        return count
