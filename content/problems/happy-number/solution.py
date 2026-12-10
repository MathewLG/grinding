class Solution:
    def isHappy(self, n: int) -> bool:
        def step(x):  # sum of the squares of x's digits
            total = 0
            while x:
                x, d = divmod(x, 10)
                total += d * d
            return total

        slow, fast = n, step(n)
        while fast != 1 and slow != fast:  # fast moves two steps per round; inside a loop it catches slow
            slow = step(slow)
            fast = step(step(fast))
        return fast == 1
