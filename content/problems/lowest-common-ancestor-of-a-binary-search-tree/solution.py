class Solution:
    def lowestCommonAncestor(self, root: TreeNode, p: TreeNode, q: TreeNode) -> TreeNode:
        node = root
        while node:
            if p.val < node.val and q.val < node.val:
                node = node.left  # both are smaller: they split somewhere on the left
            elif p.val > node.val and q.val > node.val:
                node = node.right  # both are larger: they split somewhere on the right
            else:
                return node  # they split here, or one of them is this node
