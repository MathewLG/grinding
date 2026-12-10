class Solution:
    def plusOne(self, digits: list[int]) -> list[int]:
        for i in range(len(digits) - 1, -1, -1):  # from the last digit, like adding by hand
            if digits[i] < 9:
                digits[i] += 1  # no carry out of this digit: done
                return digits
            digits[i] = 0  # 9 + 1 = 10: write 0 and carry 1 to the left
        return [1] + digits  # every digit was 9: the carry makes a new leading 1
