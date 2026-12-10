class Solution:
    def lastStoneWeight(self, stones: list[int]) -> int:
        stones = list(stones)
        while len(stones) > 1:
            stones.sort()  # re-sort every round to find the two heaviest
            y, x = stones.pop(), stones.pop()
            if y > x:
                stones.append(y - x)
        return stones[0] if stones else 0
