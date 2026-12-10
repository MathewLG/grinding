class Solution:
    def mergeKLists(self, lists: List[ListNode]) -> Optional[ListNode]:
        heap = []
        for node in lists:
            if node:
                heappush(heap, (node.val, node))
        dummy = ListNode()
        tail = dummy
        while heap:
            _, node = heappop(heap)
            tail.next = node
            tail = node
            if node.next:
                heappush(heap, (node.next.val, node.next))
        return dummy.next
