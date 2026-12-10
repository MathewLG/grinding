class Solution:
    def isBalanced(self, root: Optional[TreeNode]) -> bool:
        def height(node):
            if not node:
                return 0  # an empty tree is balanced, with height 0
            left = height(node.left)
            right = height(node.right)
            if left < 0 or right < 0 or abs(left - right) > 1:
                return -1  # unbalanced here or below: pass the alarm up
            return 1 + max(left, right)

        return height(root) >= 0
