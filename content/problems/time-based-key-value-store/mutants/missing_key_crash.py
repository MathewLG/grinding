class TimeMap:
    def __init__(self):
        self.store = {}

    def set(self, key: str, value: str, timestamp: int) -> None:
        self.store.setdefault(key, []).append((timestamp, value))

    def get(self, key: str, timestamp: int) -> str:
        pairs = self.store[key]
        l, r = 0, len(pairs) - 1
        answer = ""
        while l <= r:
            mid = (l + r) // 2
            if pairs[mid][0] <= timestamp:
                answer = pairs[mid][1]
                l = mid + 1
            else:
                r = mid - 1
        return answer
