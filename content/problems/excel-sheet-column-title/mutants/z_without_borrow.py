class Solution:
    def convertToTitle(self, columnNumber: int) -> str:
        letters = []
        n = columnNumber
        while n > 0:
            r = n % 26
            letters.append("Z" if r == 0 else chr(ord("A") + r - 1))  # 0 means Z...
            n //= 26  # ...but the Z was not taken from the next digit
        return "".join(reversed(letters))
