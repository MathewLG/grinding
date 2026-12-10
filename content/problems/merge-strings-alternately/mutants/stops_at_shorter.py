class Solution:
    def mergeAlternately(self, word1: str, word2: str) -> str:
        out = []
        for i in range(min(len(word1), len(word2))):
            out.append(word1[i])
            out.append(word2[i])
        return "".join(out)
