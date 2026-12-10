from collections import Counter


class Solution:
    def isNStraightHand(self, hand: list[int], groupSize: int) -> bool:
        if len(hand) % groupSize:
            return False
        count = Counter(hand)
        for x in count:  # bug: in arbitrary order, x may be the middle of a run, not its start
            k = count[x]
            if k:
                for y in range(x, x + groupSize):
                    if count[y] < k:
                        return False
                    count[y] -= k
        return True
