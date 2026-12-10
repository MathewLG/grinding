class Solution:
    def deleteDuplicates(self, head: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        prev = dummy
        cur = head
        while cur:
            if cur.next and cur.next.val == cur.val:
                cur = cur.next.next
                prev.next = cur
            else:
                prev = cur
                cur = cur.next
        return dummy.next
