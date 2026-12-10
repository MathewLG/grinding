def visualize(v, matrix):
    M = "matrix"
    v.grid(M, matrix)
    out = []
    v.array("out", out)
    seen = {}
    top, bottom, left, right = 0, len(matrix) - 1, 0, len(matrix[0]) - 1

    def walk(cells, at, side):
        for r, c in cells:
            out.append(matrix[r][c])
        marks = {k: "done" for k in seen}
        for k in cells:
            marks[k] = "active"
            seen[k] = True
        v.step(at=at, say=side + f": add {[matrix[r][c] for r, c in cells]}.", marks={M: marks},
               vars={"top": top, "bottom": bottom, "left": left, "right": right})

    v.step(at="top, bottom, left, right = 0, len(matrix) - 1, 0, len(matrix[0]) - 1  # the unvisited block",
           say=f"The unvisited block is rows {top}..{bottom}, columns {left}..{right}. Walk its border clockwise, then "
               "shrink it.", vars={"top": top, "bottom": bottom, "left": left, "right": right})
    while top <= bottom and left <= right:
        walk([(top, c) for c in range(left, right + 1)], "for c in range(left, right + 1):  # top row, left to right",
             f"Top row {top}, left to right")
        top += 1
        if top <= bottom:
            walk([(r, right) for r in range(top, bottom + 1)], "for r in range(top, bottom + 1):  # right column, top to bottom",
                 f"Right column {right}, downward")
        right -= 1
        if top <= bottom:
            if left <= right:
                walk([(bottom, c) for c in range(right, left - 1, -1)],
                     "for c in range(right, left - 1, -1):  # bottom row, right to left", f"Bottom row {bottom}, right to left")
            bottom -= 1
        elif left <= right:
            v.step(at="if top <= bottom:  # a bottom row is still unvisited", say="No rows are left, so there's no bottom "
                   "row to walk; walking it would repeat the top row.",
                   vars={"top": top, "bottom": bottom, "left": left, "right": right})
        if left <= right:
            if top <= bottom:
                walk([(r, left) for r in range(bottom, top - 1, -1)],
                     "for r in range(bottom, top - 1, -1):  # left column, bottom to top", f"Left column {left}, upward")
            left += 1
    v.step(at="return out", say=f"Every cell visited once: {out}.", marks={M: {k: "done" for k in seen}})
    return out
