def visualize(v, root):
    v.tree("root", root)
    out = []
    level = [root] if root else []
    d = 0
    done = {}
    v.step(at="level = [root] if root else []", say="Go level by level (breadth-first): keep the list of nodes on the current level.")
    while level:
        vals = [n.val for n in level]
        avg = sum(vals) / len(level)
        out.append(avg)
        v.step(at="out.append(sum(node.val for node in level) / len(level))",
               say=f"Level {d}: {' + '.join(map(str, vals))} = {sum(vals)}, over {len(level)} node(s): average {avg:g}.",
               marks={"root": {**done, **{n: "active" for n in level}}}, vars={"averages": str([round(a, 5) for a in out])})
        for n in level:
            done[n] = "done"
        nxt = []
        for node in level:
            if node.left:
                nxt.append(node.left)
            if node.right:
                nxt.append(node.right)
        level = nxt
        d += 1
    v.step(at="return out", say=f"One average per level, top to bottom: {[round(a, 5) for a in out]}.", marks={"root": done})
    return out
