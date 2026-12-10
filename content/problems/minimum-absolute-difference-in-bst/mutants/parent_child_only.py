class Solution:
    def getMinimumDifference(self, root: Optional[TreeNode]) -> int:
        best = float("inf")
        stack = [root]
        while stack:
            node = stack.pop()
            for child in (node.left, node.right):
                if child:
                    best = min(best, abs(node.val - child.val))
                    stack.append(child)
        return best
