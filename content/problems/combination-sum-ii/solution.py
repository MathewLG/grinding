class Solution:
    def combinationSum2(self, candidates: list[int], target: int) -> list[list[int]]:
        candidates = sorted(candidates)  # equal values become neighbours
        out = []
        path = []

        def backtrack(start, remaining):  # extend path using candidates[start:], each index at most once
            if remaining == 0:
                out.append(path[:])
                return
            for j in range(start, len(candidates)):
                c = candidates[j]
                if j > start and c == candidates[j - 1]:
                    continue  # this value was already tried in this position: same combinations again
                if c > remaining:
                    break  # sorted: every later candidate is too big as well
                path.append(c)
                backtrack(j + 1, remaining - c)  # j + 1: each candidate is used at most once
                path.pop()

        backtrack(0, target)
        return out
