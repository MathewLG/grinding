class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        seen = set()
        l = 0
        best = 0
        for r, ch in enumerate(s):
            if ch in seen:
                seen.discard(s[l])
                l += 1
            seen.add(ch)
            best = max(best, r - l + 1)
        return best
