from itertools import product


class Solution:
    def checkValidString(self, s: str) -> bool:
        stars = [i for i, ch in enumerate(s) if ch == "*"]
        for choice in product(["(", ")", ""], repeat=len(stars)):
            chars = list(s)  # try every replacement of the stars: O(3^k · n)
            for i, c in zip(stars, choice):
                chars[i] = c
            open_ = 0
            for c in chars:
                open_ += 1 if c == "(" else -1 if c == ")" else 0
                if open_ < 0:
                    break
            else:
                if open_ == 0:
                    return True
        return False
