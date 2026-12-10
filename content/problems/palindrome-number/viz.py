def visualize(v, x):
    digits = list(str(x))
    v.array("digits of x", digits)
    if x < 0 or (x % 10 == 0 and x != 0):
        why = "it starts with a minus sign, which no number ends with" if x < 0 else "it ends in 0, so reversed it would start with 0"
        v.step(at="return False  # a minus sign", say=f"{x} can't be a palindrome: {why}.", vars={"x": x})
        return False
    rev = 0
    v.step(at="rev = 0  # the right half", say="Without converting to a string, peel digits off the end of x and stack them onto "
           "rev. Stop halfway, when rev has caught up with x; then compare the halves.", vars={"x": x, "rev": rev})
    n = len(digits)
    taken = 0
    while x > rev:
        d = x % 10
        rev = rev * 10 + d
        x //= 10
        taken += 1
        v.step(at="rev = rev * 10 + x % 10", say=f"Move the last digit {d} onto rev: x = {x}, rev = {rev}.",
               marks={"digits of x": {n - k: "push" for k in range(1, taken + 1)}}, vars={"x": x, "rev": rev})
    ok = x == rev or x == rev // 10
    say = (f"x = {x}, rev = {rev}: equal halves." if x == rev else
           f"x = {x}, rev = {rev}: with an odd number of digits, rev holds the middle digit too; rev // 10 = {rev // 10}"
           + (" matches." if ok else " doesn't match."))
    v.step(at="return x == rev or x == rev // 10", say=say + (" It's a palindrome." if ok else " Not a palindrome."),
           vars={"x": x, "rev": rev})
    return ok
