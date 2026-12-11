class Solution:
    def lastStoneWeightII(self, stones: list[int]) -> int:
        total = sum(stones)
        half = total // 2
        reachable = [True] + [False] * half  # reachable[s]: some group of stones weighs exactly s
        for w in stones:
            for s in range(half, w - 1, -1):  # downward, so each stone joins a group at most once
                if reachable[s - w]:
                    reachable[s] = True
        best = max(s for s in range(half + 1) if reachable[s])  # the lighter group, as close to half as possible
        return total - 2 * best  # (total - best) - best: what's left after the two groups cancel
