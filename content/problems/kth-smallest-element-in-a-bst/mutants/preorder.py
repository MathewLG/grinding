class Solution:
    def kthSmallest(self, root: Optional[TreeNode], k: int) -> int:
        order = []

        def walk(node):
            if node:
                order.append(node.val)
                walk(node.left)
                walk(node.right)
        walk(root)
        return order[k - 1]
