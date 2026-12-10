def visualize(v, ops, args):
    stack = v.stack("stack", [])
    mins = v.stack("mins", [])
    out = [None]
    v.step(at="self.mins = []",
           say="Two stacks that always have the same height. mins[i] remembers the smallest value in stack[0..i], "
               "so the minimum of the whole stack is always on top of mins.")
    for op, a in zip(ops[1:], args[1:]):
        if op == "push":
            val = a[0]
            stack.append(val)
            v.step(at="self.stack.append(val)", say=f"push({val}): put {val} on the value stack.",
                   marks={"stack": {len(stack) - 1: "push"}}, vars={"val": val})
            low = min(val, mins[-1]) if mins else val
            reason = (f"min({val}, previous min {mins[-1]}) = {low}" if mins else f"it's the only value, so the min is {val}")
            mins.append(low)
            v.step(at="self.mins.append(min(val, self.mins[-1]) if self.mins else val)",
                   say=f"Record the minimum *at this height*: {reason}.",
                   marks={"mins": {len(mins) - 1: "push"}}, vars={"val": val})
            out.append(None)
        elif op == "pop":
            gone = stack[-1]
            v.step(at="self.stack.pop()", say=f"pop(): remove {gone} from the top.",
                   marks={"stack": {len(stack) - 1: "skip"}, "mins": {len(mins) - 1: "skip"}})
            stack.pop()
            mins.pop()
            after = f"The minimum is back to {mins[-1]}, already stored, no searching needed." if mins else "The stack is empty."
            v.step(at="self.mins.pop()", say=f"Pop mins too, so both stay the same height. {after}",
                   marks={"mins": {len(mins) - 1: "active"}} if mins else None)
            out.append(None)
        elif op == "top":
            v.step(at="return self.stack[-1]", say=f"top() = {stack[-1]}.",
                   marks={"stack": {len(stack) - 1: "hit"}})
            out.append(stack[-1])
        else:
            v.step(at="return self.mins[-1]", say=f"getMin() = {mins[-1]}: read it straight off the top of mins in O(1).",
                   marks={"mins": {len(mins) - 1: "hit"}})
            out.append(mins[-1])
    return out
