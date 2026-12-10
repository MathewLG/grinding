class Solution:
    def removeNthFromEnd(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)  # lets us remove the head like any other node
        left, right = dummy, head
        for _ in range(n):
            right = right.next  # open a gap of n nodes
        while right:  # slide both until right falls off the end
            left = left.next
            right = right.next
        left.next = left.next.next  # left is just before the node to remove
        return dummy.next
