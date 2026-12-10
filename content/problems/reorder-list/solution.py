class Solution:
    def reorderList(self, head: Optional[ListNode]) -> None:
        slow, fast = head, head.next
        while fast and fast.next:  # find the middle: slow stops at the end of the first half
            slow = slow.next
            fast = fast.next.next
        second = slow.next  # the second half starts after the middle
        slow.next = None  # cut the list in two
        prev = None
        while second:  # reverse the second half
            nxt = second.next
            second.next = prev
            prev, second = second, nxt
        first, second = head, prev
        while second:  # weave: one node from the front, one from the reversed back
            tmp1, tmp2 = first.next, second.next
            first.next = second
            second.next = tmp1
            first, second = tmp1, tmp2
