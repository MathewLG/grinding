class Solution:
    def alienOrder(self, words: list[str]) -> str:
        letters = {ch for w in words for ch in w}
        rules = set()
        for i in range(len(words)):  # compare every pair of words, not just neighbors: O(N² · L)
            for j in range(i + 1, len(words)):
                w1, w2 = words[i], words[j]
                for a, b in zip(w1, w2):
                    if a != b:
                        rules.add((a, b))
                        break
                else:
                    if len(w1) > len(w2):
                        return ""
        order = []
        while letters:  # repeatedly take a letter with no rule pointing at it
            free = sorted(ch for ch in letters if not any(b == ch and a in letters for a, b in rules))
            if not free:
                return ""
            order.append(free[0])
            letters.remove(free[0])
        return "".join(order)
