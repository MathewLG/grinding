class Solution:
    def decodeString(self, s: str) -> str:
        stack = []
        cur = ""
        k = 0
        for ch in s:
            if ch.isdigit():
                k = int(ch)
            elif ch == "[":
                stack.append((cur, k))  # save what came before this group
                cur, k = "", 0
            elif ch == "]":
                prev, times = stack.pop()
                cur = prev + cur * times
            else:
                cur += ch
        return cur
