class Solution:
    def getMinimumDifference(self, root: Optional[TreeNode]) -> int:
        vals, stack = [], [root]
        while stack:
            node = stack.pop()
            if node:
                vals.append(node.val)
                stack += [node.left, node.right]
        best = float("inf")
        for i in range(len(vals)):
            for j in range(i + 1, len(vals)):
                best = min(best, abs(vals[i] - vals[j]))
        return best
