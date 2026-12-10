class Solution:
    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode()
        tail = dummy
        while head:
            if head.next is None:  # a single node left: move it and stop
                tail.next, head = head, None
                break
            before = head
            while before.next.next:  # walk to the second-to-last node: O(n) every time
                before = before.next
            tail.next = before.next  # detach the last node and append it to the result
            before.next = None
            tail = tail.next
        return dummy.next
