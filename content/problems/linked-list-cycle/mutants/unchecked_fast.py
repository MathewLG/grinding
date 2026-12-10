class Solution:
    def hasCycle(self, head: Optional[ListNode]) -> bool:
        if not head:
            return False
        slow = fast = head
        while fast.next:
            slow = slow.next
            fast = fast.next.next
            if slow is fast:
                return True
        return False
