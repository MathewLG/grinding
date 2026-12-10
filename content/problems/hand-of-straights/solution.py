from collections import Counter


class Solution:
    def isNStraightHand(self, hand: list[int], groupSize: int) -> bool:
        if len(hand) % groupSize:
            return False  # the cards can't split into groups of equal size
        count = Counter(hand)
        for x in sorted(count):  # the smallest card left can only be the start of a group
            k = count[x]
            if k:
                for y in range(x, x + groupSize):  # k groups start at x; each needs x .. x + groupSize - 1
                    if count[y] < k:
                        return False
                    count[y] -= k
        return True
