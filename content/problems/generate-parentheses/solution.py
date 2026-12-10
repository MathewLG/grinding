class Solution:
    def generateParenthesis(self, n: int) -> List[str]:
        out = []
        path = []  # the string being built, used as a stack of characters

        def build(opened: int, closed: int) -> None:
            if len(path) == 2 * n:
                out.append("".join(path))
                return
            if opened < n:  # we may still open a new pair
                path.append("(")
                build(opened + 1, closed)
                path.pop()
            if closed < opened:  # a ")" needs an unmatched "(" before it
                path.append(")")
                build(opened, closed + 1)
                path.pop()

        build(0, 0)
        return out
