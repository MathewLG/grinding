class Solution:
    def evalRPN(self, tokens: List[str]) -> int:
        stack = []  # operands waiting for an operator
        for tok in tokens:
            if tok in {"+", "-", "*", "/"}:
                b = stack.pop()  # the right operand was pushed last
                a = stack.pop()
                if tok == "+":
                    stack.append(a + b)
                elif tok == "-":
                    stack.append(a - b)
                elif tok == "*":
                    stack.append(a * b)
                else:
                    stack.append(int(a / b))  # truncate toward zero
            else:
                stack.append(int(tok))
        return stack[0]
