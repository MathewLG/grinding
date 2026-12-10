class Solution:
    def mergeTriplets(self, triplets: list[list[int]], target: list[int]) -> bool:
        good = set()  # positions k where some usable triplet already equals target[k]
        for t in triplets:
            if t[0] > target[0] or t[1] > target[1] or t[2] > target[2]:
                continue  # merging it would push a value past the target, and values never go down
            for k in range(3):
                if t[k] == target[k]:
                    good.add(k)
        return len(good) == 3
