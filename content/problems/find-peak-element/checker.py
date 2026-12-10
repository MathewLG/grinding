def check(inp, expected, actual):
    nums = inp["nums"]
    if not isinstance(actual, int) or isinstance(actual, bool) or not 0 <= actual < len(nums):
        return False
    left = nums[actual - 1] if actual > 0 else float("-inf")
    right = nums[actual + 1] if actual + 1 < len(nums) else float("-inf")
    return nums[actual] > left and nums[actual] > right
