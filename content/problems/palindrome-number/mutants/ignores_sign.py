class Solution:
    def isPalindrome(self, x: int) -> bool:
        x = abs(x)
        if x % 10 == 0 and x != 0:
            return False  # a minus sign, or a trailing 0 that would need a leading 0
        rev = 0  # the right half of x, read backwards
        while x > rev:
            rev = rev * 10 + x % 10  # move the last digit of x onto rev
            x //= 10
        return x == rev or x == rev // 10  # even length, or odd length with the middle digit on rev
