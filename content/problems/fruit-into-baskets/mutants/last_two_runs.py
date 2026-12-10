class Solution:
    def totalFruit(self, fruits: List[int]) -> int:
        best = 0
        cur = 0
        for r, f in enumerate(fruits):
            if r >= 2 and f != fruits[r - 1] and f != fruits[r - 2] and fruits[r - 1] != fruits[r - 2]:
                cur = 2
            else:
                cur += 1
            best = max(best, cur)
        return best
