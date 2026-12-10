from collections import deque


class Solution:
    def alienOrder(self, words: list[str]) -> str:
        after = {}  # bug: only letters that appear in a rule get an entry, so the others are never output
        for w1, w2 in zip(words, words[1:]):
            for a, b in zip(w1, w2):
                if a != b:
                    after.setdefault(b, [])
                    if b not in after.setdefault(a, []):
                        after[a].append(b)
                    break
            else:
                if len(w1) > len(w2):
                    return ""  # a word listed before its own prefix: no order can explain it
        need = {ch: 0 for ch in after}  # how many letters must come before each letter
        for a in after:
            for b in after[a]:
                need[b] += 1
        ready = deque(ch for ch in after if need[ch] == 0)
        order = []
        while ready:
            a = ready.popleft()
            order.append(a)
            for b in after[a]:
                need[b] -= 1
                if need[b] == 0:
                    ready.append(b)
        return "".join(order) if len(order) == len(after) else ""  # a cycle leaves letters out
