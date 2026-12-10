def visualize(v, columnNumber):
    letters = []
    v.array("letters (last first)", letters)
    n = columnNumber
    v.step(at="n = columnNumber", say=f"Column titles count in base 26 with digits A..Z standing for 1..26 (there's no zero "
           "digit). Subtract 1 before each step so a digit becomes 0..25, read the last letter, then divide.", vars={"n": n})
    while n > 0:
        before = n
        n -= 1
        ch = chr(ord("A") + n % 26)
        letters.append(ch)
        n //= 26
        v.step(at='letters.append(chr(ord("A") + n % 26))', say=f"{before} − 1 = {before - 1}; ({before - 1}) % 26 = "
               f"{(before - 1) % 26} → '{ch}'. Remaining: ({before - 1}) // 26 = {n}.",
               marks={"letters (last first)": {len(letters) - 1: "push"}}, vars={"n": n})
    ans = "".join(reversed(letters))
    v.step(at='return "".join(reversed(letters))', say=f"The letters came out last to first; reversed: {ans}.")
    return ans
