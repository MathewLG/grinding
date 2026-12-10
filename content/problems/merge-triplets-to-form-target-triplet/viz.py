def visualize(v, triplets, target):
    T, G = "triplets", "target"
    v.grid(T, triplets)
    v.array(G, target)
    good = []
    v.step(at="good = set()", say=f"Merging takes the max of each position, so values only grow. We need to hit "
           f"{target} exactly.", vars={"good": []})
    for r, t in enumerate(triplets):
        over = [k for k in range(3) if t[k] > target[k]]
        if over:
            k = over[0]
            v.step(at="continue  # merging it would push a value past the target, and values never go down",
                   say=f"{t} has {t[k]} > {target[k]} at position {k}. Merging it would overshoot for good, so skip it.",
                   marks={T: {(r, k): "miss"}}, vars={"good": sorted(good)})
            continue
        hits = [k for k in range(3) if t[k] == target[k]]
        for k in hits:
            if k not in good:
                good.append(k)
        say = f"{t} never exceeds the target, so it's safe to merge."
        if hits:
            say += f" It matches position" + ("s " if len(hits) > 1 else " ") + ", ".join(map(str, hits)) + " exactly."
        else:
            say += " It matches nothing exactly, so it doesn't help (or hurt)."
        v.step(at="good.add(k)", say=say, marks={T: {(r, k): "match" for k in hits}, G: {k: "done" for k in good}},
               vars={"good": sorted(good)})
    ok = len(good) == 3
    v.step(at="return len(good) == 3", say=("Every position is matched by some safe triplet; merging all safe triplets "
           f"gives exactly {target}." if ok else f"Position" + ("s " if 3 - len(good) > 1 else " ")
           + ", ".join(str(k) for k in range(3) if k not in good) + " can't be matched by any safe triplet."),
           marks={G: {k: ("match" if k in good else "miss") for k in range(3)}}, vars={"good": sorted(good)})
    return ok
