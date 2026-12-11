class Solution:
    def tribonacci(self, n: int) -> int:
        if n < 3:
            return [0, 1, 1][n]  # the three starting values
        a, b, c = 0, 1, 1  # T(i - 2), T(i - 1), T(i) for i = 2
        for _ in range(n - 2):
            a, b, c = b, c, a + b + c  # slide the window of the last three values one step
        return c
