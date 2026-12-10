class Solution:
    def maxPathSum(self, root: Optional[TreeNode]) -> int:
        best = root.val

        def gain(node):  # the best sum of a path that starts at node and goes down
            nonlocal best
            if not node:
                return 0
            left = max(gain(node.left), 0)  # a negative side is better left out
            right = max(gain(node.right), 0)
            best = max(best, node.val + left + right)  # the best path that bends at node
            return node.val + max(left, right)  # a parent can use only one side

        gain(root)
        return best
