class Solution:
    def minWindow(self, s: str, t: str) -> str:
        need = Counter(t)  # how many more of each letter the window needs (negative = spare)
        missing = len(t)  # letters of t not yet covered by the window
        l = 0
        start, size = 0, float("inf")
        for r, ch in enumerate(s):
            if need[ch] > 0:
                missing -= 1
            need[ch] -= 1
            while missing == 0:  # the window covers t: try to shrink it
                if r - l + 1 < size:
                    start, size = l, r - l + 1
                need[s[l]] += 1
                if need[s[l]] > 0:
                    missing += 1  # we just gave up a letter t needs
                l += 1
        return "" if size == float("inf") else s[start:start + size]
