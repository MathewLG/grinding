class Solution:
    def copyRandomList(self, head: Optional[Node]) -> Optional[Node]:
        copy = {None: None}  # original node -> its copy (None maps to None)
        node = head
        while node:  # pass 1: one new node per original, links left empty
            copy[node] = Node(node.val)
            node = node.next
        node = head
        while node:  # pass 2: wire both pointers through the map
            copy[node].next = copy[node.next]
            copy[node].random = copy[node.random]
            node = node.next
        return copy[head]
