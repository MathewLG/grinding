class Solution:
    def letterCombinations(self, digits: str) -> list[str]:
        if not digits:
            return []  # no digits: no combinations at all
        keys = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl",
                "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}
        out = []
        path = []

        def backtrack(i):  # choose a letter for digits[i]
            if i == len(digits):
                out.append("".join(path))  # one letter per digit: a full combination
                return
            for ch in keys[digits[i]]:
                path.append(ch)
                backtrack(i + 1)
                path.pop()

        backtrack(0)
        return out
