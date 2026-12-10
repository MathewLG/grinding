class Solution:
    def partition(self, head: Optional[ListNode], x: int) -> Optional[ListNode]:
        vals = []
        while head:
            vals.append(head.val)
            head = head.next
        ordered = [v for v in vals if v < x] + [v for v in vals if v >= x]
        dummy = ListNode(0)
        tail = dummy
        for v in ordered:
            tail.next = ListNode(v)
            tail = tail.next
        return dummy.next
