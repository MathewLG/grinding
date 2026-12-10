class Solution:
    def isIsomorphic(self, s: str, t: str) -> bool:
        s_to_t = {}
        for a, b in zip(s, t):
            if s_to_t.get(a, b) != b:
                return False
            s_to_t[a] = b
        return True
