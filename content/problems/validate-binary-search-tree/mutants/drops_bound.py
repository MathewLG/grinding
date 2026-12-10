class Solution:
    def isValidBST(self, root: Optional[TreeNode]) -> bool:
        def valid(node, low, high):
            if not node:
                return True
            if not (low < node.val < high):
                return False
            return valid(node.left, float("-inf"), node.val) and valid(node.right, node.val, float("inf"))

        return valid(root, float("-inf"), float("inf"))
