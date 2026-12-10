class Solution:
    def mergeKLists(self, lists: List[ListNode]) -> Optional[ListNode]:
        heap = []
        for i, node in enumerate(lists):
            heappush(heap, (node.val, i, node))
        dummy = ListNode()
        tail = dummy
        while heap:
            _, i, node = heappop(heap)
            tail.next = node
            tail = node
            if node.next:
                heappush(heap, (node.next.val, i, node.next))
        return dummy.next
