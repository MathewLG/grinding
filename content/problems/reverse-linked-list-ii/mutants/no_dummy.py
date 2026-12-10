class Solution:
    def reverseBetween(self, head: Optional[ListNode], left: int, right: int) -> Optional[ListNode]:
        before = head
        for _ in range(left - 2):
            before = before.next
        if left == 1:
            before = head
        first = before.next
        if first is None:
            return head
        for _ in range(right - left):
            moved = first.next
            first.next = moved.next
            moved.next = before.next
            before.next = moved
        return head
