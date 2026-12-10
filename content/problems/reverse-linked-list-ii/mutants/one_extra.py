class Solution:
    def reverseBetween(self, head: Optional[ListNode], left: int, right: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        before = dummy
        for _ in range(left - 1):
            before = before.next  # the node just before position left
        first = before.next  # will end up last in the reversed part
        for _ in range(right - left + 1):
            if first.next is None:
                break
            moved = first.next
            first.next = moved.next  # take the node after first out
            moved.next = before.next
            before.next = moved  # and put it at the front of the section
        return dummy.next
