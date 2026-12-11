def visualize(v, citations):
    n = len(citations)
    v.array("citations", citations)
    count = [0] * (n + 1)
    C = "count[k] (papers with k citations; k = n means n or more)"
    v.dp(C, count)
    for c in citations:
        count[min(c, n)] += 1
    v.step(at="count[min(c, n)] += 1", say=f"h can be at most {n} (the number of papers), so any count above {n} acts like {n}. "
           "Bucket the papers by citation count.", marks={C: {k: "insert" for k in range(n + 1) if count[k]}})
    papers = 0
    for h in range(n, -1, -1):
        papers += count[h]
        if papers >= h:
            v.step(at="return h  # the first", say=f"{papers} paper(s) have at least {h} citation(s), and {papers} ≥ {h}. Going "
                   f"down from {n}, this is the first h that works, so it's the largest: h = {h}.",
                   marks={C: {h: "match"}}, vars={"h": h, "papers ≥ h": papers})
            return h
        v.step(at="papers += count[h]", say=f"{papers} paper(s) have at least {h} citation(s): fewer than {h}, so h = {h} fails.",
               marks={C: {h: "miss"}}, vars={"h": h, "papers ≥ h": papers})
    return 0
