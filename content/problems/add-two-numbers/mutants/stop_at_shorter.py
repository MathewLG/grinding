class Solution:
    def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode()
        tail = dummy
        carry = 0
        while l1 and l2:
            total = l1.val + l2.val + carry
            carry = total // 10
            tail.next = ListNode(total % 10)
            tail = tail.next
            l1, l2 = l1.next, l2.next
        if carry:
            tail.next = ListNode(carry)
        return dummy.next
