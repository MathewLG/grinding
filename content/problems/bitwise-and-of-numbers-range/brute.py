class Solution:
    def rangeBitwiseAnd(self, left: int, right: int) -> int:
        result = left
        for x in range(left + 1, right + 1):  # AND every number in the range
            result &= x
        return result
