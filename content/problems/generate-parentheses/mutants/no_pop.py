class Solution:
    def generateParenthesis(self, n: int) -> List[str]:
        out = []
        path = []

        def build(opened: int, closed: int) -> None:
            if len(path) == 2 * n:
                out.append("".join(path))
                return
            if opened < n:
                path.append("(")
                build(opened + 1, closed)
            if closed < opened:
                path.append(")")
                build(opened, closed + 1)

        build(0, 0)
        return out
