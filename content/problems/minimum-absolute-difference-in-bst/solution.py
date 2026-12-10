class Solution:
    def getMinimumDifference(self, root: Optional[TreeNode]) -> int:
        best = float("inf")
        prev = None  # the previous value in sorted (in-order) order

        def inorder(node):
            nonlocal best, prev
            if not node:
                return
            inorder(node.left)
            if prev is not None:
                best = min(best, node.val - prev)  # neighbours in sorted order
            prev = node.val
            inorder(node.right)

        inorder(root)
        return best
