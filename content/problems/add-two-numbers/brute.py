class Solution:
    def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
        def to_int(node):
            digits = []
            while node:
                digits.append(node.val)
                node = node.next
            value = 0
            for d in reversed(digits):  # big-integer arithmetic: each step costs O(number of digits)
                value = value * 10 + d
            return value

        total = to_int(l1) + to_int(l2)
        dummy = ListNode()
        tail = dummy
        while True:
            total, d = divmod(total, 10)  # O(digits) per division: O(n²) overall
            tail.next = ListNode(d)
            tail = tail.next
            if total == 0:
                return dummy.next
