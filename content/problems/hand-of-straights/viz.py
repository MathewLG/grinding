from collections import Counter


def visualize(v, hand, groupSize):
    v.array("hand", hand)
    if len(hand) % groupSize:
        v.step(at="return False  # the cards can't split into groups of equal size",
               say=f"{len(hand)} cards can't be split into groups of {groupSize}.")
        return False
    C = "count (card → copies left)"
    count = dict(sorted(Counter(hand).items()))
    v.map(C, count)
    v.step(at="count = Counter(hand)", say=f"Count each card value. We'll visit values from smallest to largest.")
    for x in list(count):
        k = count[x]
        if not k:
            continue
        run = list(range(x, x + groupSize))
        for y in run:
            have = count.get(y, 0)
            if have < k:
                v.step(at="if count[y] < k:", say=f"{x} is the smallest card left, so " + ("its copy" if k == 1 else f"each of its {k} copies")
                       + f" must start a run {x}..{x + groupSize - 1}. But "
                       + (f"there's no {y}" if have == 0 else f"there {'is' if have == 1 else 'are'} only {have} of {y}")
                       + ", so the hand can't be split.",
                       marks={C: {z: ("miss" if z == y else "active") for z in run if z in count}})
                return False
            count[y] = have - k
        v.step(at="count[y] -= k", say=f"{x} is the smallest card left, so nothing smaller can extend a run into it: " +
               ("its copy starts" if k == 1 else f"each of its {k} copies starts") + f" a run {run}. Take {k} of each.",
               marks={C: {z: "done" for z in run}}, vars={"x": x, "k": k})
    v.step(at="return True", say=f"Every card was used in a run of {groupSize}.")
    return True
