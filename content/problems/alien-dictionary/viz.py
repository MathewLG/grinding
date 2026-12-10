from collections import deque


def visualize(v, words):
    after = {ch: [] for w in words for ch in w}
    letters = list(after)
    edges = []
    G = "letters (arrow a → b: a comes first)"
    v.graph(G, letters, edges, directed=True)
    v.array("words", list(words))
    for i, (w1, w2) in enumerate(zip(words, words[1:])):
        for a, b in zip(w1, w2):
            if a != b:
                new = b not in after[a]
                if new:
                    after[a].append(b)
                    edges.append([a, b])
                v.step(at="if a != b:  # only the first", say=f'"{w1}" comes before "{w2}". They first differ at '
                       f"{a} vs {b}, so {a} comes before {b}" + ("." if new else " (already known).")
                       + " Letters after that difference say nothing.",
                       marks={G: {(a, b): "active"}, "words": {i: "active", i + 1: "active"}})
                break
        else:
            if len(w1) > len(w2):
                v.step(at='return ""  # a word listed', say=f'"{w1}" comes before "{w2}", but "{w2}" is a prefix of it. '
                       f"A prefix always comes first, whatever the letter order: the list is invalid.",
                       marks={"words": {i: "mismatch", i + 1: "mismatch"}})
                return ""
            v.step(at="if len(w1) > len(w2):", say=f'"{w1}" is a prefix of "{w2}": that pair is fine but teaches '
                   f"nothing about letters.", marks={"words": {i: "skip", i + 1: "skip"}})
    need = {ch: 0 for ch in after}
    for a in after:
        for b in after[a]:
            need[b] += 1
    ready = deque(ch for ch in after if need[ch] == 0)
    order = []
    v.array("order", order)
    v.step(at="ready = deque(ch for ch in after if need[ch] == 0)", say="Now a topological sort: letters with nothing "
           f"before them can go first: {', '.join(ready) or 'none'}.", marks={G: {ch: "hit" for ch in ready}})
    while ready:
        a = ready.popleft()
        order.append(a)
        freed = []
        for b in after[a]:
            need[b] -= 1
            if need[b] == 0:
                ready.append(b)
                freed.append(b)
        v.step(at="order.append(a)", say=f"Place {a}." + (f" That frees {', '.join(freed)}." if freed else ""),
               pointers={G: {"next": a}}, marks={G: {**{c: "done" for c in order}, **{c: "hit" for c in ready}},
                                                "order": {len(order) - 1: "insert"}})
    if len(order) == len(after):
        v.step(at='return "".join(order)', say=f'Every letter was placed: "{"".join(order)}" is a valid order.')
        return "".join(order)
    stuck = [c for c in after if c not in order]
    v.step(at='return "".join(order)', say=f"Letters {', '.join(stuck)} were never freed: the rules form a cycle, so no "
           f'order exists. Return "".', marks={G: {**{c: "done" for c in order}, **{c: "miss" for c in stuck}}})
    return ""
