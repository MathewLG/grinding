class Solution:
    def maxCoins(self, nums: list[int]) -> int:
        row = nums[:]
        total = 0
        while row:  # bug: always bursting the smallest balloon first isn't always best
            i = min(range(len(row)), key=lambda k: row[k])
            left = row[i - 1] if i > 0 else 1
            right = row[i + 1] if i + 1 < len(row) else 1
            total += left * row[i] * right
            row.pop(i)
        return total
