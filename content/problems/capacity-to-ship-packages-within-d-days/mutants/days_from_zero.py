class Solution:
    def shipWithinDays(self, weights: List[int], days: int) -> int:
        def days_needed(cap):
            used, load = 0, 0
            for w in weights:
                if load + w > cap:
                    used += 1  # this package starts a new day
                    load = 0
                load += w
            return used

        l, r = max(weights), sum(weights)  # the heaviest package must fit; one day fits everything
        while l < r:
            mid = (l + r) // 2
            if days_needed(mid) <= days:
                r = mid  # mid is enough; try smaller
            else:
                l = mid + 1
        return l
