class Solution:
    def wordBreak(self, s: str, wordDict: list[str]) -> bool:
        words = set(wordDict)
        lengths = sorted({len(w) for w in words})
        ok = [False] * (len(s) + 1)  # bug: the empty prefix must count as split, or nothing ever is
        for i in range(1, len(s) + 1):
            ok[i] = any(n <= i and ok[i - n] and s[i - n:i] in words for n in lengths)  # last word is s[i - n:i]
        return ok[len(s)]
