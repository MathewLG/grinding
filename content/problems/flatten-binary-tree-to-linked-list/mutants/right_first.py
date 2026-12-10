class Solution:
    def flatten(self, root: Optional[TreeNode]) -> None:
        order = []

        def visit(node):
            if node:
                order.append(node)
                visit(node.right)
                visit(node.left)

        visit(root)
        for a, b in zip(order, order[1:]):
            a.left = None
            a.right = b
        if order:
            order[-1].left = order[-1].right = None
