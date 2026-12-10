def visualize(v, matrix):
    M = "matrix"
    v.grid(M, matrix)
    n = len(matrix)
    v.step(at="n = len(matrix)", say=f"Turning clockwise sends (r, c) to (c, {n - 1} − r). Do it in two easy in-place "
           "moves: transpose, then mirror each row.")
    for i in range(n):
        for j in range(i + 1, n):
            a, b = matrix[i][j], matrix[j][i]
            matrix[i][j], matrix[j][i] = b, a
            v.step(at="matrix[i][j], matrix[j][i] = matrix[j][i], matrix[i][j]", say=f"Transpose: swap ({i}, {j}) and "
                   f"({j}, {i}), so {a} and {b} trade places across the diagonal.",
                   marks={M: {(i, j): "active", (j, i): "active"}})
    v.step(at="row.reverse()  # then mirror left-right: together, a 90° clockwise turn", say="Rows are now the old "
           "columns, but read top-to-bottom they come out mirrored. Reversing each row fixes that.")
    for r, row in enumerate(matrix):
        row.reverse()
        v.step(at="row.reverse()  # then mirror left-right: together, a 90° clockwise turn",
               say=f"Reverse row {r}: it becomes {row}, which was column {r} of the original read bottom-to-top.",
               marks={M: {(r, c): "done" for c in range(n)}})
    v.step(at="for row in matrix:", say="The matrix is turned 90° clockwise, using no second matrix.")
    return matrix
