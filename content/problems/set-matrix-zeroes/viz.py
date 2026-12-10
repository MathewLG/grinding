def visualize(v, matrix):
    M = "matrix"
    v.grid(M, matrix)
    rows, cols = len(matrix), len(matrix[0])
    first_row_zero = 0 in matrix[0]
    first_col_zero = any(matrix[r][0] == 0 for r in range(rows))
    v.step(at="first_row_zero = 0 in matrix[0]  # row 0 and column 0 will hold the flags, so remember them first",
           say="Row 0 and column 0 will store flags for the other rows and columns. First note whether they contain a "
               f"zero themselves: row 0 {'does' if first_row_zero else 'does not'}, column 0 "
               f"{'does' if first_col_zero else 'does not'}.", vars={"first_row_zero": first_row_zero,
                                                                    "first_col_zero": first_col_zero})
    for r in range(1, rows):
        for c in range(1, cols):
            if matrix[r][c] == 0:
                matrix[r][0] = matrix[0][c] = 0
                v.step(at="matrix[r][0] = matrix[0][c] = 0  # flag row r and column c", say=f"Zero at ({r}, {c}): flag "
                       f"row {r} in column 0 and column {c} in row 0. Nothing else is wiped yet, so later cells aren't "
                       "confused by new zeros.", marks={M: {(r, c): "hit", (r, 0): "insert", (0, c): "insert"}})
    for r in range(1, rows):
        changed = [c for c in range(1, cols) if (matrix[r][0] == 0 or matrix[0][c] == 0) and matrix[r][c] != 0]
        for c in range(1, cols):
            if matrix[r][0] == 0 or matrix[0][c] == 0:
                matrix[r][c] = 0
        if changed:
            v.step(at="matrix[r][c] = 0", say=f"Row {r}: zero every cell whose row or column is flagged "
                   f"(columns {changed}).", marks={M: {(r, c): "done" for c in changed}})
    if first_row_zero:
        for c in range(cols):
            matrix[0][c] = 0
        v.step(at="if first_row_zero:", say="Row 0 had a zero of its own, so wipe it last (its flags are no longer needed).",
               marks={M: {(0, c): "done" for c in range(cols)}})
    if first_col_zero:
        for r in range(rows):
            matrix[r][0] = 0
        v.step(at="if first_col_zero:", say="Column 0 had a zero of its own, so wipe it too.",
               marks={M: {(r, 0): "done" for r in range(rows)}})
    v.step(at="matrix[r][0] = 0", say="Done, with O(1) extra space: the flags lived inside the matrix.")
    return matrix
