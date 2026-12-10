class Solution:
    def kthSmallest(self, root: Optional[TreeNode], k: int) -> int:
        stack = []
        node = root
        while True:
            while node:
                stack.append(node)  # go as far left as possible: smaller values first
                node = node.left
            node = stack.pop()  # the smallest value not visited yet
            k -= 1
            if k == 0:
                return node.val
            node = node.right  # next come the values just above node.val
