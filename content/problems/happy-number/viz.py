def visualize(v, n):
    def step(x):
        total = 0
        while x:
            x, d = divmod(x, 10)
            total += d * d
        return total

    S = "sequence n, step(n), …"
    seq = [n]
    v.array(S, seq)

    def at(i):  # the i-th number of the sequence, extending the drawing as needed
        while len(seq) <= i:
            seq.append(step(seq[-1]))
        return seq[i]

    def squares(x):
        return " + ".join(f"{d}²" for d in map(int, str(x)))

    s, f = 0, 1
    at(1)
    v.step(at="slow, fast = n, step(n)", say=f"step({n}) = {squares(n)} = {seq[1]}. The sequence either reaches 1 (and "
           "stays there) or falls into a loop. slow walks one step at a time, fast two.",
           pointers={S: {"slow": s, "fast": f}}, vars={"slow": seq[s], "fast": seq[f]})
    rounds = 0
    while seq[f] != 1 and seq[s] != seq[f] and rounds < 40:
        s += 1
        f += 2
        at(f)
        rounds += 1
        v.step(at="fast = step(step(fast))", say=f"slow moves to {seq[s]}, fast jumps two steps to {seq[f]}.",
               pointers={S: {"slow": s, "fast": f}}, vars={"slow": seq[s], "fast": seq[f]})
    happy = seq[f] == 1
    v.step(at="return fast == 1", say=(f"fast reached 1, so {n} is happy." if happy else
           f"slow and fast both sit on {seq[s]}: they met inside a loop that never contains 1, so {n} is not happy."),
           pointers={S: {"slow": s, "fast": f}}, marks={S: {f: "match" if happy else "miss"}})
    return happy
