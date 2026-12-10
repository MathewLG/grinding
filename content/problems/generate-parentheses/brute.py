class Solution:
    def generateParenthesis(self, n: int) -> List[str]:
        def valid(s: str) -> bool:
            depth = 0
            for ch in s:
                depth += 1 if ch == "(" else -1
                if depth < 0:
                    return False
            return depth == 0

        out = []
        for bits in itertools.product("()", repeat=2 * n):
            s = "".join(bits)
            if valid(s):
                out.append(s)
        return out
