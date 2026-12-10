class Solution:
    def shipWithinDays(self, weights: List[int], days: int) -> int:
        def days_needed(cap):
            used, load = 1, 0
            for w in weights:
                if load + w > cap:
                    used += 1  # this package starts a new day
                    load = 0
                load += w
            return used

        l, r = 1, sum(weights)
        while l < r:
            mid = (l + r) // 2
            if days_needed(mid) <= days:
                r = mid  # mid is enough; try smaller
            else:
                l = mid + 1
        return l
