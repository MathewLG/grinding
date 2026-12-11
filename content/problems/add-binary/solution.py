class Solution:
    def addBinary(self, a: str, b: str) -> str:
        i, j = len(a) - 1, len(b) - 1  # start at the last digits: that's where addition starts
        carry = 0
        out = []
        while i >= 0 or j >= 0 or carry:
            total = carry
            if i >= 0:
                total += int(a[i])
                i -= 1
            if j >= 0:
                total += int(b[j])
                j -= 1
            out.append(str(total % 2))  # this column's digit
            carry = total // 2  # 2 or 3 carries one into the next column
        return "".join(reversed(out))  # digits were produced right to left
