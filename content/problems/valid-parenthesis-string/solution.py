class Solution:
    def checkValidString(self, s: str) -> bool:
        lo = hi = 0  # the fewest and the most '(' that can be open, over all choices for the '*'s
        for ch in s:
            if ch == "(":
                lo, hi = lo + 1, hi + 1
            elif ch == ")":
                lo, hi = lo - 1, hi - 1
            else:
                lo, hi = lo - 1, hi + 1  # '*' as ')' lowers the count, as '(' raises it
            if hi < 0:
                return False  # too many ')' even if every '*' so far is '('
            lo = max(lo, 0)  # a count below zero is an invalid choice; drop it
        return lo == 0  # some choice closes every '('
