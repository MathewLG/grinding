from collections import deque


def visualize(v, numCourses, prerequisites):
    n = numCourses
    after = [[] for _ in range(n)]
    need = [0] * n
    for a, b in prerequisites:
        after[b].append(a)
        need[a] += 1
    G = "courses (arrow b → a: take b before a)"
    v.graph(G, list(range(n)), [[b, a] for a, b in prerequisites], directed=True)
    v.array("need (prerequisites left)", need)
    order = []
    v.array("order", order)
    ready = deque(c for c in range(n) if need[c] == 0)
    v.step(at="ready = deque(c for c in range(numCourses) if need[c] == 0)",
           say=f"Count how many prerequisites each course waits for. Courses waiting for none can go first: "
               f"{list(ready) or 'none'}.", marks={G: {c: "hit" for c in ready}})
    while ready:
        b = ready.popleft()
        order.append(b)
        newly = []
        for a in after[b]:
            need[a] -= 1
            if need[a] == 0:
                ready.append(a)
                newly.append(a)
        m = {c: "done" for c in order}
        m.update({c: "hit" for c in ready})
        m.update({(b, a): "active" for a in after[b]})
        v.step(at="order.append(b)", say=f"Course {b} has nothing left to wait for, so it goes next in the order. "
               f"Each course that needs it has one prerequisite fewer"
               + (f"; {', '.join(map(str, newly))} now " + ("needs nothing and becomes" if len(newly) == 1 else "need nothing and become") + " ready." if newly else "."),
               pointers={G: {"take": b}},
               marks={G: m, "need (prerequisites left)": {a: "insert" for a in after[b]},
                      "order": {len(order) - 1: "insert"}})
    if len(order) == n:
        v.step(at="return order if", say=f"All {n} courses are in the order {order}: every course comes after its "
               f"prerequisites.", marks={G: {c: "done" for c in order}})
        return order
    stuck = [c for c in range(n) if c not in order]
    v.step(at="return order if", say=f"Nothing else is ready, but {', '.join(map(str, stuck))} never made it into the "
           f"order: they're on a cycle or wait for one. No valid order exists, so return [].",
           marks={G: {**{c: "done" for c in order}, **{c: "miss" for c in stuck}}})
    return []
