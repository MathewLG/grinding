def visualize(v, path):
    parts = path.split("/")
    v.array("parts", parts)
    stack = v.stack("stack", [])
    v.step(at='for part in path.split("/"):', say=f"Split on '/'. Empty pieces come from '//' or the ends; '.' means 'here'; '..' means 'go up'.")
    for i, part in enumerate(parts):
        p = {"parts": {"i": i}}
        if part == "..":
            if stack:
                v.step(at="stack.pop()  # go up one directory", say=f"'..': leave '{stack[-1]}', going up one level.",
                       pointers=p, marks={"stack": {len(stack) - 1: "skip"}, "parts": {i: "active"}})
                stack.pop()
            else:
                v.step(at="if stack:", say="'..' at the root: there's nothing above '/', so it does nothing.", pointers=p, marks={"parts": {i: "skip"}})
        elif part and part != ".":
            stack.append(part)
            v.step(at="stack.append(part)", say=f"'{part}' is a directory name (even if it has dots): go into it.",
                   pointers=p, marks={"stack": {len(stack) - 1: "push"}, "parts": {i: "active"}})
        else:
            v.step(at='elif part and part != ".":', say=("An empty piece (from repeated or trailing '/'): skip it." if not part else "'.' stays in the same directory: skip it."),
                   pointers=p, marks={"parts": {i: "skip"}})
    res = "/" + "/".join(stack)
    v.step(at='return "/" + "/".join(stack)', say=f"The stack is the path from the root: {res}.")
    return res
