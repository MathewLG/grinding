class Solution:
    def partitionLabels(self, s: str) -> list[int]:
        last = {}
        for i, ch in enumerate(s):
            last.setdefault(ch, i)  # bug: this keeps the first index, not the last
        sizes = []
        start = end = 0
        for i, ch in enumerate(s):
            end = max(end, last[ch])
            if i == end:
                sizes.append(end - start + 1)
                start = i + 1
        return sizes
