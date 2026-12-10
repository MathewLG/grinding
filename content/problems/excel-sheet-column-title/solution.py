class Solution:
    def convertToTitle(self, columnNumber: int) -> str:
        letters = []
        n = columnNumber
        while n > 0:
            n -= 1  # shift to 0..25 per digit: A..Z have no zero digit
            letters.append(chr(ord("A") + n % 26))  # the last letter
            n //= 26
        return "".join(reversed(letters))  # letters came out last to first
