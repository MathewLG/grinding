def visualize(v, root):
    from collections import deque
    v.tree("tree", root)
    seen = {}
    view = []
    if root is None:
        v.step(at="view = []", say="The tree is empty, so nothing is visible. Answer: [].")
        return []
    v.step(at="queue = deque(",
           say=("Standing to the right of the tree, on each level you see only the rightmost node. So go level by "
                "level with BFS and keep the last node of each level."), pointers={"tree": {"root": root}})
    queue = deque([root])
    depth = 0
    while queue:
        level = list(queue)
        last = level[-1]
        seen[last] = True
        view.append(last.val)
        hidden = [n.val for n in level[:-1]]
        m = {n: "skip" for n in level[:-1]}
        m.update({n: "hit" for n in seen})
        v.step(at="view.append(queue[-1].val)",
               say=(f"Level {depth} is {[n.val for n in level]}. The last one, {last.val}, is the one you see"
                    + (f"; {', '.join(map(str, hidden))} {'is' if len(hidden) == 1 else 'are'} hidden behind it." if hidden else ".")),
               pointers={"tree": {"last": last}}, marks={"tree": m}, vars={"view": list(view)})
        for _ in range(len(queue)):
            node = queue.popleft()
            for c in (node.left, node.right):
                if c:
                    queue.append(c)
        depth += 1
    v.step(at="return view", say=f"One visible node per level: {view}.", marks={"tree": {n: "hit" for n in seen}},
           vars={"view": view})
    return view
