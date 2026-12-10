class Node:
    def __init__(self, key=0, val=0):
        self.key, self.val = key, val
        self.prev = self.next = None


class LRUCache:
    def __init__(self, capacity: int):
        self.cap = capacity
        self.nodes = {}  # key -> its node in the recency list
        self.left, self.right = Node(), Node()  # sentinels: left.next is least recent, right.prev most recent
        self.left.next, self.right.prev = self.right, self.left

    def _remove(self, node):
        node.prev.next, node.next.prev = node.next, node.prev  # unlink in O(1)

    def _append(self, node):
        prev = self.right.prev  # insert just before the right sentinel: most recent
        prev.next = node
        node.prev, node.next = prev, self.right
        self.right.prev = node

    def get(self, key: int) -> int:
        if key not in self.nodes:
            return -1
        node = self.nodes[key]
        self._remove(node)
        self._append(node)  # reading a key makes it the most recent
        return node.val

    def put(self, key: int, value: int) -> None:
        if key in self.nodes:
            self._remove(self.nodes[key])  # replace the old entry
        node = Node(key, value)
        self.nodes[key] = node
        self._append(node)
        if len(self.nodes) > self.cap:
            lru = self.left.next  # least recently used
            self._remove(lru)
            del self.nodes[lru.key]
