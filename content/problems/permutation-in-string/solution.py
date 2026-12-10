class Solution:
    def checkInclusion(self, s1: str, s2: str) -> bool:
        k = len(s1)
        need = Counter(s1)
        window = Counter(s2[:k])  # letter counts of the first window
        if window == need:
            return True
        for r in range(k, len(s2)):
            window[s2[r]] += 1  # letter entering on the right
            window[s2[r - k]] -= 1  # letter leaving on the left
            if window == need:
                return True
        return False
