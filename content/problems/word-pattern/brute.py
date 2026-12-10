class Solution:
    def wordPattern(self, pattern: str, s: str) -> bool:
        words = s.split()
        if len(words) != len(pattern):
            return False
        n = len(words)
        for i in range(n):
            for j in range(i + 1, n):
                if (pattern[i] == pattern[j]) != (words[i] == words[j]):
                    return False
        return True
