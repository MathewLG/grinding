class Solution:
    def mergeAlternately(self, word1: str, word2: str) -> str:
        a, b = list(word1), list(word2)
        out = ""
        turn = 0
        while a or b:
            if turn == 0 and a:
                out = out + a.pop(0)
            elif turn == 1 and b:
                out = out + b.pop(0)
            turn = 1 - turn
        return out
