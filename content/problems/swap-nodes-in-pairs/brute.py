class Solution:
    def swapPairs(self, head: Optional[ListNode]) -> Optional[ListNode]:
        vals = []
        while head:
            vals.append(head.val)
            head = head.next
        for i in range(0, len(vals) - 1, 2):
            vals[i], vals[i + 1] = vals[i + 1], vals[i]
        dummy = ListNode(0)
        tail = dummy
        for x in vals:
            tail.next = ListNode(x)
            tail = tail.next
        return dummy.next
