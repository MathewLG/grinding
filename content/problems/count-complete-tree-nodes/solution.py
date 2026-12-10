class Solution:
    def countNodes(self, root: Optional[TreeNode]) -> int:
        def height(node, go_left):
            h = 0
            while node:
                h += 1
                node = node.left if go_left else node.right
            return h

        if not root:
            return 0
        hl, hr = height(root, True), height(root, False)
        if hl == hr:
            return (1 << hl) - 1  # a perfect tree: 2^h - 1 nodes, no need to look inside
        return 1 + self.countNodes(root.left) + self.countNodes(root.right)
