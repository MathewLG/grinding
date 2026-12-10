class Solution:
    def isIsomorphic(self, s: str, t: str) -> bool:
        return sorted(s.count(c) for c in set(s)) == sorted(t.count(c) for c in set(t))
