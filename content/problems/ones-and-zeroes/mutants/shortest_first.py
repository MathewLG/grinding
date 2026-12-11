class Solution:
    def findMaxForm(self, strs: list[str], m: int, n: int) -> int:
        taken = 0
        for s in sorted(strs, key=len):  # take the cheapest-looking strings first
            zeros, ones = s.count("0"), s.count("1")
            if zeros <= m and ones <= n:
                m -= zeros
                n -= ones
                taken += 1
        return taken
