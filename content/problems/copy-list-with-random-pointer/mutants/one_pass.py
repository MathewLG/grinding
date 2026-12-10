class Solution:
    def copyRandomList(self, head: Optional[Node]) -> Optional[Node]:
        dummy = Node(0)
        tail = dummy
        node = head
        while node:
            tail.next = Node(node.val)
            tail = tail.next
            tail.random = Node(node.random.val) if node.random else None
            node = node.next
        return dummy.next
