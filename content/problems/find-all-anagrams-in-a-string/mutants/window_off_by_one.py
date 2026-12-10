class Solution:
    def findAnagrams(self, s: str, p: str) -> List[int]:
        m = len(p)
        need = [0] * 26
        have = [0] * 26
        for ch in p:
            need[ord(ch) - 97] += 1
        out = []
        for r, ch in enumerate(s):
            have[ord(ch) - 97] += 1
            if r > m:
                have[ord(s[r - m - 1]) - 97] -= 1  # the letter that left the window
            if have == need:
                out.append(r - m + 1)
        return out
