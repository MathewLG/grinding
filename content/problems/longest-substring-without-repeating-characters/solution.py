class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        last = {}  # char -> index where we last saw it
        l = 0
        best = 0
        for r, ch in enumerate(s):
            if ch in last and last[ch] >= l:
                l = last[ch] + 1  # jump past the earlier copy
            last[ch] = r
            best = max(best, r - l + 1)
        return best
