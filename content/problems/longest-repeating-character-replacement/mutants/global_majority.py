class Solution:
    def characterReplacement(self, s: str, k: int) -> int:
        target = max(set(s), key=s.count)
        l = 0
        others = 0
        best = 0
        for r, ch in enumerate(s):
            others += ch != target
            while others > k:
                others -= s[l] != target
                l += 1
            best = max(best, r - l + 1)
        return best
