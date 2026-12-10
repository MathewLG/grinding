class LRUCache:
    def __init__(self, capacity: int):
        self.cap = capacity
        self.items = []  # [key, value] pairs, least recent first

    def _find(self, key):
        for i, (k, _) in enumerate(self.items):  # O(n) scan on every call
            if k == key:
                return i
        return -1

    def get(self, key: int) -> int:
        i = self._find(key)
        if i < 0:
            return -1
        item = self.items.pop(i)
        self.items.append(item)
        return item[1]

    def put(self, key: int, value: int) -> None:
        i = self._find(key)
        if i >= 0:
            self.items.pop(i)
        self.items.append([key, value])
        if len(self.items) > self.cap:
            self.items.pop(0)
