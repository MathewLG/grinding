class Solution:
    def countComponents(self, n: int, edges: list[list[int]]) -> int:
        label = list(range(n))  # each node's smallest known reachable node
        changed = True
        while changed:  # spread labels along every edge until nothing changes: up to n passes
            changed = False
            for a, b in edges:
                low = min(label[a], label[b])
                if label[a] != low or label[b] != low:
                    label[a] = label[b] = low
                    changed = True
        return len(set(label))
