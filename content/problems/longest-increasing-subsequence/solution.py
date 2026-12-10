from bisect import bisect_left


class Solution:
    def lengthOfLIS(self, nums: list[int]) -> int:
        tails = []  # tails[k]: smallest last value of any increasing subsequence of length k + 1 seen so far
        for x in nums:
            k = bisect_left(tails, x)  # first tail >= x: x can end a subsequence of length k + 1
            if k == len(tails):
                tails.append(x)  # x is bigger than every tail: the longest subsequence grows by one
            else:
                tails[k] = x  # same length, smaller ending: leaves more room for later numbers
        return len(tails)
