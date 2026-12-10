class Solution:
    def getMinimumDifference(self, root: Optional[TreeNode]) -> int:
        best = float("inf")
        prev = 0

        def inorder(node):
            nonlocal best, prev
            if not node:
                return
            inorder(node.left)
            best = min(best, abs(node.val - prev))
            prev = node.val
            inorder(node.right)

        inorder(root)
        return best
