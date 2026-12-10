class Solution:
    def levelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:
        levels = []
        stack = [root] if root else []
        while stack:
            level = []
            for _ in range(len(stack)):
                node = stack.pop()
                level.append(node.val)
                if node.left:
                    stack.append(node.left)
                if node.right:
                    stack.append(node.right)
            levels.append(level)
        return levels
