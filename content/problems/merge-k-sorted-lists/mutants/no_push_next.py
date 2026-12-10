class Solution:
    def mergeKLists(self, lists: List[ListNode]) -> Optional[ListNode]:
        heap = []
        for i, node in enumerate(lists):
            if node:
                heappush(heap, (node.val, i, node))
        dummy = ListNode()
        tail = dummy
        while heap:
            _, i, node = heappop(heap)
            tail.next = node
            tail = node
        return dummy.next
