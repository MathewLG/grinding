class Solution:
    def numRescueBoats(self, people: List[int], limit: int) -> int:
        order = sorted(people, reverse=True)
        used = [False] * len(order)
        boats = 0
        for i in range(len(order)):
            if used[i]:
                continue
            used[i] = True
            # give the heaviest left the heaviest partner that still fits
            for j in range(i + 1, len(order)):
                if not used[j] and order[i] + order[j] <= limit:
                    used[j] = True
                    break
            boats += 1
        return boats
