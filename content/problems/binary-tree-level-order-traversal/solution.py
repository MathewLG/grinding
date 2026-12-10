class Solution:
    def levelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:
        levels = []
        queue = deque([root] if root else [])
        while queue:
            level = []
            for _ in range(len(queue)):  # exactly the nodes of the current level
                node = queue.popleft()
                level.append(node.val)
                if node.left:
                    queue.append(node.left)  # children wait behind the rest of this level
                if node.right:
                    queue.append(node.right)
            levels.append(level)
        return levels
