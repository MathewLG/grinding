class Solution:
    def deleteAndEarn(self, nums: list[int]) -> int:
        values = sorted(set(nums))

        def best(i, prev_taken):  # decide values[i:]; prev_taken = the value just before was taken
            if i == len(values):
                return 0
            v = values[i]
            result = best(i + 1, None)  # skip v
            if prev_taken != v - 1:
                result = max(result, v * nums.count(v) + best(i + 1, v))  # take every copy of v
            return result

        return best(0, None)
