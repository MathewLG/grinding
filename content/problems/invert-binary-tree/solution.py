class Solution:
    def invertTree(self, root: Optional[TreeNode]) -> Optional[TreeNode]:
        if not root:
            return None  # an empty tree is its own mirror
        root.left, root.right = root.right, root.left  # swap the two children
        self.invertTree(root.left)  # then mirror each subtree
        self.invertTree(root.right)
        return root
