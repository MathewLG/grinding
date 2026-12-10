class Solution:
    def calculate(self, s: str) -> int:
        stack = []
        result = 0
        sign = 1
        num = 0
        for ch in s:
            if ch.isdigit():
                num = num * 10 + int(ch)
            elif ch in "+-":
                result += sign * num
                num = 0
                sign = 1 if ch == "+" else -1
            elif ch == "(":
                stack.append((result, sign))  # park the outer sum and the sign before "("
                result, sign = 0, 1
            elif ch == ")":
                result += sign * num
                num = 0
                outer, before = stack.pop()
                result = outer + before * result  # the group counts as one signed term
        return result + sign * num
