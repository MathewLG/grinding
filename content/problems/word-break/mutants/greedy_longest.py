class Solution:
    def wordBreak(self, s: str, wordDict: list[str]) -> bool:
        i = 0
        while i < len(s):  # bug: always takes the longest word that fits, with no way to back out
            fits = [w for w in wordDict if s.startswith(w, i)]
            if not fits:
                return False
            i += max(len(w) for w in fits)
        return True
