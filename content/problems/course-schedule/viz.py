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
    ready = deque(c for c in range(n) if need[c] == 0)
    taken = []
    v.step(at="ready = deque(c for c in range(numCourses) if need[c] == 0)",
           say=f"Count how many prerequisites each course waits for. Courses waiting for none can be taken right away: "
               f"{list(ready) or 'none'}.", marks={G: {c: "hit" for c in ready}})
    while ready:
        b = ready.popleft()
        taken.append(b)
        newly = []
        for a in after[b]:
            need[a] -= 1
            if need[a] == 0:
                ready.append(a)
                newly.append(a)
        m = {c: "done" for c in taken}
        m.update({c: "hit" for c in ready})
        m.update({(b, a): "active" for a in after[b]})
        v.step(at="taken += 1", say=f"Take course {b}. Each course that needs it has one prerequisite fewer"
               + (f"; {', '.join(map(str, newly))} now " + ("needs nothing and becomes" if len(newly) == 1 else "need nothing and become") + " ready." if newly else "."),
               pointers={G: {"take": b}}, marks={G: m, "need (prerequisites left)": {a: "insert" for a in after[b]}})
    ok = len(taken) == n
    stuck = [c for c in range(n) if c not in taken]
    v.step(at="return taken == numCourses", say=(f"All {n} courses were taken: it's possible." if ok else
           f"Nothing else is ready, but {', '.join(map(str, stuck))} were never taken: they're on a cycle or wait for one."),
           marks={G: {**{c: "done" for c in taken}, **{c: "miss" for c in stuck}}})
    return ok
