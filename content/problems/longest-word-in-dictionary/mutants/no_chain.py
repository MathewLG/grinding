class Solution:
    def longestWord(self, words: List[str]) -> str:
        best = ""
        for w in words:
            if len(w) > len(best) or (len(w) == len(best) and w < best):
                best = w
        return best
