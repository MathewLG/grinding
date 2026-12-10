class Solution:
    def isSameTree(self, p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:
        if not p and not q:
            return True  # both empty: nothing can differ
        if not p or not q or p.val != q.val:
            return False  # one side is missing, or the values differ
        return self.isSameTree(p.left, q.left) and self.isSameTree(p.right, q.right)
