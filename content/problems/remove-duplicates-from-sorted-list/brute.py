class Solution:
    def deleteDuplicates(self, head: Optional[ListNode]) -> Optional[ListNode]:
        seen = []
        dummy = ListNode(0)
        tail = dummy
        node = head
        while node:
            if node.val not in seen:  # a list, so every check scans what we kept
                seen.append(node.val)
                tail.next = ListNode(node.val)
                tail = tail.next
            node = node.next
        return dummy.next
