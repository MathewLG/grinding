class Codec:
    def serialize(self, root: Optional[TreeNode]) -> str:
        out = []

        def write(node):
            if not node:
                out.append("#")  # mark the missing child: this records the shape
                return
            out.append(str(node.val))
            write(node.left)
            write(node.right)

        write(root)
        return ",".join(out)

    def deserialize(self, data: str) -> Optional[TreeNode]:
        tokens = iter(data.split(","))

        def read():
            tok = next(tokens)
            if tok == "#":
                return None  # a missing child
            node = TreeNode(int(tok))
            node.left = read()  # preorder: the left subtree's tokens come first
            node.right = read()
            return node

        return read()
