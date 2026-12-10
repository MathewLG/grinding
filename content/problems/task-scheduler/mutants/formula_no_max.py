from collections import Counter


class Solution:
    def leastInterval(self, tasks: list[str], n: int) -> int:
        count = Counter(tasks)
        top = max(count.values())
        ties = sum(1 for c in count.values() if c == top)
        return (top - 1) * (n + 1) + ties  # forgets that with many types there is no idle at all
