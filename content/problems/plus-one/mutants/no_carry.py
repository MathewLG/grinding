class Solution:
    def plusOne(self, digits: list[int]) -> list[int]:
        digits[-1] += 1  # bug: a 9 becomes 10 instead of 0 with a carry
        return digits
