class Solution:
    def reverseKGroup(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        group_prev = dummy  # the node just before the current group
        while True:
            kth = group_prev
            for _ in range(k):  # find the group's last node
                kth = kth.next
                if not kth:
                    return dummy.next  # fewer than k nodes left: they stay as they are
            group_next = kth.next
            prev, curr = group_next, group_prev.next  # the group's first node will end up pointing to group_next
            while curr is not group_next:  # reverse the k nodes
                nxt = curr.next
                curr.next = prev
                prev, curr = curr, nxt
            first = group_prev.next  # the old first node is now the group's last
            group_prev.next = kth  # connect the previous part to the group's new first node
            group_prev = first
