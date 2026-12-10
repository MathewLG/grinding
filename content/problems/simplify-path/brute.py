class Solution:
    def simplifyPath(self, path: str) -> str:
        parts = [p for p in path.split("/") if p and p != "."]
        changed = True
        while changed:
            changed = False
            for i, p in enumerate(parts):
                if p == "..":
                    parts = parts[:max(0, i - 1)] + parts[i + 1:]
                    changed = True
                    break
        return "/" + "/".join(parts)
