class Solution:
    def mergeKLists(self, lists: List[ListNode]) -> Optional[ListNode]:
        heap = []
        for i, node in enumerate(lists):
            if node:
                heappush(heap, (node.val, i, node))  # i breaks ties: nodes themselves can't be compared
        dummy = ListNode()
        tail = dummy
        while heap:
            _, i, node = heappop(heap)  # the smallest front among all lists
            tail.next = node
            tail = node
            if node.next:
                heappush(heap, (node.next.val, i, node.next))  # that list's next node becomes its front
        return dummy.next
