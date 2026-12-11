def visualize(v, numRows):
    table = [[""] * numRows for _ in range(numRows)]
    table[0][0] = 1
    P = "rows (row i has i + 1 numbers)"
    v.dp(P, table, rows=[str(i) for i in range(numRows)], cols=[str(j) for j in range(numRows)])
    rows = [[1]]
    v.step(at="rows = [[1]]", say="Row 0 is just [1]. Each later row starts and ends with 1, and every number in between is "
           "the sum of the two numbers above it.", marks={P: {(0, 0): "insert"}})
    for i in range(1, numRows):
        prev = rows[-1]
        row = [1]
        table[i][0] = 1
        for j in range(1, len(prev)):
            row.append(prev[j - 1] + prev[j])
            table[i][j] = row[-1]
            if i <= 6:
                v.step(at="row.append(prev[j - 1] + prev[j])", say=f"Row {i}, position {j}: {prev[j - 1]} + {prev[j]} = {row[-1]}.",
                       marks={P: {(i, j): "insert"}}, deps={P: {(i, j): [(i - 1, j - 1), (i - 1, j)]}})
        row.append(1)
        table[i][i] = 1
        rows.append(row)
        v.step(at="row.append(1)  # ...and ends with 1", say=f"Close row {i} with a 1: {row}.",
               marks={P: {(i, 0): "insert", (i, i): "insert"}})
    v.step(at="return rows", say=f"{numRows} row{'s' if numRows > 1 else ''} built, each from the one above.",
           marks={P: {(numRows - 1, j): "done" for j in range(numRows)}})
    return rows
