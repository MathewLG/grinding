class Solution:
    def reverseKGroup(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        g = 0
        while True:
            before = dummy
            for _ in range(g * k):  # walk from the start to group g every time: O(n) per group
                before = before.next
            nodes, node = [], before.next
            while node and len(nodes) < k:
                nodes.append(node)
                node = node.next
            if len(nodes) < k:
                return dummy.next
            for a, b in zip(nodes[1:], nodes):  # point each node at the one before it
                a.next = b
            nodes[0].next = node
            before.next = nodes[-1]
            g += 1
