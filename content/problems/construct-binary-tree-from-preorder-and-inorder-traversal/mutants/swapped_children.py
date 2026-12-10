class Solution:
    def buildTree(self, preorder: List[int], inorder: List[int]) -> Optional[TreeNode]:
        where = {v: i for i, v in enumerate(inorder)}
        nxt = 0

        def build(lo, hi):
            nonlocal nxt
            if lo >= hi:
                return None
            val = preorder[nxt]
            nxt += 1
            mid = where[val]
            node = TreeNode(val)
            node.right = build(lo, mid)
            node.left = build(mid + 1, hi)
            return node

        return build(0, len(inorder))
