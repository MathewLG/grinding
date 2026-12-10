from collections import deque


class Solution:
    def minMutation(self, startGene: str, endGene: str, bank: list[str]) -> int:
        unused = set(bank)  # bank genes not reached yet
        queue = deque([(startGene, 0)])
        while queue:
            gene, steps = queue.popleft()
            if gene == endGene:
                return steps
            for i in range(len(gene)):
                for ch in "ACGT":
                    nxt = gene[:i] + ch + gene[i + 1:]  # change one letter
                    if nxt == endGene:
                        return steps + 1  # reached the end
                    if nxt in unused:
                        unused.remove(nxt)  # first visit = fewest mutations (BFS)
                        queue.append((nxt, steps + 1))
        return -1  # endGene can't be reached through the bank
