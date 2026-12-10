class Solution:
    def isSymmetric(self, root: Optional[TreeNode]) -> bool:
        def mirror(a, b):
            if not a or not b:
                return True
            if a.val != b.val:
                return False  # shape or value breaks the mirror
            return mirror(a.left, b.right) and mirror(a.right, b.left)  # outer pair, inner pair

        return not root or mirror(root.left, root.right)
