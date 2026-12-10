class Solution:
    def decodeString(self, s: str) -> str:
        # repeatedly expand an innermost group "k[letters]"
        while "[" in s:
            close = s.index("]")
            open_ = s.rindex("[", 0, close)
            start = open_
            while start > 0 and s[start - 1].isdigit():
                start -= 1
            times = int(s[start:open_])
            s = s[:start] + s[open_ + 1:close] * times + s[close + 1:]
        return s
