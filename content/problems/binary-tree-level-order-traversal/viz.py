def visualize(v, root):
    from collections import deque
    v.tree("tree", root)
    qvals = []
    v.array("queue", qvals)
    levels = []
    done = {}

    def marks(extra=None, mark="active"):
        m = {x: "done" for x in done}
        for x in (extra or []):
            m[x] = mark
        return {"tree": m}
    if root is None:
        v.step(at="queue = deque(", say="The tree is empty: there are no levels. Answer: [].")
        return []
    queue = deque([root])
    qvals.append(root.val)
    v.step(at="queue = deque(",
           say="Breadth-first search: a queue hands out nodes in the order they were added, so a level comes out before the next one.",
           marks=marks([root], "push"), vars={"levels": []})
    while queue:
        size = len(queue)
        level_nodes = list(queue)
        v.step(at="for _ in range(len(queue)):",
               say=(f"The queue holds {size} node{'s' if size > 1 else ''}: exactly level {len(levels)} "
                    f"({', '.join(str(n.val) for n in level_nodes)}). Take that many, no more."),
               marks=marks(level_nodes), vars={"size": size, "levels": [list(x) for x in levels]})
        level = []
        added = []
        for _ in range(size):
            node = queue.popleft()
            qvals.pop(0)
            level.append(node.val)
            done[node] = True
            for c in (node.left, node.right):
                if c:
                    queue.append(c)
                    qvals.append(c.val)
                    added.append(c)
        levels.append(level)
        v.step(at="levels.append(level)",
               say=(f"Level {len(levels) - 1} is {level}. " + (f"Their children ({', '.join(str(c.val) for c in added)}) are now in the queue for the next level."
                                                               if added else "No children were added, so this was the last level.")),
               marks=marks(added, "push"), vars={"level": level, "levels": [list(x) for x in levels]})
    v.step(at="return levels", say=f"All levels collected: {levels}.", marks=marks(), vars={"levels": levels})
    return levels
