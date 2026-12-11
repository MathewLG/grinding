class Solution:
    def singleNumber(self, nums: list[int]) -> int:
        ones = twos = 0  # bits seen once (mod 3) and bits seen twice (mod 3)
        for x in nums:
            ones = (ones ^ x) & ~twos  # a bit enters "once" unless it was already at "twice"
            twos = (twos ^ x) & ~ones  # it moves to "twice" only if it just left "once"
        return twos  # bits of the triple numbers cycled back to zero; the single number's stay in ones
