class Solution:
    def longestCommonPrefix(self, strs: List[str]) -> str:
        best = ""
        for k in range(len(strs[0]) + 1):
            prefix = strs[0][:k]
            if all(s.startswith(prefix) for s in strs):
                best = prefix
        return best
