class Solution:
    def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        def height(node):
            if not node:
                return 0
            return 1 + max(height(node.left), height(node.right))

        if not root:
            return 0
        through = height(root.left) + height(root.right)  # recomputed from scratch at every node
        return max(through, self.diameterOfBinaryTree(root.left), self.diameterOfBinaryTree(root.right))
