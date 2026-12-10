class Solution:
    def intToRoman(self, num: int) -> str:
        symbols = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
                   (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]  # largest first
        out = []
        for value, sym in symbols:
            while num >= value:  # take the largest symbol that still fits, as often as it fits
                out.append(sym)
                num -= value
        return "".join(out)
