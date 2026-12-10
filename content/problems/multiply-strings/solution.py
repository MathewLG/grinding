class Solution:
    def multiply(self, num1: str, num2: str) -> str:
        if num1 == "0" or num2 == "0":
            return "0"
        prod = [0] * (len(num1) + len(num2))  # the product has at most this many digits
        for i in range(len(num1) - 1, -1, -1):
            for j in range(len(num2) - 1, -1, -1):
                total = prod[i + j + 1] + int(num1[i]) * int(num2[j])  # digit i times digit j lands at i + j + 1
                prod[i + j + 1] = total % 10
                prod[i + j] += total // 10  # carry into the position on its left
        start = 0
        while prod[start] == 0:  # skip the leading zero, if the product is one digit shorter
            start += 1
        return "".join(map(str, prod[start:]))
