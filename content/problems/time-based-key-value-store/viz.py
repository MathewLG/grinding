def visualize(v, ops, args):
    store = v.map("store", {})
    pairs_view = v.array("pairs (for this get)", [])
    out = [None]
    v.step(at="self.store = defaultdict(list)",
           say="Each key keeps a list of (timestamp, value) pairs. set() calls come in increasing time order, "
               "so appending keeps every list sorted by timestamp, ready for binary search.")
    for op, a in zip(ops[1:], args[1:]):
        if op == "set":
            key, value, ts = a
            store.setdefault(key, []).append([ts, value])
            v.step(at="self.store[key].append((timestamp, value))",
                   say=f"set({key!r}, {value!r}, {ts}): append ({ts}, {value!r}) to {key!r}'s list.",
                   marks={"store": {key: "insert"}})
            out.append(None)
            continue
        key, ts = a
        pairs = store.get(key, [])
        pairs_view[:] = [f"{p[0]}:{p[1]}" for p in pairs]
        l, r = 0, len(pairs) - 1
        answer = ""
        v.step(at="pairs = self.store[key]",
               say=f"get({key!r}, {ts}): find the LAST pair with timestamp ≤ {ts}. "
                   + (f"{key!r} has {len(pairs)} pair(s)." if pairs else f"{key!r} has never been set, so the answer is ''."),
               pointers={"pairs (for this get)": {"l": l, "r": r}} if pairs else None,
               marks={"store": {key: "hit" if pairs else "miss"}}, vars={"timestamp": ts})
        while l <= r:
            mid = (l + r) // 2
            if pairs[mid][0] <= ts:
                answer = pairs[mid][1]
                v.step(at="answer = pairs[mid][1]",
                       say=f"pairs[{mid}] has time {pairs[mid][0]} ≤ {ts}: {answer!r} is a valid answer. A later pair might be too: search right.",
                       pointers={"pairs (for this get)": {"l": l, "mid": mid, "r": r}},
                       marks={"pairs (for this get)": {mid: "match"}}, vars={"timestamp": ts, "answer": answer})
                l = mid + 1
            else:
                v.step(at="r = mid - 1",
                       say=f"pairs[{mid}] has time {pairs[mid][0]} > {ts}: too late. Search left.",
                       pointers={"pairs (for this get)": {"l": l, "mid": mid, "r": r}},
                       marks={"pairs (for this get)": {mid: "miss"}}, vars={"timestamp": ts, "answer": answer})
                r = mid - 1
        v.step(at="return answer", say=f"get({key!r}, {ts}) = {answer!r}.", vars={"timestamp": ts, "answer": answer})
        out.append(answer)
    return out
