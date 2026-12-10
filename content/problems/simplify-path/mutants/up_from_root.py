class Solution:
    def simplifyPath(self, path: str) -> str:
        stack = []
        for part in path.split("/"):
            if part == "..":
                if stack:
                    stack.pop()
                else:
                    stack.append(part)
            elif part and part != ".":
                stack.append(part)
        return "/" + "/".join(stack)
