class Solution:
    def carFleet(self, target: int, position: List[int], speed: List[int]) -> int:
        cars = sorted(zip(position, speed), reverse=True)
        fleets = 0
        prev = None
        for pos, spd in cars:
            time = (target - pos) / spd
            if prev is None or time > prev:
                fleets += 1
            prev = time
        return fleets
