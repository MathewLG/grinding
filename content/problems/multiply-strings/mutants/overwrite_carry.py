class Solution:
    def multiply(self, num1: str, num2: str) -> str:
        if num1 == "0" or num2 == "0":
            return "0"
        prod = [0] * (len(num1) + len(num2))
        for i in range(len(num1) - 1, -1, -1):
            for j in range(len(num2) - 1, -1, -1):
                total = prod[i + j + 1] + int(num1[i]) * int(num2[j])
                prod[i + j + 1] = total % 10
                prod[i + j] = total // 10  # bug: the position may already hold a partial sum; add to it
        start = 0
        while prod[start] == 0:
            start += 1
        return "".join(map(str, prod[start:]))
