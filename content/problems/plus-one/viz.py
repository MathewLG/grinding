def visualize(v, digits):
    D = "digits"
    v.array(D, digits)
    v.step(at="for i in range(len(digits) - 1, -1, -1):  # from the last digit, like adding by hand",
           say="Add 1 starting from the last digit, exactly like on paper.", pointers={D: {"i": len(digits) - 1}})
    for i in range(len(digits) - 1, -1, -1):
        if digits[i] < 9:
            digits[i] += 1
            v.step(at="digits[i] += 1  # no carry out of this digit: done", say=f"Digit {i} was {digits[i] - 1} < 9, so "
                   f"it becomes {digits[i]} with no carry. Everything to the left stays the same.",
                   pointers={D: {"i": i}}, marks={D: {i: "match"}})
            return digits
        digits[i] = 0
        v.step(at="digits[i] = 0  # 9 + 1 = 10: write 0 and carry 1 to the left", say=f"Digit {i} is 9: 9 + 1 = 10, so "
               "write 0 and carry 1 to the next digit on the left.", pointers={D: {"i": i}}, marks={D: {i: "insert"}})
    out = [1] + digits
    v.step(at="return [1] + digits  # every digit was 9: the carry makes a new leading 1", say=f"Every digit was 9, so the "
           f"carry falls off the left end: prepend 1. The number grew from {len(digits)} to {len(out)} digits.")
    return out
