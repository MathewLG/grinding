def visualize(v, ops, args):
    vals = v.array("vals", [])
    pos = v.map("pos", {})
    out = [None]
    v.step(at="self.pos = {}",
           say="Two structures: a list vals (so a random index is O(1)) and a map pos from each value to its index in vals (so lookups are O(1)).")
    for op, a in zip(ops[1:], args[1:]):
        if op == "insert":
            val = a[0]
            if val in pos:
                v.step(at="return False  # already present", say=f"insert({val}): pos already has {val}, so nothing changes. Return False.",
                       marks={"vals": {pos[val]: "hit"}}, vars={"val": val})
                out.append(False)
                continue
            pos[val] = len(vals)
            vals.append(val)
            v.step(at="self.vals.append(val)", say=f"insert({val}): append it at index {len(vals) - 1} and remember pos[{val}] = {len(vals) - 1}.",
                   marks={"vals": {len(vals) - 1: "insert"}}, vars={"val": val})
            out.append(True)
        elif op == "remove":
            val = a[0]
            if val not in pos:
                v.step(at="return False  # nothing to remove", say=f"remove({val}): {val} isn't in pos. Return False.", vars={"val": val})
                out.append(False)
                continue
            i = pos[val]
            last = vals[-1]
            if last == val:
                say = f"remove({val}): it's already the last value, so moving it onto itself changes nothing."
            else:
                say = f"remove({val}): it sits at index {i}. Removing from the middle of a list is O(n), so instead copy the last value {last} into index {i}…"
            v.step(at="self.vals[i] = last  # move the last value into the hole", say=say,
                   pointers={"vals": {"i": i}}, marks={"vals": {i: "miss", len(vals) - 1: "active"}}, vars={"val": val, "i": i, "last": last})
            vals[i] = last
            pos[last] = i
            vals.pop()
            del pos[val]
            v.step(at="del self.pos[val]",
                   say=(f"…update pos[{last}] = {i}, pop the end and forget {val}. Everything was O(1)." if last != val
                        else f"Pop the end and forget {val}."),
                   marks={"vals": {i: "insert"}} if last != val and i < len(vals) else None, vars={"val": val})
            out.append(True)
        else:
            pick = vals[0]
            v.step(at="return random.choice(self.vals)",
                   say=f"getRandom(): pick a uniform random index of vals, one of {list(vals)}. The list has no holes, so each value is equally likely.",
                   marks={"vals": {k: "hit" for k in range(len(vals))}})
            out.append(pick)
    return out
