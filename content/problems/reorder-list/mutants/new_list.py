class Solution:
    def reorderList(self, head: Optional[ListNode]) -> None:
        vals = []
        while head:
            vals.append(head.val)
            head = head.next
        order = []
        l, r = 0, len(vals) - 1
        while l <= r:
            order.append(vals[l])
            if l != r:
                order.append(vals[r])
            l, r = l + 1, r - 1
        dummy = ListNode()
        tail = dummy
        for x in order:
            tail.next = ListNode(x)
            tail = tail.next
        return dummy.next
