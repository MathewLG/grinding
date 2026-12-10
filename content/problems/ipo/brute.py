class Solution:
    def findMaximizedCapital(self, k: int, w: int, profits: List[int], capital: List[int]) -> int:
        done = [False] * len(profits)
        for _ in range(k):
            best = -1
            for j in range(len(profits)):
                if not done[j] and capital[j] <= w and (best == -1 or profits[j] > profits[best]):
                    best = j
            if best == -1:
                break
            done[best] = True
            w += profits[best]
        return w
