class Solution:
    def longestWord(self, words: List[str]) -> str:
        best = ""
        for w in words:
            if all(w[:k] in words for k in range(1, len(w))):  # every shorter prefix must be a word (list scan)
                if len(w) > len(best) or (len(w) == len(best) and w < best):
                    best = w
        return best
