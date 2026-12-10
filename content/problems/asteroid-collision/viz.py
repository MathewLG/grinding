def visualize(v, asteroids):
    v.array("asteroids", asteroids)
    stack = v.stack("stack", [])
    v.step(at="stack = []", say="The stack holds the survivors so far. Only a left-mover (negative) arriving after right-movers (positive) on top can collide.")
    for i, a in enumerate(asteroids):
        p = {"asteroids": {"i": i}}
        alive = True
        while alive and a < 0 and stack and stack[-1] > 0:
            top = stack[-1]
            if top < -a:
                v.step(at="stack.pop()  # the right-mover explodes; keep checking",
                       say=f"{a} (size {-a}) hits {top} (size {top}). The smaller one, {top}, explodes, and {a} keeps flying left.",
                       pointers=p, marks={"stack": {len(stack) - 1: "skip"}, "asteroids": {i: "active"}})
                stack.pop()
                continue
            if top == -a:
                v.step(at="stack.pop()  # both explode", say=f"{a} hits {top}: same size, both explode.",
                       pointers=p, marks={"stack": {len(stack) - 1: "skip"}, "asteroids": {i: "skip"}})
                stack.pop()
            else:
                v.step(at="alive = False", say=f"{a} hits {top}, which is bigger: {a} explodes.",
                       pointers=p, marks={"stack": {len(stack) - 1: "hit"}, "asteroids": {i: "skip"}})
            alive = False
        if alive:
            stack.append(a)
            why = "moves right; it might be hit later" if a > 0 else "moves left with nothing moving right ahead of it: it's safe"
            v.step(at="stack.append(a)", say=f"{a} {why}.", pointers=p, marks={"stack": {len(stack) - 1: "push"}})
    v.step(at="return stack", say=f"Survivors, in order: {list(stack)}.")
    return list(stack)
