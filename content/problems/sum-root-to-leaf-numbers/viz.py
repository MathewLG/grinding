def visualize(v, root):
    v.tree("root", root)
    total = 0
    found = []
    seen = {}

    def walk(node, num):
        nonlocal total
        if not node:
            return 0
        num = num * 10 + node.val
        seen[node] = "active"
        if not node.left and not node.right:
            total += num
            found.append(num)
            seen[node] = "match"
            v.step(at="return num  # a leaf finishes one number",
                   say=f"Leaf {node.val}: the path spells {num}. Running total: {' + '.join(map(str, found))} = {total}.",
                   pointers={"root": {"node": node}}, marks={"root": dict(seen)}, vars={"num": num, "total": total})
            return num
        v.step(at="num = num * 10 + node.val  # append this digit",
               say=f"Append digit {node.val}: shifting the number so far left one place gives {num}.",
               pointers={"root": {"node": node}}, marks={"root": dict(seen)}, vars={"num": num, "total": total})
        r = walk(node.left, num) + walk(node.right, num)
        seen[node] = "done"
        return r

    ans = walk(root, 0)
    v.step(at="return walk(root, 0)", say=f"Sum of all root-to-leaf numbers: {ans}.", marks={"root": dict(seen)}, vars={"total": ans})
    return ans
