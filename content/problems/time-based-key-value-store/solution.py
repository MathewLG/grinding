class TimeMap:
    def __init__(self):
        self.store = defaultdict(list)  # key -> [(timestamp, value), ...] in increasing timestamp order

    def set(self, key: str, value: str, timestamp: int) -> None:
        self.store[key].append((timestamp, value))  # timestamps arrive in increasing order: stays sorted

    def get(self, key: str, timestamp: int) -> str:
        pairs = self.store[key]
        l, r = 0, len(pairs) - 1
        answer = ""
        while l <= r:
            mid = (l + r) // 2
            if pairs[mid][0] <= timestamp:
                answer = pairs[mid][1]  # valid; a later one may also be valid
                l = mid + 1
            else:
                r = mid - 1
        return answer
