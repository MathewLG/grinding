class Solution:
    def sumNumbers(self, root: Optional[TreeNode]) -> int:
        def walk(node, num):
            if not node:
                return 0
            num = num + node.val
            if not node.left and not node.right:
                return num  # a leaf finishes one number
            return walk(node.left, num) + walk(node.right, num)

        return walk(root, 0)
