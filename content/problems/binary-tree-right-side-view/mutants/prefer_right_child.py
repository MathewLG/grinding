class Solution:
    def rightSideView(self, root: Optional[TreeNode]) -> List[int]:
        view = []
        node = root
        while node:
            view.append(node.val)
            node = node.right or node.left
        return view
