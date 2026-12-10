class Solution:
    def reorderList(self, head: Optional[ListNode]) -> None:
        curr = head
        while curr and curr.next and curr.next.next:
            before = curr
            while before.next.next:  # walk to the second-to-last node: O(n) every time
                before = before.next
            last = before.next
            before.next = None
            last.next = curr.next  # splice the last node in after curr
            curr.next = last
            curr = last.next
