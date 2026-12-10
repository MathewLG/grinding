class Solution:
    def removeKdigits(self, num: str, k: int) -> str:
        stack = []
        for d in num:
            while k and stack and stack[-1] > d:
                stack.pop()  # a smaller digit can move left
                k -= 1
            stack.append(d)
        if k:
            stack = stack[:-k]  # still removals left: cut the largest tail
        return "".join(stack).lstrip("0") or "0"
