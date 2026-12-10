class Solution:
    def mergeKLists(self, lists: List[ListNode]) -> Optional[ListNode]:
        fronts = list(lists)
        dummy = ListNode()
        tail = dummy
        while True:
            best = -1
            for i, node in enumerate(fronts):  # scan all k fronts for every output node: O(N * k)
                if node and (best < 0 or node.val < fronts[best].val):
                    best = i
            if best < 0:
                return dummy.next
            tail.next = fronts[best]
            tail = tail.next
            fronts[best] = fronts[best].next
