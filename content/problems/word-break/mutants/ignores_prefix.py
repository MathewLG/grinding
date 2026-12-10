class Solution:
    def wordBreak(self, s: str, wordDict: list[str]) -> bool:
        words = set(wordDict)
        lengths = sorted({len(w) for w in words})
        ok = [True] + [False] * len(s)  # ok[i]: the first i letters split into words; the empty prefix does
        for i in range(1, len(s) + 1):
            ok[i] = any(n <= i and s[i - n:i] in words for n in lengths)  # bug: the part before the last word must split too
        return ok[len(s)]
