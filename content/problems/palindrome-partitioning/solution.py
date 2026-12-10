class Solution:
    def partition(self, s: str) -> list[list[str]]:
        out = []
        path = []

        def backtrack(start):  # split s[start:] into palindromes, appending the pieces to path
            if start == len(s):
                out.append(path[:])  # the whole string is split
                return
            for end in range(start + 1, len(s) + 1):
                piece = s[start:end]
                if piece == piece[::-1]:  # only cut off pieces that are palindromes
                    path.append(piece)
                    backtrack(end)  # split what's left after this piece
                    path.pop()

        backtrack(0)
        return out
