from collections import deque


class Solution:
    def cloneGraph(self, node: "Optional[Node]") -> "Optional[Node]":
        if node is None:
            return None
        copies = {node: Node(node.val)}  # original node -> its copy (also the visited set)
        queue = deque([node])
        while queue:
            cur = queue.popleft()
            for nb in cur.neighbors:
                if nb not in copies:
                    copies[nb] = Node(nb.val)  # first time we meet nb: make its copy and visit it later
                    queue.append(nb)
                copies[cur].neighbors.append(copies[nb])  # mirror the edge cur-nb between the copies
        return copies[node]
