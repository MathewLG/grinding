class Solution:
    def buildTree(self, preorder: List[int], inorder: List[int]) -> Optional[TreeNode]:
        where = {v: i for i, v in enumerate(inorder)}  # value -> its position in inorder
        nxt = 0  # the next root to take from preorder

        def build(lo, hi):  # the subtree whose values are inorder[lo:hi]
            nonlocal nxt
            if lo >= hi:
                return None  # no values: an empty subtree
            val = preorder[nxt]
            nxt += 1
            mid = where[val]
            node = TreeNode(val)
            node.left = build(lo, mid)  # values before the root in inorder
            node.right = build(mid + 1, hi)  # values after it
            return node

        return build(0, len(inorder))
