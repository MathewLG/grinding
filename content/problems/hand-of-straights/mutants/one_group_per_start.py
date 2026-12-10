from collections import Counter


class Solution:
    def isNStraightHand(self, hand: list[int], groupSize: int) -> bool:
        if len(hand) % groupSize:
            return False
        count = Counter(hand)
        for x in sorted(count):
            if count[x]:
                for y in range(x, x + groupSize):  # bug: every copy of x must start its own group
                    if count[y] < 1:
                        return False
                    count[y] -= 1
        return True
