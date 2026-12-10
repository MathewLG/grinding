class Solution:
    def goodNodes(self, root: TreeNode) -> int:
        def dfs(node, parent):
            if not node:
                return 0
            good = 1 if node.val >= parent else 0
            return good + dfs(node.left, node.val) + dfs(node.right, node.val)

        return dfs(root, root.val)
