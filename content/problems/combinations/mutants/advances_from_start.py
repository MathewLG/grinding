class Solution:
    def combine(self, n: int, k: int) -> list[list[int]]:
        out = []
        path = []

        def backtrack(start):  # path is increasing; its next number is at least start
            if len(path) == k:
                out.append(path[:])  # k numbers chosen: one combination
                return
            need = k - len(path)  # numbers still to choose, x included
            for x in range(start, n - need + 2):  # x ≤ n - need + 1 leaves room for the rest
                path.append(x)
                backtrack(start + 1)  # later numbers are bigger than x: no repeats, no reorders
                path.pop()  # undo, then try the next x

        backtrack(1)
        return out
