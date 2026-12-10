class Solution:
    def insert(self, intervals: list[list[int]], newInterval: list[int]) -> list[list[int]]:
        items = [list(x) for x in intervals] + [list(newInterval)]
        changed = True
        while changed:  # merge any overlapping pair until none is left: O(n²) pair checks per pass
            changed = False
            for a in range(len(items)):
                for b in range(a + 1, len(items)):
                    if items[a][0] <= items[b][1] and items[b][0] <= items[a][1]:
                        items[a] = [min(items[a][0], items[b][0]), max(items[a][1], items[b][1])]
                        items.pop(b)
                        changed = True
                        break
                if changed:
                    break
        return sorted(items)
