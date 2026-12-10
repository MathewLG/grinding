class Solution:
    def swapPairs(self, head: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        prev = dummy
        while prev.next and prev.next.next:
            a = prev.next
            b = a.next
            a.next = b.next  # a now points past the pair
            b.next = a  # b comes first
            prev.next = b  # the node before the pair points to b
            prev = a  # a is the last node of the swapped pair
        return dummy.next
