class Solution:
    def goodNodes(self, root: TreeNode) -> int:
        self.best = root.val

        def dfs(node):
            if not node:
                return 0
            good = 1 if node.val >= self.best else 0
            self.best = max(self.best, node.val)
            return good + dfs(node.left) + dfs(node.right)

        return dfs(root)
