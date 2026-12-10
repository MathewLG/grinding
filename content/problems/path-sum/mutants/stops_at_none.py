class Solution:
    def hasPathSum(self, root: Optional[TreeNode], targetSum: int) -> bool:
        def go(node, rest):
            if not node:
                return rest == 0
            return go(node.left, rest - node.val) or go(node.right, rest - node.val)

        return root is not None and go(root, targetSum)
