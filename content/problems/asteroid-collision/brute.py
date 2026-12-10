class Solution:
    def asteroidCollision(self, asteroids: List[int]) -> List[int]:
        rows = list(asteroids)
        while True:
            for i in range(len(rows) - 1):
                if rows[i] > 0 and rows[i + 1] < 0:
                    x, y = rows[i], -rows[i + 1]
                    if x > y:
                        rows = rows[:i + 1] + rows[i + 2:]
                    elif x < y:
                        rows = rows[:i] + rows[i + 1:]
                    else:
                        rows = rows[:i] + rows[i + 2:]
                    break
            else:
                return rows
