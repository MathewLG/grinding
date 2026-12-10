class Solution:
    def decodeString(self, s: str) -> str:
        stack = []
        cur = ""
        k = 0
        for ch in s:
            if ch.isdigit():
                k = k * 10 + int(ch)  # counts can have several digits
            elif ch == "[":
                stack.append((cur, k))  # save what came before this group
                cur, k = "", 0
            elif ch == "]":
                prev, times = stack.pop()
                cur = (prev + cur) * times
            else:
                cur += ch
        return cur
