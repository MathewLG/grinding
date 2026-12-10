def visualize(v, s):
    v.array("s", s)
    stack = v.stack("stack", [])
    saved = []
    result, sign, num = 0, 1, 0
    v.step(at="result = 0", say="Read left to right. result is the sum so far at the current level, sign applies to the number being read.",
           vars={"result": 0, "sign": "+", "num": 0})
    for i, ch in enumerate(s):
        p = {"s": {"i": i}}
        if ch.isdigit():
            num = num * 10 + int(ch)
            if i + 1 >= len(s) or not s[i + 1].isdigit():
                v.step(at="num = num * 10 + int(ch)", say=f"Read the number {num}.", pointers=p,
                       vars={"result": result, "sign": "+" if sign > 0 else "-", "num": num})
        elif ch in "+-":
            result += sign * num
            v.step(at='sign = 1 if ch == "+" else -1', say=f"'{ch}' ends the previous term: add {sign * num}, result = {result}. The next term gets sign {ch}.",
                   pointers=p, vars={"result": result, "sign": ch, "num": 0})
            num = 0
            sign = 1 if ch == "+" else -1
        elif ch == "(":
            saved.append((result, sign))
            stack.append(f"{result}, {'+' if sign > 0 else '-'}")
            v.step(at='stack.append((result, sign))  # park the outer sum and the sign before "("',
                   say=f"'(' starts a sub-expression. Park the outer sum {result} and the sign in front of the group ({'+' if sign > 0 else '-'}), then start from 0.",
                   pointers=p, marks={"stack": {len(stack) - 1: "push"}}, vars={"result": 0, "sign": "+", "num": 0})
            result, sign = 0, 1
        elif ch == ")":
            result += sign * num
            num = 0
            outer, before = saved.pop()
            stack.pop()
            new = outer + before * result
            v.step(at="result = outer + before * result  # the group counts as one signed term",
                   say=f"')' closes the group, worth {result}. Apply the sign in front ({'+' if before > 0 else '-'}) and add to the parked sum {outer}: {new}.",
                   pointers=p, vars={"result": new, "sign": "+", "num": 0})
            result = new
    ans = result + sign * num
    v.step(at="return result + sign * num", say=f"Add the last term: the value is {ans}.", vars={"result": ans})
    return ans
