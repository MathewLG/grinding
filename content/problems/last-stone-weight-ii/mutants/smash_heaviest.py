class Solution:
    def lastStoneWeightII(self, stones: list[int]) -> int:
        stones = sorted(stones)
        while len(stones) > 1:
            y, x = stones.pop(), stones.pop()  # always smash the two heaviest
            if y != x:
                stones.append(y - x)
                stones.sort()
        return stones[0] if stones else 0
