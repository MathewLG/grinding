class Solution:
    def findDuplicate(self, nums: list[int]) -> int:
        slow = fast = 0  # follow i -> nums[i] from index 0, like a linked list
        while True:
            slow = nums[slow]  # one step
            fast = nums[nums[fast]]  # two steps
            if slow == fast:
                break  # they met somewhere inside the cycle
        start = 0
        while start != slow:  # both move one step; they meet where the cycle begins
            start = nums[start]
            slow = nums[slow]  # phase 2 step
        return slow  # the cycle's entrance is the value two indexes point to
