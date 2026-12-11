class Solution:
    def addBinary(self, a: str, b: str) -> str:
        out = []
        carry = 0
        for k in range(max(len(a), len(b)) - 1, -1, -1):  # lines the strings up on the left
            total = carry
            if k < len(a):
                total += int(a[k])
            if k < len(b):
                total += int(b[k])
            out.append(str(total % 2))
            carry = total // 2
        if carry:
            out.append("1")
        return "".join(reversed(out))
