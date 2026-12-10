class Solution:
    def hasPathSum(self, root: Optional[TreeNode], targetSum: int) -> bool:
        if not root:
            return False  # no path at all
        rest = targetSum - root.val
        if rest == 0:
            return True
        return self.hasPathSum(root.left, rest) or self.hasPathSum(root.right, rest)
