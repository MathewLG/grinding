class Solution:
    def hasCycle(self, head: Optional[ListNode]) -> bool:
        slow = fast = head
        while fast and fast.next:
            slow = slow.next  # one step
            fast = fast.next.next  # two steps
            if slow is fast:
                return True  # fast lapped slow: the list loops
        return False  # fast reached the end, so there is no loop
