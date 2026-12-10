from collections import defaultdict


def visualize(v, tickets):
    airports = sorted({a for t in tickets for a in t})
    G = "tickets (arrow = one flight)"
    v.graph(G, airports, [list(t) for t in tickets], directed=True)
    out = defaultdict(list)
    for a, b in sorted(tickets, reverse=True):
        out[a].append(b)
    route = []
    stack = ["JFK"]
    v.stack("stack (current path)", stack)
    v.array("route (finished, reversed)", route)
    used = []
    v.step(at='stack = ["JFK"]', say="Sort each airport's destinations so the smallest is always used first. Start a "
           "walk at JFK.", pointers={G: {"at": "JFK"}})
    while stack:
        here = stack[-1]
        if out[here]:
            nxt = out[here].pop()
            stack.append(nxt)
            used.append((here, nxt))
            v.step(at="stack.append(out[stack[-1]].pop())", say=f"{here} still has unused tickets; take the "
                   f"alphabetically smallest, to {nxt}.", pointers={G: {"at": nxt}},
                   marks={G: {**{e: "done" for e in used}, (here, nxt): "active"}, "stack (current path)": {len(stack) - 1: "push"}})
        else:
            route.append(stack.pop())
            v.step(at="route.append(stack.pop())", say=f"No tickets left at {here}, so nothing else can come after it: "
                   f"it's the last airport among those not yet placed. Move it to the route"
                   + (f" and back up to {stack[-1]}." if stack else "."),
                   pointers={G: {"at": stack[-1]}} if stack else None,
                   marks={G: {e: "done" for e in used}, "route (finished, reversed)": {len(route) - 1: "insert"}})
    v.step(at="return route[::-1]", say=f"Airports were finished from the end of the trip backwards; reversed, the "
           f"itinerary is {' → '.join(route[::-1])}.")
    return route[::-1]
