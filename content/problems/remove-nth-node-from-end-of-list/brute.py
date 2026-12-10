class Solution:
    def removeNthFromEnd(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        before = dummy
        while True:
            steps, node = 0, before.next  # how far is before.next from the end? walk there: O(n) per node
            while node:
                steps += 1
                node = node.next
            if steps == n:
                before.next = before.next.next
                return dummy.next
            before = before.next
