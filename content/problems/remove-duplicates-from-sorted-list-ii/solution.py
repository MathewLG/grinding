class Solution:
    def deleteDuplicates(self, head: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        prev = dummy  # last node known to be unique
        cur = head
        while cur:
            if cur.next and cur.next.val == cur.val:
                val = cur.val
                while cur and cur.val == val:
                    cur = cur.next  # skip the whole run
                prev.next = cur
            else:
                prev = cur
                cur = cur.next
        return dummy.next
