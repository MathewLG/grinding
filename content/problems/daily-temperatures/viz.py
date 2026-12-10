def visualize(v, temperatures):
    v.array("temperatures", temperatures)
    answer = v.array("answer", [0] * len(temperatures))
    stack = v.stack("stack", [])
    v.step(at="stack = []",
           say="The stack holds days still waiting for a warmer day. Their temperatures never increase from bottom to top, "
               "so a warm day resolves waiting days from the top down.")
    for i, t in enumerate(temperatures):
        while stack and temperatures[stack[-1]] < t:
            j = stack.pop()
            answer[j] = i - j
            v.step(at="answer[j] = i - j",
                   say=f"Day {i} ({t}°) is warmer than waiting day {j} ({temperatures[j]}°). Pop it: it waited {i} − {j} = {i - j} day(s).",
                   pointers={"temperatures": {"i": i, "j": j}}, marks={"temperatures": {j: "match", i: "active"},
                                                                          "answer": {j: "insert"}},
                   vars={"i": i, "t": t, "j": j})
        stack.append(i)
        top = f" It's not warmer than day {stack[-2]} ({temperatures[stack[-2]]}°), so that day keeps waiting below it." if len(stack) > 1 else ""
        v.step(at="stack.append(i)",
               say=f"Day {i} ({t}°) now waits for its own warmer day: push it.{top}",
               pointers={"temperatures": {"i": i}}, marks={"stack": {len(stack) - 1: "push"}}, vars={"i": i, "t": t})
    if stack:
        v.step(at="return answer",
               say=f"Days {', '.join(map(str, stack))} never found a warmer day, so their answer stays 0.",
               marks={"stack": {k: "miss" for k in range(len(stack))}})
    else:
        v.step(at="return answer", say="Every day found a warmer day.")
    return list(answer)
