class Solution:
    def mergeTriplets(self, triplets: list[list[int]], target: list[int]) -> bool:
        return target in triplets  # bug: several triplets can be merged to build the target together
