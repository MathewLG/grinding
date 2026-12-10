class Solution:
    def numDecodings(self, s: str) -> int:
        prev = 1  # ways to decode the empty prefix
        cur = 0 if s[0] == "0" else 1  # ways to decode the first digit: "0" alone isn't a letter
        for i in range(2, len(s) + 1):
            ways = cur if s[i - 1] != "0" else 0  # the last letter is one digit, 1-9
            if s[i - 2:i] <= "26":  # bug: accepts "05" as a two-digit code
                ways += prev  # the last letter is two digits, 10-26
            prev, cur = cur, ways
        return cur
