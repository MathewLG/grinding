class Solution:
    def intToRoman(self, num: int) -> str:
        symbols = [(1000, "M"), (500, "D"), (100, "C"),
                   (50, "L"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]  # largest first
        out = []
        for value, sym in symbols:
            while num >= value:  # take the largest symbol that still fits, as often as it fits
                out.append(sym)
                num -= value
        return "".join(out)
