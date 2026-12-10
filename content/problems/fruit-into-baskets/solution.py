class Solution:
    def totalFruit(self, fruits: List[int]) -> int:
        count = {}
        l = 0
        best = 0
        for r, f in enumerate(fruits):
            count[f] = count.get(f, 0) + 1
            while len(count) > 2:
                g = fruits[l]
                count[g] -= 1
                if count[g] == 0:
                    del count[g]  # that type left the window
                l += 1
            best = max(best, r - l + 1)
        return best
