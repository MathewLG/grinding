class Solution:
    def mergeTwoLists(self, list1: Optional[ListNode], list2: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode()  # placeholder in front of the result, so the first node isn't a special case
        tail = dummy
        while list1 and list2:
            if list1.val <= list2.val:
                tail.next = list1  # take the smaller head
                list1 = list1.next
            else:
                tail.next = list2
                list2 = list2.next
            tail = tail.next
        tail.next = list1 or list2  # one list is used up; the other is already sorted
        return dummy.next
