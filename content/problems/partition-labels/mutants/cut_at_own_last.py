class Solution:
    def partitionLabels(self, s: str) -> list[int]:
        last = {ch: i for i, ch in enumerate(s)}
        sizes = []
        start = 0
        for i, ch in enumerate(s):
            if i == last[ch]:  # bug: other letters of this part may still appear later
                sizes.append(i - start + 1)
                start = i + 1
        return sizes
