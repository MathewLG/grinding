class Solution:
    def topKFrequent(self, nums: List[int], k: int) -> List[int]:
        count = Counter(nums)  # value -> how many times it appears
        buckets = [[] for _ in range(len(nums) + 1)]  # buckets[f] = values seen exactly f times
        for x, f in count.items():
            buckets[f].append(x)
        out = []
        for f in range(len(nums), 0, -1):
            for x in buckets[f]:
                out.append(x)
                if len(out) == k:
                    return out
        return out
