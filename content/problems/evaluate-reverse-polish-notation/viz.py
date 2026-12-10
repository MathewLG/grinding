def visualize(v, tokens):
    v.array("tokens", tokens)
    stack = v.stack("stack", [])
    v.step(at="stack = []",
           say="Read tokens left to right. Numbers wait on a stack; an operator combines the two most recent numbers.")
    for i, tok in enumerate(tokens):
        if tok in {"+", "-", "*", "/"}:
            b = stack.pop()
            a = stack.pop()
            if tok == "+":
                r = a + b
            elif tok == "-":
                r = a - b
            elif tok == "*":
                r = a * b
            else:
                r = int(a / b)
            note = " (division truncates toward zero)" if tok == "/" else ""
            stack.append(r)
            v.step(at="b = stack.pop()",
                   say=f"{tok!r} pops b = {b} (pushed last, so it's the RIGHT operand) and then a = {a}. "
                       f"Push {a} {tok} {b} = {r}{note}.",
                   pointers={"tokens": {"i": i}}, marks={"tokens": {i: "active"}, "stack": {len(stack) - 1: "push"}},
                   vars={"a": a, "b": b, "result": r})
        else:
            stack.append(int(tok))
            v.step(at="stack.append(int(tok))", say=f"{tok} is a number: push it.",
                   pointers={"tokens": {"i": i}}, marks={"stack": {len(stack) - 1: "push"}})
    v.step(at="return stack[0]", say=f"Every operator has been applied. The one value left is the answer: {stack[0]}.",
           marks={"stack": {0: "match"}})
    return stack[0]
