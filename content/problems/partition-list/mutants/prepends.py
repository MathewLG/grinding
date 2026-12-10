class Solution:
    def partition(self, head: Optional[ListNode], x: int) -> Optional[ListNode]:
        small, after = None, ListNode(0)
        a = after
        node = head
        while node:
            nxt = node.next
            if node.val < x:
                node.next = small
                small = node
            else:
                a.next = node
                a = a.next
            node = nxt
        a.next = None
        if not small:
            return after.next
        tail = small
        while tail.next:
            tail = tail.next
        tail.next = after.next
        return small
