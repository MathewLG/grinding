def visualize(v, s):
    v.array("s", s)
    pairs = v.map("pairs", {")": "(", "]": "[", "}": "{"})
    stack = v.stack("stack", [])
    v.step(at="stack = []", say="Openers wait on a stack. A closer must match the most recent unmatched opener: the top.")
    for i, ch in enumerate(s):
        if ch in pairs:
            want = pairs[ch]
            if not stack:
                v.step(at="if not stack or stack[-1] != pairs[ch]",
                       say=f"s[{i}] = '{ch}' closes something, but the stack is empty: nothing is open. Invalid.",
                       pointers={"s": {"i": i}}, marks={"s": {i: "mismatch"}, "pairs": {ch: "hit"}}, vars={"ch": ch})
                return False
            if stack[-1] != want:
                v.step(at="if not stack or stack[-1] != pairs[ch]",
                       say=f"s[{i}] = '{ch}' needs '{want}' on top, but the top is '{stack[-1]}'. The brackets cross. Invalid.",
                       pointers={"s": {"i": i}}, marks={"s": {i: "mismatch"}, "stack": {len(stack) - 1: "mismatch"},
                                                        "pairs": {ch: "hit"}}, vars={"ch": ch})
                return False
            v.step(at="if not stack or stack[-1] != pairs[ch]",
                   say=f"s[{i}] = '{ch}' matches the top '{want}'.",
                   pointers={"s": {"i": i}}, marks={"stack": {len(stack) - 1: "match"}, "pairs": {ch: "hit"}}, vars={"ch": ch})
            stack.pop()
            v.step(at="stack.pop()", say=f"Pop it: that pair is closed.", pointers={"s": {"i": i}},
                   marks={"s": {i: "match"}}, vars={"ch": ch})
        else:
            stack.append(ch)
            v.step(at="stack.append(ch)", say=f"s[{i}] = '{ch}' opens a group: push it. It must be closed before anything below it.",
                   pointers={"s": {"i": i}}, marks={"stack": {len(stack) - 1: "push"}}, vars={"ch": ch})
    if stack:
        v.step(at="return not stack", say=f"The string ended with {len(stack)} opener(s) never closed. Invalid.",
               marks={"stack": {k: "mismatch" for k in range(len(stack))}})
        return False
    v.step(at="return not stack", say="The string ended and the stack is empty: every opener was closed in the right order. Valid.")
    return True
