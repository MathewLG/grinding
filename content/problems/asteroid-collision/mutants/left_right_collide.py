class Solution:
    def asteroidCollision(self, asteroids: List[int]) -> List[int]:
        stack = []
        for a in asteroids:
            alive = True
            while alive and stack and (stack[-1] > 0) != (a > 0):
                if abs(stack[-1]) < abs(a):
                    stack.pop()
                    continue
                if abs(stack[-1]) == abs(a):
                    stack.pop()
                alive = False
            if alive:
                stack.append(a)
        return stack
