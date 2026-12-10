class Solution:
    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        prev, curr = None, head
        while curr:
            nxt = curr.next  # save the rest of the list before breaking the link
            curr.next = prev  # point this node backwards
            prev, curr = curr, nxt  # step both pointers forward
        return prev  # the old tail is the new head
