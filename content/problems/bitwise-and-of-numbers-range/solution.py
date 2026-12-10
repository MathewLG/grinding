class Solution:
    def rangeBitwiseAnd(self, left: int, right: int) -> int:
        shift = 0
        while left != right:  # a bit below the common prefix flips somewhere in the range, so it ANDs to 0
            left >>= 1
            right >>= 1
            shift += 1
        return left << shift  # the common prefix, with zeros below it
