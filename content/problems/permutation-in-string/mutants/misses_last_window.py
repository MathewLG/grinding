class Solution:
    def checkInclusion(self, s1: str, s2: str) -> bool:
        k = len(s1)
        need = Counter(s1)
        window = Counter(s2[:k])
        for r in range(k, len(s2)):
            if window == need:
                return True
            window[s2[r]] += 1
            window[s2[r - k]] -= 1
        return False
