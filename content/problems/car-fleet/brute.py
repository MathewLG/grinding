class Solution:
    def carFleet(self, target: int, position: List[int], speed: List[int]) -> int:
        n = len(position)
        times = [(target - position[i]) / speed[i] for i in range(n)]
        fleets = 0
        for i in range(n):
            blocked = False
            for j in range(n):
                if position[j] > position[i] and times[j] >= times[i]:
                    blocked = True  # some car ahead arrives no earlier: i catches up and joins it
                    break
            if not blocked:
                fleets += 1
        return fleets
