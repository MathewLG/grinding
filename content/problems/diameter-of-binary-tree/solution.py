class Solution:
    def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        best = 0

        def height(node):
            nonlocal best
            if not node:
                return 0  # an empty tree has height 0
            left = height(node.left)
            right = height(node.right)
            best = max(best, left + right)  # the longest path that bends at node
            return 1 + max(left, right)  # the parent can extend only one side

        height(root)
        return best
