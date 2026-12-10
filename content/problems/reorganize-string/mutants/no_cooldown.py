class Solution:
    def reorganizeString(self, s: str) -> str:
        count = collections.Counter(s)
        if max(count.values()) > (len(s) + 1) // 2:
            return ""
        out = []
        for ch, c in count.most_common():
            out.extend(ch * c)
        return "".join(out)
