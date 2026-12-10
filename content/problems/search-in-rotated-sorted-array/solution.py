class Solution:
    def search(self, nums: List[int], target: int) -> int:
        l, r = 0, len(nums) - 1
        while l <= r:
            mid = (l + r) // 2
            if nums[mid] == target:
                return mid
            if nums[l] <= nums[mid]:  # the left half nums[l..mid] is sorted
                if nums[l] <= target < nums[mid]:
                    r = mid - 1  # target is inside the sorted left half
                else:
                    l = mid + 1
            else:  # the right half nums[mid..r] is sorted
                if nums[mid] < target <= nums[r]:
                    l = mid + 1  # target is inside the sorted right half
                else:
                    r = mid - 1
        return -1
