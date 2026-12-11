class Solution:
    def convertToTitle(self, columnNumber: int) -> str:
        letters = []
        n = columnNumber
        while n > 0:
            letters.append(chr(ord("A") + n % 26 - 1))  # the last letter
            n //= 26
        return "".join(reversed(letters))  # letters came out last to first
