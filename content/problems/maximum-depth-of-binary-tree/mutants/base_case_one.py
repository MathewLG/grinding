class Solution:
    def maxDepth(self, root: Optional[TreeNode]) -> int:
        if not root:
            return 1
        left = self.maxDepth(root.left)
        right = self.maxDepth(root.right)
        return 1 + max(left, right)
