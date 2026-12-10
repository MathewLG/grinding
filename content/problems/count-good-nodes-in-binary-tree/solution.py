class Solution:
    def goodNodes(self, root: TreeNode) -> int:
        def dfs(node, best):
            if not node:
                return 0
            good = 1 if node.val >= best else 0  # nothing on the path above is larger
            best = max(best, node.val)  # what the children must beat
            return good + dfs(node.left, best) + dfs(node.right, best)

        return dfs(root, root.val)
