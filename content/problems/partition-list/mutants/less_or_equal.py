class Solution:
    def partition(self, head: Optional[ListNode], x: int) -> Optional[ListNode]:
        before, after = ListNode(0), ListNode(0)  # dummy heads of two chains
        b, a = before, after
        node = head
        while node:
            if node.val <= x:
                b.next = node
                b = b.next
            else:
                a.next = node
                a = a.next
            node = node.next
        a.next = None  # the last big node may still point into the old list
        b.next = after.next
        return before.next
