class Solution:
    def calPoints(self, operations: List[str]) -> int:
        scores = []
        for op in operations:
            if op == "+":
                scores = scores + [scores[-1] + scores[-2]]
            elif op == "D":
                scores = scores + [2 * scores[-1]]
            elif op == "C":
                scores = scores[:-1]
            else:
                scores = scores + [int(op)]
        total = 0
        for s in scores:
            total += s
        return total
