class Solution:
    def plusOne(self, digits: list[int]) -> list[int]:
        value = 0
        for d in digits:  # build the whole number; each step works on an ever bigger integer: O(n²)
            value = value * 10 + d
        value += 1
        out = []
        while value:  # and take it apart again, one division per digit: O(n²)
            value, d = divmod(value, 10)
            out.append(d)
        return out[::-1]
