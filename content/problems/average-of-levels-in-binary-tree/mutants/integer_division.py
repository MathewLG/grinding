class Solution:
    def averageOfLevels(self, root: Optional[TreeNode]) -> List[float]:
        out = []
        level = [root] if root else []
        while level:
            out.append(sum(node.val for node in level) // len(level))
            nxt = []
            for node in level:
                if node.left:
                    nxt.append(node.left)
                if node.right:
                    nxt.append(node.right)
            level = nxt  # the next level, left to right
        return out
