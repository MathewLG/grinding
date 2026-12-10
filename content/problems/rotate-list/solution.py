class Solution:
    def rotateRight(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        if not head:
            return head  # nothing to rotate
        n, tail = 1, head
        while tail.next:
            tail = tail.next
            n += 1
        k %= n
        if k == 0:
            return head  # a full turn changes nothing
        new_tail = head
        for _ in range(n - k - 1):
            new_tail = new_tail.next  # stop just before the last k nodes
        new_head = new_tail.next
        new_tail.next = None
        tail.next = head  # the old tail now leads to the old head
        return new_head
