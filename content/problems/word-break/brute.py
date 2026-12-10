class Solution:
    def wordBreak(self, s: str, wordDict: list[str]) -> bool:
        def can(i):  # can s[i:] be split? recomputed for the same i again and again
            if i == len(s):
                return True
            return any(s.startswith(w, i) and can(i + len(w)) for w in wordDict)

        return can(0)
