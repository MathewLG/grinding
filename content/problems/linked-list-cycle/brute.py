class Solution:
    def hasCycle(self, head: Optional[ListNode]) -> bool:
        visited = []  # a list, so every membership check scans it: O(n) each
        while head:
            if any(node is head for node in visited):
                return True
            visited.append(head)
            head = head.next
        return False
