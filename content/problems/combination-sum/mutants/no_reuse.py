class Solution:
    def combinationSum(self, candidates: list[int], target: int) -> list[list[int]]:
        candidates = sorted(candidates)
        out = []
        path = []

        def backtrack(start, remaining):  # extend path using candidates[start:] only
            if remaining == 0:
                out.append(path[:])  # path sums exactly to target
                return
            for j in range(start, len(candidates)):
                c = candidates[j]
                if c > remaining:
                    break  # sorted: every later candidate is too big as well
                path.append(c)
                backtrack(j + 1, remaining - c)
                path.pop()

        backtrack(0, target)
        return out
