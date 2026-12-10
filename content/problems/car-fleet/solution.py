class Solution:
    def carFleet(self, target: int, position: List[int], speed: List[int]) -> int:
        cars = sorted(zip(position, speed), reverse=True)  # closest to the target first
        stack = []  # arrival time of each fleet, from the front fleet to the back
        for pos, spd in cars:
            time = (target - pos) / spd  # arrival time if nothing blocked this car
            if not stack or time > stack[-1]:
                stack.append(time)  # can't catch the fleet ahead: it leads a new fleet
        return len(stack)
