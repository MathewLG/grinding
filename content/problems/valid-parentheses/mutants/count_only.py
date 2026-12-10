class Solution:
    def isValid(self, s: str) -> bool:
        balance = {"(": 0, "[": 0, "{": 0}
        closer = {")": "(", "]": "[", "}": "{"}
        for ch in s:
            if ch in balance:
                balance[ch] += 1
            else:
                balance[closer[ch]] -= 1
                if balance[closer[ch]] < 0:
                    return False
        return all(v == 0 for v in balance.values())
