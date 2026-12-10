from collections import deque


def visualize(v, startGene, endGene, bank):
    v.array("bank", bank)
    unused = set(bank)
    queue = deque([(startGene, 0)])
    q = []
    v.array("queue (gene, steps)", q)
    budget = [80]

    def reached():
        return {i: "done" for i, g in enumerate(bank) if g not in unused}

    def step(at, say, extra=None, **kw):
        if budget[0] > 0:
            budget[0] -= 1
            q[:] = [f"{g}, {s}" for g, s in queue]
            m = reached()
            m.update(extra or {})
            v.step(at=at, say=say, marks={"bank": m}, **kw)

    step("queue = deque([(startGene, 0)])", f"Genes are nodes; two genes are linked when they differ in one letter and the "
         f"new one is in the bank. Every mutation costs 1, so BFS from {startGene} finds the fewest steps to {endGene}.")
    while queue:
        gene, steps = queue.popleft()
        if gene == endGene:
            step("return steps", f"{gene} is the end gene, reached after {steps} mutation(s).", vars={"gene": gene, "steps": steps})
            return steps
        step("gene, steps = queue.popleft()", f"Expand {gene} ({steps} mutation(s) from the start): try every position with "
             "each of A, C, G, T and keep the results that are unused bank genes.", vars={"gene": gene, "steps": steps})
        for i in range(len(gene)):
            for ch in "ACGT":
                nxt = gene[:i] + ch + gene[i + 1:]
                if nxt in unused:
                    unused.remove(nxt)
                    queue.append((nxt, steps + 1))
                    step("queue.append((nxt, steps + 1))", f"Changing position {i} of {gene} to {ch} gives {nxt}, an unused bank "
                         f"gene: it takes {steps + 1} mutation(s). Remove it from the pool so it's queued once.",
                         {bank.index(nxt): "push"}, vars={"gene": gene, "i": i, "ch": ch})
    step("return -1  # endGene can't be reached", f"The queue is empty and {endGene} was never reached: -1.")
    return -1
