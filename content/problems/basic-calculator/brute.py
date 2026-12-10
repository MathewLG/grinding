class Solution:
    def calculate(self, s: str) -> int:
        tokens = []
        i = 0
        while i < len(s):
            ch = s[i]
            if ch.isdigit():
                j = i
                while j < len(s) and s[j].isdigit():
                    j += 1
                tokens.append(int(s[i:j]))
                i = j
                continue
            if ch != " ":
                tokens.append(ch)
            i += 1

        def flat(ts):
            res, sign = 0, 1
            for t in ts:
                if t == "+":
                    sign = 1
                elif t == "-":
                    sign = -1
                else:
                    res += sign * t
                    sign = 1
            return res

        # evaluate the innermost parentheses first, rescanning every time
        while True:
            open_at = -1
            for k, t in enumerate(tokens):
                if t == "(":
                    open_at = k
                elif t == ")":
                    tokens = tokens[:open_at] + [flat(tokens[open_at + 1:k])] + tokens[k + 1:]
                    break
            else:
                return flat(tokens)
