class Solution:
    def mergeTriplets(self, triplets: list[list[int]], target: list[int]) -> bool:
        n = len(triplets)
        for mask in range(1, 1 << n):  # every non-empty subset: O(2ⁿ · n)
            best = [0, 0, 0]
            for i in range(n):
                if mask >> i & 1:
                    t = triplets[i]
                    best = [max(best[0], t[0]), max(best[1], t[1]), max(best[2], t[2])]
            if best == target:
                return True
        return False
