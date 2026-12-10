class Solution:
    def topKFrequent(self, nums: List[int], k: int) -> List[int]:
        distinct = list(set(nums))
        distinct.sort(key=lambda x: -nums.count(x))
        return distinct[:k]
