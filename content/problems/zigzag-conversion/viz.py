def visualize(v, s, numRows):
    v.array("s", list(s))
    if numRows == 1 or numRows >= len(s):
        v.step(at="return s  # a single row", say=f"With {numRows} row(s) and {len(s)} letters, the zigzag never turns "
               "back: reading it row by row gives s unchanged.", vars={"numRows": numRows})
        return s
    rows = [[] for _ in range(numRows)]
    for r in range(numRows):
        v.stack(f"row {r}", rows[r])
    row, step = 0, 1
    v.step(at="row, step = 0, 1", say=f"Deal the letters into {numRows} rows, moving down one row per letter and bouncing "
           f"at the top and bottom rows. Each row keeps its letters in order.", vars={"row": row, "step": step})
    for i, ch in enumerate(s):
        rows[row].append(ch)
        at, why = "rows[row].append(ch)", ""
        if row == 0:
            step = 1
            at, why = "step = 1  # bounce off the top", " Top row: head down."
        elif row == numRows - 1:
            step = -1
            at, why = "step = -1  # bounce off the bottom", " Bottom row: head back up."
        v.step(at=at, say=f"'{ch}' goes to row {row}.{why}", pointers={"s": {"i": i}}, marks={"s": {i: "done"}},
               vars={"row": row, "step": step})
        row += step
    result = "".join("".join(r) for r in rows)
    v.step(at='return "".join("".join(r) for r in rows)', say=f"Read the rows top to bottom: {result}.",
           vars={"result": result})
    return result
