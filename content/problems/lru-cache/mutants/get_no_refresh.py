class Node:
    def __init__(self, key=0, val=0):
        self.key, self.val = key, val
        self.prev = self.next = None


class LRUCache:
    def __init__(self, capacity: int):
        self.cap = capacity
        self.nodes = {}
        self.left, self.right = Node(), Node()
        self.left.next, self.right.prev = self.right, self.left

    def _remove(self, node):
        node.prev.next, node.next.prev = node.next, node.prev

    def _append(self, node):
        prev = self.right.prev
        prev.next = node
        node.prev, node.next = prev, self.right
        self.right.prev = node

    def get(self, key: int) -> int:
        if key not in self.nodes:
            return -1
        return self.nodes[key].val

    def put(self, key: int, value: int) -> None:
        if key in self.nodes:
            self._remove(self.nodes[key])
        node = Node(key, value)
        self.nodes[key] = node
        self._append(node)
        if len(self.nodes) > self.cap:
            lru = self.left.next
            self._remove(lru)
            del self.nodes[lru.key]
