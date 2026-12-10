def visualize(v, n, trust):
    score = [0] * (n + 1)
    v.array("trust", [f"{a}→{b}" for a, b in trust])
    v.array("score", score)
    budget = [80]
    v.step(at="score = [0] * (n + 1)", say=f"The judge is trusted by all {n - 1} others and trusts nobody. Give each person one "
           "score: +1 for every arrow coming in, −1 for every arrow going out. Only the judge can reach n − 1.",
           vars={"n − 1": n - 1})
    for i, (a, b) in enumerate(trust):
        score[a] -= 1
        score[b] += 1
        if budget[0] > 0:
            budget[0] -= 1
            v.step(at="score[b] += 1", say=f"{a} trusts {b}: {a} trusts someone, so −1 for {a} (now {score[a]}); "
                   f"{b} gains a vote, +1 (now {score[b]}).", pointers={"trust": {"i": i}},
                   marks={"score": {a: "miss", b: "hit"}})
    for p in range(1, n + 1):
        if score[p] == n - 1:
            v.step(at="return p", say=f"score[{p}] = {n - 1}: only someone with n − 1 incoming arrows and none outgoing "
                   f"gets there. {p} is the judge.", pointers={"score": {"p": p}}, marks={"score": {p: "match"}})
            return p
    v.step(at="return -1", say=f"Nobody's score reached {n - 1}, so there's no judge.",
           marks={"score": {p: "mismatch" for p in range(1, n + 1)}})
    return -1
