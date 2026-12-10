class Solution:
    def mergeTriplets(self, triplets: list[list[int]], target: list[int]) -> bool:
        good = set()
        for t in triplets:  # bug: a triplet with any value above the target can never be merged in
            for k in range(3):
                if t[k] == target[k]:
                    good.add(k)
        return len(good) == 3
