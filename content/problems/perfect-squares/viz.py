def visualize(v, n):
    fewest = [0] + [n] * n
    shown = [0] + ["?"] * n
    F = "fewest[i] (fewest squares summing to i)"
    v.dp(F, shown)
    v.step(at="fewest = [0] + [n] * n", say=f"0 needs no squares. For every i up to {n}, the last square used is some j²; "
           "the rest, i − j², should itself be made as cheaply as possible.")
    for i in range(1, n + 1):
        opts = []
        best_from = None
        j = 1
        while j * j <= i:
            cand = fewest[i - j * j] + 1
            opts.append(f"{j * j} + best({i - j * j}) = {cand}")
            if cand < fewest[i]:
                fewest[i] = cand
                best_from = i - j * j
            j += 1
        shown[i] = fewest[i]
        if i <= 40:
            v.step(at="fewest[i] = min(fewest[i], fewest[i - j * j] + 1)", say=f"i = {i}: " + "; ".join(opts) + f". Best: {fewest[i]}.",
                   marks={F: {i: "insert"}}, deps={F: {i: [best_from]}} if best_from is not None else None)
    v.step(at="return fewest[n]", say=f"{n} needs {fewest[n]} square{'s' if fewest[n] > 1 else ''}.", marks={F: {n: "match"}})
    return fewest[n]
