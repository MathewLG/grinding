class Solution:
    def sumNumbers(self, root: Optional[TreeNode]) -> int:
        def walk(node, num):
            if not node:
                return num
            num = num * 10 + node.val
            return walk(node.left, num) + walk(node.right, num)

        return walk(root, 0) // 2
