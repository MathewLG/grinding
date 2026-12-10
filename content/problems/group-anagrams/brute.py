class Solution:
    def groupAnagrams(self, strs: List[str]) -> List[List[str]]:
        used = [False] * len(strs)
        out = []
        for i in range(len(strs)):
            if used[i]:
                continue
            group = [strs[i]]
            used[i] = True
            for j in range(i + 1, len(strs)):
                if not used[j] and Counter(strs[i]) == Counter(strs[j]):
                    group.append(strs[j])
                    used[j] = True
            out.append(group)
        return out
