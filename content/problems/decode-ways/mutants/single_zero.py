class Solution:
    def numDecodings(self, s: str) -> int:
        prev = 1  # ways to decode the empty prefix
        cur = 0 if s[0] == "0" else 1  # ways to decode the first digit: "0" alone isn't a letter
        for i in range(2, len(s) + 1):
            ways = cur  # bug: "0" on its own is treated as a letter
            if "10" <= s[i - 2:i] <= "26":
                ways += prev  # the last letter is two digits, 10-26
            prev, cur = cur, ways
        return cur
