class BSTIterator:
    def __init__(self, root: Optional[TreeNode]):
        self.stack = []
        self._push_left(root)

    def _push_left(self, node):
        while node:
            self.stack.append(node)  # smaller values sit further left
            node = node.left

    def next(self) -> int:
        node = self.stack.pop()  # the smallest value not returned yet
        self._push_left(node.right)  # its successors come from its right subtree
        return node.val

    def hasNext(self) -> bool:
        return len(self.stack) > 1
