class Solution:
    def characterReplacement(self, s: str, k: int) -> int:
        count = {}  # letter -> how many times it appears in the window
        l = 0
        best = 0
        for r, ch in enumerate(s):
            count[ch] = count.get(ch, 0) + 1
            while (r - l + 1) - max(count.values()) > k:
                count[s[l]] -= 1  # too many letters to replace: shrink
                l += 1
            best = max(best, r - l + 1)
        return best
