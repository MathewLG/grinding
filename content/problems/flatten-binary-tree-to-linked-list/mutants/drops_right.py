class Solution:
    def flatten(self, root: Optional[TreeNode]) -> None:
        cur = root
        while cur:
            if cur.left:
                last = cur.left
                while last.right:
                    last = last.right  # the last node of the left subtree in pre-order
                cur.right = cur.left
                cur.left = None
            cur = cur.right
