class Solution:
    def countBits(self, n: int) -> list[int]:
        out = []
        for i in range(n + 1):
            count = 0
            for k in range(32):  # test every position of every number: O(32 · n)
                if (i >> k) & 1:
                    count += 1
            out.append(count)
        return out
