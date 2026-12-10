class Solution:
    def copyRandomList(self, head: Optional[Node]) -> Optional[Node]:
        originals = []
        node = head
        while node:
            originals.append(node)
            node = node.next
        copies = [Node(n.val) for n in originals]
        for i in range(len(copies) - 1):
            copies[i].next = copies[i + 1]
        for i, n in enumerate(originals):
            if n.random is not None:
                j = next(k for k, m in enumerate(originals) if m is n.random)  # O(n) search for every node
                copies[i].random = copies[j]
        return copies[0] if copies else None
