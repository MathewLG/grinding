class Solution:
    def partitionLabels(self, s: str) -> list[int]:
        last = {ch: i for i, ch in enumerate(s)}  # the last index of each letter
        sizes = []
        start = end = 0
        for i, ch in enumerate(s):
            end = max(end, last[ch])  # this part must reach at least as far as ch's last copy
            if i == end:  # every letter seen in this part ends by here: cut
                sizes.append(end - start + 1)
                start = i + 1
        return sizes
