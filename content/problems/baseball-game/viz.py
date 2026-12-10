def visualize(v, operations):
    v.array("operations", operations)
    stack = v.stack("stack", [])
    v.step(at="stack = []", say="Keep the valid scores on a stack: every operation only looks at or removes the most recent ones.")
    for i, op in enumerate(operations):
        p = {"operations": {"i": i}}
        if op == "+":
            stack.append(stack[-1] + stack[-2])
            v.step(at="stack.append(stack[-1] + stack[-2])", say=f"'+': the last two scores {stack[-3]} + {stack[-2]} = {stack[-1]}.",
                   pointers=p, marks={"stack": {len(stack) - 1: "push"}})
        elif op == "D":
            stack.append(2 * stack[-1])
            v.step(at="stack.append(2 * stack[-1])", say=f"'D': double the last score {stack[-2]} → {stack[-1]}.",
                   pointers=p, marks={"stack": {len(stack) - 1: "push"}})
        elif op == "C":
            gone = stack[-1]
            v.step(at="stack.pop()  # cancel the last valid score", say=f"'C': cancel the last score, {gone}. Later '+' and 'D' won't see it.",
                   pointers=p, marks={"stack": {len(stack) - 1: "skip"}})
            stack.pop()
        else:
            stack.append(int(op))
            v.step(at="stack.append(int(op))", say=f"A number: record {op}.", pointers=p, marks={"stack": {len(stack) - 1: "push"}})
    total = sum(stack)
    v.step(at="return sum(stack)", say=f"Add up the scores that survived: {' + '.join(map(str, stack)) or '0'} = {total}.")
    return total
