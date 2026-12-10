class Solution:
    def rotateRight(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        if not head or not head.next:
            return head
        n, node = 0, head
        while node:
            n += 1
            node = node.next
        for _ in range(k % n):
            prev, last = None, head  # move the last node to the front, one step at a time
            while last.next:
                prev, last = last, last.next
            prev.next = None
            last.next = head
            head = last
        return head
