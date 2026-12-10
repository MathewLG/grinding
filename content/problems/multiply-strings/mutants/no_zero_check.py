class Solution:
    def multiply(self, num1: str, num2: str) -> str:
        prod = [0] * (len(num1) + len(num2))  # bug: with a 0 factor every digit is 0 and the strip runs off the end
        for i in range(len(num1) - 1, -1, -1):
            for j in range(len(num2) - 1, -1, -1):
                total = prod[i + j + 1] + int(num1[i]) * int(num2[j])
                prod[i + j + 1] = total % 10
                prod[i + j] += total // 10
        start = 0
        while start < len(prod) and prod[start] == 0:
            start += 1
        return "".join(map(str, prod[start:]))
