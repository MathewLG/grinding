class Codec:
    def serialize(self, root: Optional[TreeNode]) -> str:
        out = []

        def write(node):
            if not node:
                return
            out.append(str(node.val))
            write(node.left)
            write(node.right)

        write(root)
        return ",".join(out)

    def deserialize(self, data: str) -> Optional[TreeNode]:
        if not data:
            return None
        vals = [int(t) for t in data.split(",")]
        root = TreeNode(vals[0])
        for x in vals[1:]:
            node = root
            while True:
                if x < node.val:
                    if not node.left:
                        node.left = TreeNode(x)
                        break
                    node = node.left
                else:
                    if not node.right:
                        node.right = TreeNode(x)
                        break
                    node = node.right
        return root
