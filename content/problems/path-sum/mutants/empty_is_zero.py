class Solution:
    def hasPathSum(self, root: Optional[TreeNode], targetSum: int) -> bool:
        if not root:
            return targetSum == 0
        rest = targetSum - root.val
        if not root.left and not root.right:
            return rest == 0  # a leaf: the path ends here
        return self.hasPathSum(root.left, rest) or self.hasPathSum(root.right, rest)
