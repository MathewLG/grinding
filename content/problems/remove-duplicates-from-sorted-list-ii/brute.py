class Solution:
    def deleteDuplicates(self, head: Optional[ListNode]) -> Optional[ListNode]:
        vals = []
        while head:
            vals.append(head.val)
            head = head.next
        dummy = ListNode(0)
        tail = dummy
        for v in vals:
            if vals.count(v) == 1:  # a full scan for every value
                tail.next = ListNode(v)
                tail = tail.next
        return dummy.next
