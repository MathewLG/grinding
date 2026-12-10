class Solution:
    def multiply(self, num1: str, num2: str) -> str:
        def add(a, b):  # schoolbook addition of two digit strings
            out, carry = [], 0
            i, j = len(a) - 1, len(b) - 1
            while i >= 0 or j >= 0 or carry:
                s = carry + (int(a[i]) if i >= 0 else 0) + (int(b[j]) if j >= 0 else 0)
                out.append(str(s % 10))
                carry = s // 10
                i, j = i - 1, j - 1
            return "".join(reversed(out)).lstrip("0") or "0"

        total = "0"
        for _ in range(int(num2)):  # add num1 to itself num2 times: O(value of num2 · n)
            total = add(total, num1)
        return total
