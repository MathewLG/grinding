class Solution:
    def isNStraightHand(self, hand: list[int], groupSize: int) -> bool:
        cards = list(hand)
        while cards:
            low = 0
            for i in range(len(cards)):  # scan for the smallest card: O(n) per group
                if cards[i] < cards[low]:
                    low = i
            start = cards.pop(low)
            for y in range(start + 1, start + groupSize):
                for i in range(len(cards)):  # scan for the next card of the run: O(n²) overall
                    if cards[i] == y:
                        cards.pop(i)
                        break
                else:
                    return False
        return True
