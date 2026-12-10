class _Box:
    def __init__(self, label):
        self.val = label
        self.next = None
        self.prev = None


def visualize(v, ops, args):
    cap = args[0][0]
    left, right = _Box("LRU"), _Box("MRU")
    left.next, right.prev = right, left
    order = [left, right]  # every box ever created, for drawing
    v.linked("recency (least → most recent)", order)
    shown = {}
    v.map("nodes", shown)
    L = "recency (least → most recent)"
    by_key = {}
    out = [None]

    def remove(b):
        b.prev.next, b.next.prev = b.next, b.prev
        b.next = b.prev = None

    def append(b):
        p = right.prev
        p.next = b
        b.prev, b.next = p, right
        right.prev = b

    def visible():
        keep, x = [], left
        while x:
            keep.append(x)
            x = x.next
        order[:] = keep

    v.step(at="self.left, self.right = Node(), Node()",
           say=f"Capacity {cap}. A hash map finds a key's node in O(1); a doubly linked list keeps nodes in recency order "
               "between two sentinels: least recent on the left, most recent on the right.")
    for op, a in zip(ops[1:], args[1:]):
        if op == "get":
            key = a[0]
            if key not in by_key:
                v.step(at="return -1", say=f"get({key}): {key} isn't in the map, so it's not cached: -1.", marks={"nodes": {}})
                out.append(-1)
                continue
            b = by_key[key]
            remove(b)
            append(b)
            visible()
            val = int(b.val.split(":")[1])
            v.step(at="self._append(node)  # reading",
                   say=f"get({key}) = {val}. Reading it makes it the most recently used: unlink its node and append it on the right.",
                   marks={L: {b: "hit"}, "nodes": {key: "hit"}})
            out.append(val)
            continue
        key, value = a
        existed = key in by_key
        if existed:
            remove(by_key[key])
        b = _Box(f"{key}:{value}")
        by_key[key] = b
        shown[key] = value
        append(b)
        visible()
        v.step(at="node = Node(key, value)",
               say=f"put({key}, {value}): " + (f"{key} is already cached, so unlink its old node, then add" if existed else "add")
                   + " a new node on the right (most recent) and point the map at it.",
               marks={L: {b: "insert"}, "nodes": {key: "insert"}})
        if len(by_key) > cap:
            lru = left.next
            k = int(lru.val.split(":")[0])
            v.step(at="lru = self.left.next",
                   say=f"Now {len(by_key)} keys > capacity {cap}. Evict the least recently used: the node right after the left sentinel, key {k}.",
                   marks={L: {lru: "skip"}, "nodes": {k: "miss"}})
            remove(lru)
            del by_key[k]
            del shown[k]
            visible()
            v.step(at="del self.nodes[lru.key]", say=f"Key {k} is gone from both the list and the map.")
        out.append(None)
    return out
